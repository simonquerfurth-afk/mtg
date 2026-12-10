#!/usr/bin/env python3
"""Deckkasten-Abgleich: Bilder, Cardmarket-Preise, Editionen, Kartentexte und Funktions-Tags.

Ablauf (siehe .claude/skills/deckkasten-sync/SKILL.md):
  1. Datenbank-Dump (ArtifactData list mit out_dir) nach DUMP legen:
       DUMP/decks/*.json, DUMP/collection/*.json, DUMP/images/*.json,
       optional DUMP/cardinfo, DUMP/oracle, DUMP/prints (nur Dateinamen werden gebraucht)
  2. python3 sync.py prepare --dump DUMP --out OUT
       -> OUT/upload/*.jpg   neue Bildbögen (hochladen als Assets)
       -> OUT/plan.json      Zusammenfassung
  3. Nach dem Upload: Datei OUT/assets.txt mit Zeilen "<dateiname> <asset-id>" anlegen
     python3 sync.py finalize --out OUT
       -> OUT/batches/batch_NN.json  Schreibaufträge (ArtifactData batch, alles Neuanlagen)
       -> OUT/deletes.json           alte Generationen (if_version 1) zum Löschen
Generierte Dokumente werden nie überschrieben, sondern pro Lauf neu angelegt (Feld gen);
die Seite nimmt jeweils die neueste vollständige Generation.
"""
import argparse, gzip, io, json, os, re, sys, time, unicodedata, urllib.request, urllib.parse, urllib.error, concurrent.futures as cf
from datetime import datetime, timezone

UA = {"User-Agent": "deckkasten/1.0", "Accept": "application/json"}
CACHE = os.path.expanduser("~/.cache/deckkasten")
COLS, W, H, PER = 10, 244, 340, 100
TAGS = {  # Scryfall-Oracle-Tag -> Kürzel in der Seite
    "removal": "rem", "counterspell": "cs", "board-wipe": "wipe", "ramp": "ramp", "card-advantage": "ca",
    "tutor": "tut", "recursion": "rec", "reanimate": "rea", "graveyard-hate": "gy", "protection": "prot",
    "lifegain": "life", "burn": "burn", "discard": "disc", "extra-turn": "turn",
}
BASICS = {"plains", "island", "swamp", "mountain", "forest", "wastes"}

def norm(n): return re.sub(r"\s+", " ", str(n).lower().replace("’", "'")).strip()
def front(n): return norm(str(n).split(" // ")[0])
def key(n, s="", c=""): return f"{norm(n)}|{(s or '').lower()}|{(c or '').lower()}"
def slug(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")[:40] or "x"
def get(url, binary=False, tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: return r.read() if binary else json.load(r)
        except Exception as e:
            if t == tries - 1: raise
            time.sleep(2 + 3 * t)
def fresh(path, hours): return os.path.exists(path) and time.time() - os.path.getmtime(path) < hours * 3600
def load_dir(d):
    out = {}
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                j = json.load(open(os.path.join(d, f), encoding="utf-8")); out[f[:-5]] = j.get("data", j) if isinstance(j, dict) and set(j) >= {"id", "data"} else j
    return out
def r2(x): return round(x, 2) if isinstance(x, (int, float)) and x > 0 else None

def download_sources():
    os.makedirs(CACHE, exist_ok=True)
    bulk = os.path.join(CACHE, "default.jsonl.gz")
    if not fresh(bulk, 20):
        uri = [d for d in get("https://api.scryfall.com/bulk-data")["data"] if d["type"] == "default_cards"][0]
        url = uri.get("jsonl_download_uri") or uri["download_uri"]
        open(bulk + ".tmp", "wb").write(get(url, binary=True)); os.replace(bulk + ".tmp", bulk)
    for name, url in [("pg.json", "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_1.json"),
                      ("ps.json", "https://downloads.s3.cardmarket.com/productCatalog/productList/products_singles_1.json")]:
        p = os.path.join(CACHE, name)
        if not fresh(p, 20): open(p + ".tmp", "wb").write(get(url, binary=True)); os.replace(p + ".tmp", p)
    tagp = os.path.join(CACHE, "tags.json")
    if not fresh(tagp, 24 * 7):
        tags = {}
        for tag in TAGS:
            ids, url = set(), f"https://api.scryfall.com/cards/search?q=otag%3A{tag}&unique=cards"
            while url:
                j = get(url); ids.update(c["oracle_id"] for c in j.get("data", []) if c.get("oracle_id"))
                url = j.get("next_page") if j.get("has_more") else None; time.sleep(0.12)
            tags[tag] = sorted(ids)
        json.dump(tags, open(tagp, "w"))
    return bulk, json.load(open(tagp))

def read_bulk(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        first = f.read(1); f.seek(0)
        if first == "[": yield from json.load(f); return
        for line in f:
            line = line.strip().rstrip(",")
            if line and line not in ("[", "]"): yield json.loads(line)

def card_rows(decks, coll, ai=None, imports=None):
    rows = []  # (name, set, num, group)
    # KI-Vorschläge (ai/<deck-id>: quick/deep) und Import-Stapel bekommen ebenfalls Bilder und Kartendaten,
    # damit die App sie ohne externe Bilder zeigen kann.
    for did, doc in (ai or {}).items():
        for k in ("quick", "deep", "radar"):
            for lst in ("includes", "cuts"):
                for x in ((doc or {}).get(k) or {}).get(lst) or []:
                    if x.get("name"): rows.append((x["name"], "", "", did, None))
        for x in (doc or {}).get("own") or []:   # eigene Kartenideen
            if x.get("name"): rows.append((x["name"], "", "", did, None))
    for iid, doc in (imports or {}).items():
        for r in (doc or {}).get("rows", []):
            if r.get("n") and not r.get("skip"): rows.append((r["n"], r.get("s", ""), r.get("c", ""), "imports", None))
    for did, d in decks.items():
        for s in d.get("sections", []):
            for c in s["cards"]: rows.append((c["n"], c.get("s", ""), c.get("c", ""), did, c.get("sid")))
    for cid, ch in coll.items():
        for r in ch.get("rows", []): rows.append((r["n"], r.get("s", ""), r.get("c", ""), "binder-" + slug(r.get("b", "Sammlung")), r.get("sid")))
    return rows

def prepare(a):
    gen = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    decks, coll = load_dir(os.path.join(a.dump, "decks")), load_dir(os.path.join(a.dump, "collection"))
    ai_docs, imp_docs = load_dir(os.path.join(a.dump, "ai")), load_dir(os.path.join(a.dump, "imports"))
    imgs = load_dir(os.path.join(a.dump, "images"))
    cur = max(imgs.values(), key=lambda x: x.get("gen", ""), default=None) if imgs else None
    if a.images_seed: cur = json.load(open(a.images_seed))
    sheets = list(cur["sheets"]) if cur else []
    pos = dict(cur.get("pos", {})) if cur else {}
    rows = card_rows(decks, coll, ai_docs, imp_docs)
    names = {front(r[0]) for r in rows} | {norm(r[0]) for r in rows}
    bulk, tags = download_sources()
    by_sn, by_id, by_name, sets = {}, {}, {}, {}
    for c in read_bulk(bulk):
        nm_keys = {norm(c["name"])} | {norm(x) for x in c["name"].split(" // ")}
        sets[c["set"]] = [c.get("set_name", ""), (c.get("released_at") or "")[:4]]
        if not (nm_keys & names): continue
        face = c if "image_uris" in c else (c.get("card_faces") or [{}])[0]
        rec = {"id": c["id"], "name": c["name"], "set": c["set"], "num": c["collector_number"], "rel": c.get("released_at", ""),
               "cm": c.get("cardmarket_id"), "mv": (c.get("multiverse_ids") or [None])[0], "img": (face.get("image_uris") or {}).get("normal"),
               "oid": c.get("oracle_id") or (c.get("card_faces") or [{}])[0].get("oracle_id"), "type": c.get("type_line", ""),
               "mc": c.get("mana_cost") or " // ".join(f.get("mana_cost", "") for f in c.get("card_faces", []) if f.get("mana_cost")),
               "cmc": c.get("cmc"), "ci": "".join(c.get("color_identity", [])), "kw": c.get("keywords", []),
               "txt": c.get("oracle_text") or "\n//\n".join(f.get("oracle_text", "") for f in c.get("card_faces", [])),
               "paper": "paper" in c.get("games", []) and not c.get("digital"), "promo": c.get("promo", False), "lang": c.get("lang")}
        by_id[c["id"]] = rec
        by_sn[(c["set"], c["collector_number"].lower())] = rec
        for k in nm_keys: by_name.setdefault(k, []).append(rec)
    def best_by_name(n):
        cands = by_name.get(norm(n)) or by_name.get(front(n)) or []
        cands = sorted(cands, key=lambda r: (r["paper"], not r["promo"], bool(r["img"]), r["rel"]), reverse=True)
        return cands[0] if cands else None
    def resolve(n, s, c, sid):
        if sid and sid in by_id: return by_id[sid]
        if s and c and (s.lower(), c.lower()) in by_sn:
            r = by_sn[(s.lower(), c.lower())]
            if norm(n) in {norm(r["name"])} | {norm(x) for x in r["name"].split(" // ")}: return r
        return best_by_name(n)
    resolved, missing = {}, []
    for n, s, c, grp, sid in rows:
        k = key(n, s, c)
        if k in resolved: continue
        r = resolve(n, s, c, sid)
        if r: resolved[k] = (r, grp)
        else: missing.append(k)
    # Bilder
    need = {}
    for k, (r, grp) in resolved.items():
        if r["img"] and r["id"] not in pos and r["id"] not in need: need[r["id"]] = (r["img"], grp)
    os.makedirs(os.path.join(CACHE, "img"), exist_ok=True)
    from PIL import Image
    def fetch(item):
        sid, (url, _) = item; p = os.path.join(CACHE, "img", sid + ".jpg")
        if os.path.exists(p): return
        try:
            im = Image.open(io.BytesIO(get(url, binary=True))).convert("RGB").resize((W, H), Image.LANCZOS); im.save(p, quality=82)
        except Exception as e: print("Bild fehlgeschlagen", sid, e)
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(fetch, need.items()))
    up = os.path.join(a.out, "upload"); os.makedirs(up, exist_ok=True)
    groups = {}
    for sid, (_, grp) in need.items():
        if os.path.exists(os.path.join(CACHE, "img", sid + ".jpg")): groups.setdefault(grp, []).append(sid)
    new_sheets = []
    for grp, sids in sorted(groups.items()):
        for i in range(0, len(sids), PER):
            chunk = sids[i:i + PER]; rws = (len(chunk) + COLS - 1) // COLS; n = len(sheets) + len(new_sheets)
            fn = f"{grp}-{gen}-{i // PER}.jpg"
            sheet = Image.new("RGB", (COLS * W, rws * H), (20, 20, 20))
            for j, sid in enumerate(chunk):
                sheet.paste(Image.open(os.path.join(CACHE, "img", sid + ".jpg")), ((j % COLS) * W, (j // COLS) * H)); pos.setdefault(sid, []).append([n, j])
            sheet.save(os.path.join(up, fn), quality=76, optimize=True, progressive=True)
            new_sheets.append({"deck": grp, "file": fn, "rows": rws})
    # Preise
    pg = {p["idProduct"]: p for p in json.load(open(os.path.join(CACHE, "pg.json")))["priceGuides"]}
    pg_date = json.load(open(os.path.join(CACHE, "pg.json"))).get("createdAt", "")[:10]
    prods = json.load(open(os.path.join(CACHE, "ps.json")))["products"]
    meta_of = {p["idProduct"]: p["idMetacard"] for p in prods}; by_meta = {}
    for p in prods: by_meta.setdefault(p["idMetacard"], []).append(p["idProduct"])
    def trend(pid):
        g = pg.get(pid); return (r2(g.get("trend")) or r2(g.get("avg30"))) if g else None
    def minp(cm):
        m = meta_of.get(cm); vals = [v for v in (trend(p) for p in by_meta.get(m, [])) if v] if m else []
        return min(vals) if vals else None
    info = {}
    for k, (r, grp) in resolved.items():
        e = {"sid": r["id"]}
        if r["cm"]:
            e["p"] = r["cm"]; g = pg.get(r["cm"])
            if g: e.update({x: r2(g.get(y)) for x, y in [("a30", "avg30"), ("tr", "trend"), ("lo", "low"), ("a30f", "avg30-foil"), ("trf", "trend-foil")]})
            e["min"] = minp(r["cm"])
        if r["id"] in pos: e["im"] = pos[r["id"]]
        if r["mv"]: e["mv"] = r["mv"]
        if norm(r["name"]) != k.split("|")[0]: e["nm"] = r["name"]
        info[k] = {x: y for x, y in e.items() if y is not None}
    # Oracle + Tags + Editionen pro Name
    tag_of = {}
    for tag, ids in tags.items():
        for oid in ids: tag_of.setdefault(oid, []).append(TAGS[tag])
    oracle, prints = {}, {}
    for k, (r, grp) in resolved.items():
        nk = front(k.split("|")[0])
        if nk in oracle: continue
        oracle[nk] = {x: y for x, y in {"n": r["name"], "mc": r["mc"], "cmc": r["cmc"], "ci": r["ci"], "t": r["type"], "o": r["txt"],
                      "kw": r["kw"] or None, "tg": tag_of.get(r["oid"])}.items() if y not in (None, "", [])}
        allp = [x for x in by_name.get(norm(r["name"]), []) if x["paper"]]
        allp.sort(key=lambda x: x["rel"], reverse=True)
        prints[nk] = [[x["set"], x["num"], x["rel"][:4], trend(x["cm"]) if x["cm"] else None] for x in allp]
    used_sets = {p[0] for v in prints.values() for p in v}
    setmap = {s: sets[s] for s in used_sets if s in sets}
    # Dokumente
    def chunks(d, limit):
        out, cur_ = [], {}
        for k_ in sorted(d):
            cur_[k_] = d[k_]
            if len(json.dumps(cur_, ensure_ascii=False)) > limit: out.append(cur_); cur_ = {}
        if cur_: out.append(cur_)
        return out
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    docs = []
    for coll_name, data, field, limit in [("cardinfo", info, "cards", 180000), ("oracle", oracle, "cards", 180000), ("prints", prints, "cards", 180000)]:
        parts = chunks(data, limit)
        for i, part in enumerate(parts):
            body = {"gen": gen, "part": i, "parts": len(parts), field: part, "at": now, "priceDate": pg_date}
            if coll_name == "prints" and i == 0: body["sets"] = setmap
            docs.append((coll_name, f"g{gen}-{i}", body))
    images_doc = {"gen": gen, "at": now, "cols": COLS, "w": W, "h": H, "sheets": sheets + new_sheets, "pos": pos, "parts": 1, "part": 0,
                  "unknown": missing}  # Karten, die Scryfall nicht kennt: die Vorprüfung (check) ignoriert sie
    old = {}
    for c_ in ["cardinfo", "oracle", "prints", "images"]:
        d = os.path.join(a.dump, c_)
        old[c_] = [f[:-5] for f in os.listdir(d) if f.endswith(".json")] if os.path.isdir(d) else []
    json.dump({"gen": gen, "docs": [[c_, i, b] for c_, i, b in docs], "images": images_doc, "new_sheets": [s["file"] for s in new_sheets],
               "old": old}, open(os.path.join(a.out, "state.json"), "w"), ensure_ascii=False)
    plan = {"gen": gen, "cards": len(resolved), "missing": missing[:50], "missing_count": len(missing), "new_images": sum(len(v) for v in groups.values()),
            "upload_files": [s["file"] for s in new_sheets], "price_date": pg_date, "docs": len(docs)}
    json.dump(plan, open(os.path.join(a.out, "plan.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(plan, ensure_ascii=False, indent=1))
    if not new_sheets: finalize(a)

def radar(a):
    """Neuerscheinungs-Radar: neue Karten (Erstdruck) seit --since bei Scryfall und je Deck die Kandidaten,
    die in seine Farbidentität passen und noch nicht drinstehen. Die Auswahl trifft danach Claude (siehe tools/radar.md)."""
    from datetime import date
    decks = load_dir(os.path.join(a.dump, "decks"))
    ora = {}
    parts = load_dir(os.path.join(a.dump, "oracle"))
    gen = max((x.get("gen", "") for x in parts.values()), default="")
    for x in parts.values():
        if x.get("gen") == gen: ora.update(x.get("cards", {}))
    today = date.today().isoformat()
    q = f"date>={a.since} date<={today} game:paper not:reprint -is:funny -t:token -t:emblem"
    found = sf_all("/cards/search", q=q, unique="cards", order="released")
    ub = {c["name"] for c in sf_all("/cards/search", q=q + " is:universesbeyond", unique="cards")}   # Simon: Universes Beyond eher nicht
    cards = {}
    for c in found:
        faces = c.get("card_faces") or []
        txt = c.get("oracle_text") or "\n//\n".join(f.get("oracle_text", "") for f in faces)
        cards[c["name"]] = {"typ": c.get("type_line", ""), "mana": c.get("mana_cost") or " // ".join(f.get("mana_cost", "") for f in faces if f.get("mana_cost")),
            "cmc": c.get("cmc"), "ci": "".join(c.get("color_identity", [])), "text": txt[:600], "bild": face_img(c),
            "eur": (c.get("prices") or {}).get("eur") or (c.get("prices") or {}).get("eur_foil"), "set": c.get("set_name", ""),
            "commander_legal": (c.get("legalities") or {}).get("commander") == "legal",
            "universes_beyond": c["name"] in ub}
    def ci_of(n):
        o = ora.get(front(n)) or ora.get(norm(n))
        if o: return o.get("ci", "")
        c = sf("/cards/named", exact=n)
        return "".join(c.get("color_identity", [])) if c else ""
    out_decks = []
    for did, d in sorted(decks.items()):
        fmt = d.get("format") or ("commander" if d.get("category") in ("commander", "build") else "cube" if d.get("category") == "cube" else "constructed")
        if fmt == "dandan" or re.search(r"dand[aâ]n", d.get("name", ""), re.I): continue
        secs = d.get("sections", [])
        names = {front(c["n"]) for s_ in secs for c in s_["cards"]}
        cmd = [c["n"] for s_ in secs if s_["name"] == "COMMANDER" for c in s_["cards"]]
        if fmt == "commander" and cmd: ci = set("".join(ci_of(n) for n in cmd))
        elif fmt == "cube": ci = set("WUBRG")
        else: ci = set("".join(ci_of(c["n"]) for s_ in secs if s_["name"] != "MAYBEBOARD" for c in s_["cards"]))
        cands = [n for n, x in cards.items() if set(x["ci"]) <= ci and front(n) not in names and (fmt != "commander" or x["commander_legal"])]
        out_decks.append({"id": did, "name": d.get("name"), "format": fmt, "ci": "".join(c for c in "WUBRG" if c in ci),
            "goal": d.get("goal", ""), "aiRules": d.get("aiRules", ""), "plWant": d.get("plWant"), "commander": cmd, "kandidaten": cands})
    res = {"since": a.since, "today": today, "sets": sorted({x["set"] for x in cards.values()}), "karten": cards, "decks": out_decks}
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"since": a.since, "neue_karten": len(cards), "sets": res["sets"],
        "kandidaten_je_deck": {x["id"]: len(x["kandidaten"]) for x in out_decks}}, ensure_ascii=False, indent=1))

def check(a):
    """Schnelle Vorprüfung ohne Downloads: Gibt es Karten (Decks, Sammlung, KI-Vorschläge, Imports) ohne Kartendaten/Bild?
    Nur dann ist ein voller Abgleich nötig (außer an Preis-Tagen)."""
    decks, coll = load_dir(os.path.join(a.dump, "decks")), load_dir(os.path.join(a.dump, "collection"))
    ai_docs, imp_docs = load_dir(os.path.join(a.dump, "ai")), load_dir(os.path.join(a.dump, "imports"))
    info = {}
    for d in load_dir(os.path.join(a.dump, "cardinfo")).values(): info.update(d.get("cards", {}))
    imgs = load_dir(os.path.join(a.dump, "images"))
    cur = max(imgs.values(), key=lambda x: x.get("gen", ""), default={}) if imgs else {}
    unknown = set(cur.get("unknown", []))
    names = {front(k.split("|")[0]) for k in info}
    new = sorted({n for n, s, c, grp, sid in card_rows(decks, coll, ai_docs, imp_docs)
                  if key(n, s, c) not in info and front(n) not in names and key(n, s, c) not in unknown})
    if not info: new = ["(keine Kartendaten im Dump)"]
    print(json.dumps({"neue_karten": new[:50], "anzahl": len(new), "voller_abgleich_noetig": bool(new)}, ensure_ascii=False, indent=1))

def finalize(a):
    st = json.load(open(os.path.join(a.out, "state.json")))
    img = st["images"]; ids = {}
    ap = os.path.join(a.out, "assets.txt")
    if os.path.exists(ap):
        for line in open(ap):  # akzeptiert "<datei> <id>" oder die Ergebniszeilen des Artifact-Uploads
            m = re.search(r"([\w.+-]+\.jpg)\b.*?([0-9a-f]{32})", line)
            if m: ids[m.group(1)] = m.group(2)
    for s in img["sheets"]:
        if not s.get("url"):
            if s["file"] not in ids: sys.exit(f"Asset-ID fehlt für {s['file']} (assets.txt)")
            s["url"] = "/_blob/" + ids[s["file"]]
    docs = st["docs"] + [["images", "g" + st["gen"], img]]
    bdir = os.path.join(a.out, "batches"); ddir = os.path.join(a.out, "docs"); os.makedirs(bdir, exist_ok=True); os.makedirs(ddir, exist_ok=True)
    batches, cur, size = [], [], 0
    for c_, i, body in docs:
        p = os.path.join(ddir, f"{c_}__{i}.json"); json.dump(body, open(p, "w"), ensure_ascii=False)
        sz = os.path.getsize(p)
        if cur and (size + sz > 850000 or len(cur) >= 45): batches.append(cur); cur, size = [], 0
        cur.append({"op": "set", "collection": c_, "doc_id": i, "file_path": os.path.abspath(p)}); size += sz
    if cur: batches.append(cur)
    for n, b in enumerate(batches): json.dump(b, open(os.path.join(bdir, f"batch_{n:02d}.json"), "w"), indent=1)
    dels = [{"op": "delete", "collection": c_, "doc_id": i, "if_version": 1} for c_, lst in st["old"].items() for i in lst]
    json.dump(dels, open(os.path.join(a.out, "deletes.json"), "w"), indent=1)
    print(f"{len(batches)} Batches in {bdir}, {len(dels)} alte Dokumente in deletes.json")

# ---------- Import-Stapel ergänzen ----------
SF = "https://api.scryfall.com"
def sf(path, **params):
    """Scryfall-Abfrage mit Pause (Rate-Limit); liefert None bei 404."""
    url = path if path.startswith("http") else SF + path + ("?" + urllib.parse.urlencode(params) if params else "")
    time.sleep(0.11)
    try: return get(url, tries=3)
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise
def sf_all(path, **params):
    j, out = sf(path, **params), []
    while j:
        out += j.get("data", [])
        j = sf(j["next_page"]) if j.get("has_more") else None
    return out
def face_img(c):
    f = c if "image_uris" in c else (c.get("card_faces") or [{}])[0]
    return (f.get("image_uris") or {}).get("normal", "")
def find_card(n, lang):
    """Englische Karte zu einem Namen; deutsche (oder andere) gedruckte Namen werden über lang:xx + include_multilingual ins Englische übersetzt."""
    c = sf("/cards/named", exact=n)
    if c: return c, ""
    for lg in dict.fromkeys([l for l in (lang, "de") if l and l != "en"]):
        res = sf_all("/cards/search", q=f'"{n}" lang:{lg}', include_multilingual="true", unique="prints")
        hit = [x for x in res if norm(x.get("printed_name") or "") == norm(n)] or res
        if hit: return sf("/cards/named", exact=hit[0]["name"]), hit[0].get("printed_name") or n
    c = sf("/cards/named", fuzzy=n)
    return (c, "") if c else (None, "")
def enrich(a):
    raw = json.load(open(a.doc, encoding="utf-8"))
    doc = raw.get("data", raw) if isinstance(raw, dict) and "rows" not in raw else raw
    ver = raw.get("version") if doc is not raw else None
    done, missing = [], []
    for r in doc.get("rows", []):
        if r.get("cands") and not a.all or r.get("done"): continue
        card, printed = find_card(r["n"], r.get("lang", "en"))
        if not card: missing.append(r["n"]); continue
        oid = card.get("oracle_id") or (card.get("card_faces") or [{}])[0].get("oracle_id")
        prints = [x for x in sf_all("/cards/search", q=f"oracleid:{oid}", unique="prints", order="released", dir="desc") if "paper" in x.get("games", [])]
        de = {(x["set"], x["collector_number"]) for x in sf_all("/cards/search", q=f"oracleid:{oid} lang:de", unique="prints", include_multilingual="true")}
        cands = [[x["set"], x["collector_number"], (x.get("released_at") or "")[:4], x.get("set_name", ""),
                  float(x["prices"]["eur"]) if (x.get("prices") or {}).get("eur") else None, face_img(x),
                  1 if (x["set"], x["collector_number"]) in de else 0] for x in prints]
        old = r["n"]
        r["n"] = card["name"]; r["cands"] = cands
        r["t"] = r.get("t") or card.get("type_line", "")
        r["mc"] = r.get("mc") or card.get("mana_cost") or " // ".join(f.get("mana_cost", "") for f in card.get("card_faces", []) if f.get("mana_cost"))
        r["lang"] = "en"; r.pop("dn", None)   # alle Karten auf Englisch (Simons Regel)
        if len(cands) == 1 and not r.get("s"): r["s"], r["c"] = cands[0][0].upper(), cands[0][1]
        done.append(f"{old} -> {r['n']} ({len(cands)} Editionen)")
    out = os.path.abspath(a.out)
    json.dump(doc, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(done)); print(f"{len(done)} ergänzt, nicht gefunden: {missing}")
    print(f"Zurückschreiben (nur nach Freigabe): ArtifactData set, collection imports, doc_id {a.id or '<id>'}, file_path {out}, if_version {ver or '<version>'}")

FOLDER = {"commander": "commander/decks", "build": "commander/builds", "andere": "andere-formate", "andere-build": "andere-formate", "cube": "cube", "kuchentischdecks": "andere-formate/kuechentisch"}
SECTEXT = {"SIDEBOARD": "GEPLANTE INCLUDES"}
def deck_text(d):
    def dst(sec): return "m" if sec == "SIDEBOARD" else "o"
    out = [f"// {n}" for n in (d.get("notes") or "").splitlines()]
    for s in d.get("sections", []):
        if out: out.append("")
        out.append(f"[{SECTEXT.get(s['name'], s['name'])}]")
        for c in s["cards"]:
            l = f"{c['q']} {c['n']}" + (f" ({c['s']})" if c.get("s") else "") + (f" {c['c']}" if c.get("s") and c.get("c") else "")
            l += " *F*" if c.get("f") else ""; l += " *E*" if c.get("e") else ""
            if c.get("st") and c["st"] != dst(s["name"]): l += " #" + {"o": "original", "p": "proxy", "m": "fehlt"}[c["st"]]
            out.append(l)
    return "\n".join(out) + "\n"

def backup(a):
    """Schreibt Decks und Sammlung aus dem Dump als Sicherung ins Repo (Textformat des Deckkastens)."""
    decks, coll = load_dir(os.path.join(a.dump, "decks")), load_dir(os.path.join(a.dump, "collection"))
    written = []
    for did, d in sorted(decks.items()):
        rel = d.get("source")
        fmt = d.get("format") or ("commander" if d.get("category") in ("commander", "build") else "cube" if d.get("category") == "cube" else "andere")
        folder = FOLDER.get(d.get("category")) or {"commander": "commander/decks", "cube": "cube"}.get(fmt, "andere-formate")
        if not rel or not rel.startswith(folder):
            name = d["name"] if d.get("category") != "andere-build" else "[Build] " + d["name"]
            rel = f"{folder}/{name}.txt" if folder != "cube" else "cube/Cube.txt"
        p = os.path.join(a.repo, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(deck_text(d)); written.append(rel)
    rows = sorted((r for ch in coll.values() for r in ch.get("rows", [])), key=lambda r: (r.get("b", ""), r["n"], r.get("s", "")))
    lines = ["// Sammlung (physischer Bestand) – Sicherung aus dem Deckkasten. Hauptquelle ist der Deckkasten.", "// Format: Anzahl Name (SET) Nr *F* | Ordner | Sprache"]
    for r in rows:
        l = f"{r['q']} {r['n']}" + (f" ({r['s']})" if r.get("s") else "") + (f" {r['c']}" if r.get("s") and r.get("c") else "") + (" *F*" if r.get("f") else "") + (" *E*" if r.get("e") else "")
        lines.append(f"{l} | {r.get('b', '')} | {r.get('lang', 'en')}")
    p = os.path.join(a.repo, "sammlung", "Sammlung.txt"); open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n"); written.append("sammlung/Sammlung.txt")
    stale = [os.path.relpath(os.path.join(dp, f), a.repo) for fold in set(FOLDER.values()) for dp, _, fs in os.walk(os.path.join(a.repo, fold)) for f in fs if f.endswith(".txt")]
    print("geschrieben:", len(written)); print("nicht mehr im Deckkasten:", sorted(set(stale) - set(written)))

KIDX_BAD = {"token", "double_faced_token", "art_series", "emblem", "scheme", "planar", "vanguard", "reversible_card"}
def kartenindex(a):
    """Kompletter Kartenbestand (Scryfall oracle_cards) als Suchindex für die KI der App: Collection `cards`.
    Zeile: [name, mana, typ, text (ohne Erinnerungstext, max. 320 Zeichen), farbidentität, mv, stärke/widerstand, jahr (Ersterscheinung), eur, game_changer]
    Etwa alle zwei Wochen (und nach neuen Sets) neu einlesen; siehe anleitung.md."""
    os.makedirs(a.out, exist_ok=True)
    uri = [d for d in get("https://api.scryfall.com/bulk-data")["data"] if d["type"] == "oracle_cards"][0]
    raw = get(uri.get("jsonl_download_uri") or uri["download_uri"], binary=True)
    p = os.path.join(a.out, "oracle_cards.gz"); open(p, "wb").write(raw if raw[:2] == b"\x1f\x8b" else gzip.compress(raw))
    first = {}  # Jahr der Ersterscheinung (oracle_cards liefert nur irgendeinen Druck, z. B. eine Neuauflage)
    for x in sf_all("/cards/search", q="is:firstprint game:paper", unique="cards", order="released"):
        y = int((x.get("released_at") or "0")[:4]); first[x["name"]] = min(y, first.get(x["name"], y))
    rows = []
    for c in read_bulk(p):
        if c.get("layout") in KIDX_BAD or "paper" not in c.get("games", []) or c.get("set_type") in ("funny", "memorabilia", "token"): continue
        lg = c.get("legalities", {})
        if lg.get("vintage") == "not_legal" and lg.get("commander") == "not_legal": continue
        f = c.get("card_faces") if "oracle_text" not in c else None
        mana = c.get("mana_cost") if "mana_cost" in c else " // ".join(x.get("mana_cost", "") for x in f or [])
        txt = c.get("oracle_text") if f is None else " // ".join(x.get("oracle_text", "") for x in f)
        txt = re.sub(r" ?\([^()]*\)", "", txt or "")[:320]
        f0 = (f or [{}])[0]
        pt = f"{c['power']}/{c['toughness']}" if "power" in c else (f"{f0['power']}/{f0['toughness']}" if "power" in f0 else "")
        pr = c.get("prices", {}); eur = pr.get("eur") or pr.get("eur_foil"); usd = pr.get("usd")
        eur = round(float(eur), 2) if eur else (round(float(usd) * 0.92, 2) if usd else None)
        rows.append([c["name"], mana or "", c["type_line"], txt, "".join(c.get("color_identity", [])), int(c.get("cmc", 0)), pt, first.get(c["name"], int((c.get("released_at") or "0")[:4])), eur, 1 if c.get("game_changer") else 0])
    rows.sort(key=lambda r: r[0])
    gen = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    parts, cur, size = [], [], 0
    for r in rows:
        n = len(json.dumps(r, ensure_ascii=False).encode()) + 1
        if cur and size + n > 200000: parts.append(cur); cur, size = [], 0
        cur.append(r); size += n
    if cur: parts.append(cur)
    ddir = os.path.join(a.out, "docs"); bdir = os.path.join(a.out, "batches"); os.makedirs(ddir, exist_ok=True); os.makedirs(bdir, exist_ok=True)
    writes = []
    for i, part in enumerate(parts):
        fp = os.path.join(ddir, f"cards__g{gen}-{i}.json")
        json.dump({"gen": gen, "part": i, "parts": len(parts), "at": datetime.now(timezone.utc).isoformat(), "rows": part}, open(fp, "w"), ensure_ascii=False, separators=(",", ":"))
        writes.append({"op": "set", "collection": "cards", "doc_id": f"g{gen}-{i}", "file_path": os.path.abspath(fp)})
    for n in range(0, len(writes), 4): json.dump(writes[n:n + 4], open(os.path.join(bdir, f"batch_{n // 4:02d}.json"), "w"), indent=1)
    old = sorted(load_dir(os.path.join(a.dump, "cards"))) if a.dump else []
    json.dump([{"op": "delete", "collection": "cards", "doc_id": i, "if_version": 1} for i in old], open(os.path.join(a.out, "deletes.json"), "w"), indent=1)
    print(json.dumps({"gen": gen, "karten": len(rows), "dokumente": len(parts), "batches": (len(writes) + 3) // 4, "alte_dokumente": len(old)}, ensure_ascii=False))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p1 = sp.add_parser("prepare"); p1.add_argument("--dump", required=True); p1.add_argument("--out", required=True); p1.add_argument("--images-seed")
    p2 = sp.add_parser("finalize"); p2.add_argument("--out", required=True)
    pc = sp.add_parser("check"); pc.add_argument("--dump", required=True)
    pr = sp.add_parser("radar"); pr.add_argument("--dump", required=True); pr.add_argument("--since", required=True); pr.add_argument("--out", required=True)
    p3 = sp.add_parser("backup"); p3.add_argument("--dump", required=True); p3.add_argument("--repo", default=os.path.join(os.path.dirname(__file__), "..", ".."))
    p4 = sp.add_parser("enrich", help="Import-Stapel ohne cands über Scryfall ergänzen")
    p4.add_argument("--doc", required=True, help="imports-Dokument (ArtifactData get mit out_dir)"); p4.add_argument("--out", required=True)
    p4.add_argument("--id", default=""); p4.add_argument("--all", action="store_true", help="auch Zeilen mit vorhandenen cands neu laden")
    pk = sp.add_parser("kartenindex", help="kompletten Kartenbestand als Suchindex (Collection cards) vorbereiten")
    pk.add_argument("--out", required=True); pk.add_argument("--dump", default="", help="Dump mit DUMP/cards (alte Generation löschen)")
    a = ap.parse_args()
    if a.cmd == "backup": backup(a)
    elif a.cmd == "check": check(a)
    elif a.cmd == "radar": radar(a)
    elif a.cmd == "enrich": enrich(a)
    elif a.cmd == "kartenindex": kartenindex(a)
    else: os.makedirs(a.out, exist_ok=True); prepare(a) if a.cmd == "prepare" else finalize(a)
