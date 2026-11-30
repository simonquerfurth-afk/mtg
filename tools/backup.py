#!/usr/bin/env python3
"""Backup: schreibt Decks und Sammlung aus der Deckkasten-App als Importdateien ins Repo.

Aufruf: python3 tools/backup.py <dump-ordner>
<dump-ordner> enthält decks/*.json und collection/*.json, wie ArtifactData
(list mit out_dir) sie ablegt. Danach entsprechen die Dateien im Repo genau dem
Stand der App; Listen, die es in der App nicht mehr gibt, werden entfernt.
"""
import glob, json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTEXT = {"SIDEBOARD": "INCLUDES", "MAYBEBOARD": "CUTS"}
FOLDER = {"commander": "commander/decks", "build": "commander/builds",
          "andere": "andere-formate", "andere-build": "andere-formate",
          "dandan": "andere-formate", "kuchentischdecks": "kuechentischdecks"}
MANAGED = ["commander/decks", "commander/builds", "andere-formate", "kuechentischdecks", "sonstige"]
STTEXT = {"o": "original", "p": "proxy", "m": "fehlt"}


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    return d.get("data", d) if isinstance(d.get("data"), dict) else d


def line(c):
    s = f"{c['q']} {c['n']}"
    if c.get("s"):
        s += f" ({c['s']})"
        if c.get("c"):
            s += f" {c['c']}"
    if c.get("f"): s += " *F*"
    if c.get("e"): s += " *E*"
    return s


def def_st(sec):
    return "m" if sec == "SIDEBOARD" else "o"


def meta_lines(d):
    """Strategie, KI-Regeln und Power-Level aus der App als Kommentarzeilen."""
    out = []
    if (d.get("goal") or "").strip():
        lines = [l.strip() for l in d["goal"].split("\n") if l.strip()]
        out.append("// Strategie: " + lines[0])
        out += ["//   " + l for l in lines[1:]]
    if (d.get("aiRules") or "").strip():
        out.append("// KI-Regeln:")
        out += ["//   " + l.strip() for l in d["aiRules"].split("\n") if l.strip()]
    pl = [f"Ziel {d['plWant']}" if d.get("plWant") else "", f"aktuell {d['plNow']}" if d.get("plNow") else ""]
    if any(pl):
        out.append("// Power-Level: " + ", ".join(x for x in pl if x))
    return out


def deck_text(d):
    out = meta_lines(d)
    notes = [f"// {n}" for n in (d.get("notes") or "").split("\n") if n.strip()]
    if out and notes:
        out.append("// Notizen:")
    out += notes
    for s in d["sections"]:
        if out: out.append("")
        out.append(f"[{SECTEXT.get(s['name'], s['name'])}]")
        for c in s["cards"]:
            l = line(c)
            if c.get("st") and c["st"] != def_st(s["name"]):
                l += " #" + STTEXT[c["st"]]
            out.append(l)
    return "\n".join(out) + "\n"


def path_for(d):
    name = d["name"].replace("/", "-")
    if d["category"] == "cube":
        return "cube/Cube.txt"
    if d["category"] == "andere-build":
        name = "[Build] " + name
    folder = FOLDER.get(d["category"]) or f"sonstige/{d['category']}"
    return f"{folder}/{name}.txt"


def front(n):
    return n.split(" // ")[0].lower().replace("’", "'").strip()


def main(dump):
    decks = [load(p) for p in sorted(glob.glob(os.path.join(dump, "decks", "*.json")))]
    rows = [r for p in sorted(glob.glob(os.path.join(dump, "collection", "*.json")))
            for r in load(p).get("rows", [])]
    if not decks or not rows:
        sys.exit("Dump unvollständig – nichts geschrieben.")

    written = set()
    for d in decks:
        rel = path_for(d)
        os.makedirs(os.path.join(ROOT, os.path.dirname(rel)), exist_ok=True)
        open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(deck_text(d))
        written.add(rel)
    for folder in MANAGED:
        for p in glob.glob(os.path.join(ROOT, folder, "**", "*.txt"), recursive=True):
            rel = os.path.relpath(p, ROOT)
            if rel not in written:
                os.remove(p)

    # Sammlung nach Ordnern
    by_binder = defaultdict(list)
    for r in rows:
        by_binder[r.get("b") or "Sammlung"].append(r)
    out = ["// Sammlung = physischer Bestand (nur Originale), Backup aus dem Deckkasten"]
    for b in sorted(by_binder):
        out += ["", f"[{b}]"]
        out += [line(r) for r in sorted(by_binder[b], key=lambda r: (r["n"], r.get("s", ""), r.get("c", "")))]
    open(os.path.join(ROOT, "sammlung/Sammlung.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")

    # Binder = Bestand minus belegte Karten (Hauptliste + Includes aller Listen inkl. Cube; Cuts sind frei; Proxies belegen nichts)
    used = defaultdict(int)
    for d in decks:
        for s in d["sections"]:
            if s["name"] == "MAYBEBOARD":
                continue
            for c in s["cards"]:
                if (c.get("st") or def_st(s["name"])) != "p":
                    used[front(c["n"])] += c["q"]
    free = []
    for r in sorted(rows, key=lambda r: (r["n"], r.get("s", ""), r.get("c", ""))):
        k = front(r["n"])
        take = min(used[k], r["q"])
        used[k] -= take
        if r["q"] - take > 0:
            free.append({**r, "q": r["q"] - take})
    out = ["// Binder = Sammlung ohne Karten, die in Decks, Builds oder im Cube belegt sind (Hauptliste + Includes).",
           "// Cuts zählen zum Binder. Wird beim Backup automatisch neu erzeugt.", ""]
    out += [line(r) for r in free]
    open(os.path.join(ROOT, "sammlung/Binder.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{len(decks)} Listen, {sum(r['q'] for r in rows)} Karten Sammlung, {sum(r['q'] for r in free)} Karten Binder")


if __name__ == "__main__":
    main(sys.argv[1])
