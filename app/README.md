# Simons Deckkasten – Sicherung

App: https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C (Hauptquelle; diese Dateien sind nur Sicherungen).

- `deckkasten.html` – vollständiges HTML der veröffentlichten Seite (Stand 10.12.2026, Version 47 „Schlüsselkarten in der Werkstatt“).
- `tools/anleitung.md` – Anleitung für den Abgleich (liegt auch im Artifact unter `tools/anleitung.md`).
- `tools/sync.py` – Abgleich-Skript (im Artifact als `tools/sync.py.txt`): Bilder, Cardmarket-Preise, Editionen (`prints`), Kartentexte (`oracle`), Funktions-Tags; außerdem `backup` für die Repo-Sicherung.

Die Datenbank (Collections `decks`, `collection`, `cardinfo`, `oracle`, `prints`, `images`, `imports`, `ai`, `cards`) liegt nicht hier, sondern im Artifact (`ArtifactData`).

## Schlüsselkarten in der Werkstatt (Version 47)

Neuer Abschnitt „Schlüsselkarten“ oben in der KI-Werkstatt. Quelle: `ai/<deck-id>.keys` = `{ at, analyse?, cards: [{ name, grund, bild }] }` (bis 10 Karten je Deck, `bild` wie bei `deep`). „★ Bestätigen“ (oder „Alle bestätigen“) schreibt je Karte „• Nicht cutten: Karte – Grund“ in die Deckregeln, genau wie ★ im Kartenblatt; „Ablehnen“ merkt `handled["keys:no:<Name>"]` („Wieder in die Liste“ nimmt das zurück). Bereits markierte Karten erscheinen unter „Bestätigt“.

Allgemeine KI-Regeln ab 10.12.2026: Die beste Karte zählt, Zukauf ist normal; freie Sammlungskarten werden nicht mehr bevorzugt (Häkchen „Sammlung bevorzugen“ standardmäßig aus), außer die Deckregeln verlangen es (Kykar, Tinybones). Ramp: 2 Mana klar bevorzugt, teurer nur mit Synergie oder starkem Eigeneffekt; bei 2- und 3-Mana-Commandern ist 1-Mana-Ramp noch besser.

## Schlüsselkarten (Version 46)

Im Kartenblatt einer Deckkarte gibt es „★ Als Schlüsselkarte markieren“. Das schreibt die Regelzeile „• Nicht cutten: Karte – Schlüsselkarte“ in die Deckregeln (Begründung dort anpassbar); „Kein Schlüssel mehr“ nimmt sie wieder heraus. Die KI schlägt Schlüsselkarten nur nachrangig als Cut vor, dann mit „Früher abgelehnt“-Hinweis und einer Alternative, die selbst keine solche Regel hat (gleiche Logik wie Version 45).

## Abgelehnte Karten dürfen wiederkommen (Version 45)

Abgelehnte Vorschläge („• Nicht vorschlagen/Nicht cutten: Karte – Grund“ in den Deckregeln) sind nicht mehr für immer gesperrt. Die KI darf eine solche Karte erneut vorschlagen, wenn Simons damaliger Grund nicht mehr greift. Dann setzt sie `wieder: true` und gibt immer `alternative: {name, grund}` mit (alle Formate: schnelle Vorschläge, Chat-Werkzeug `vorschlag`, Tiefenrecherche). Die Werkstatt zeigt solche Karten mit rotem Hinweis „Früher abgelehnt – dein Grund: …“ und der Alternative (Liste und Kartenblatt). Alte Vorschläge ohne `wieder` bleiben verborgen wie bisher. Lehnt Simon erneut ab, wird die Regelzeile ersetzt (nicht verdoppelt) und `wieder` am Vorschlag gelöscht.

## KI: kompletter Kartenbestand (Version 44)

Die App-KI kannte bisher nur Karten aus Decks und Sammlung; alles andere kam aus dem Gedächtnis des Modells, das die neuesten Sets nicht kennt (Beispiel: The Queen of Dale, Herbst 2026). Jetzt liegt der komplette Kartenbestand (Scryfall `oracle_cards`, nur Papier, ohne Tokens/Funny-Sets, rund 31.500 Karten) in der Collection `cards` (Generationen `g<gen>-<teil>`, je ca. 200 KB, Zeile `[name, mana, typ, text, farbidentität, mv, p/t, jahr der Ersterscheinung, eur, game_changer]`). Erzeugt mit `sync.py kartenindex`, aufgefrischt im Abgleich am 1. und 15. (`tools/anleitung.md`, Schritt 6). Die Seite lädt den Index erst, wenn die KI ihn braucht.

- Werkzeug `kartensuche` (Text mit `&`/Regex, Name, Typ, Farbidentität, MV, Höchstpreis, „seit Jahr“, Sortierung mv/neu/preis, max. 40 Treffer, mit „frei“-Angabe).
- `karteninfo` schlägt unbekannte Namen im Index nach.
- Alle KI-Aufträge (Vorschläge, Chat, Kartenidee, Rückfrage) sagen: breit suchen, auch neue Sets, nichts Abgelehntes wiederholen. Die Tiefenrecherche sucht jetzt vor allem mit der Scryfall-Suche (EDHREC/Commander Spellbook nur noch bei Commander-Decks) und beachtet „Nicht vorschlagen“ und Erledigtes.

## Want- und Druckliste: Decks ein- und ausschalten (Version 43)

Wantliste und Proxy-Druckliste haben einen Bereich „Decks“: je Kategorie ein Häkchen (ganze Kategorie an/aus, halb = einige Decks aus) mit „nur diese“ und darunter je Deck ein Chip mit der Zahl seiner Karten auf der Liste (antippen = Deck ein-/ausblenden); oben „alle“ und „keine“. Gezeigt werden Decks mit Karten auf der Liste. Zählen, Kopieren (Cardmarket, Druckliste) und „Alle als gedruckt markieren“ gelten nur für die eingeschalteten Decks; die Zähler im Regal bleiben ungefiltert. Gespeichert pro Gerät in `localStorage` `dk-flt` (`off` = Kategorien, `doff` = Deck-IDs).

## Umbauliste: Karte groß ansehen (Version 41)

In der Umbauliste hakt nur noch die Checkbox ab. Ein Tipp auf den Rest der Zeile (Bild, Text) öffnet das Kartenblatt der Karte im betroffenen Deck (Include, Cut bzw. fehlende/Proxy-Kopie): Kartentext, Preise, Status, „In der Sammlung: N×, davon M× frei“ und alle Decks mit Status. Die Angabe „davon frei“ steht seitdem in jedem Kartenblatt.

## Ein Ordner für alle Originale (Version 40)

Alle Originale liegen im Ordner „Simson“ (Konstante `BINDER`). Die früheren Ordner „Disa Precon (Collector)“, „Ms. Bumbleflower Precon“, „Talrand, Sky Summoner“ und „Zugänge 14.11.2026“ sind aufgelöst, ihre Karten stehen in „Simson“ (gleiche Einträge zusammengeführt). Die App fragt nirgends mehr nach einem Ordner (Sammlung hinzufügen, Kartenblatt, Mehrfachauswahl, Import, Konflikte); Filter, Tabellenspalte und Zähler für Ordner sind entfernt. Ordner kommen erst wieder, wenn Simon sie braucht.

## Konflikte: Karten direkt in die Sammlung nachtragen (Version 39)

Besitzt Simon eine Karte doch öfter, als die Sammlung kennt, trägt er sie ohne Umweg über die Sammlungsansicht nach:
- **Konflikte**: je Karte „+N in die Sammlung“ (N = fehlende Originale, schließt den Konflikt) und bei N > 1 zusätzlich „+1 in die Sammlung“; ebenso in der eingeklappten Gruppe „nicht in der Sammlung“. Edition und Foil kommen vom Deckeintrag (der erste mit Set). Ziel ist immer der Ordner „Simson“ (seit Version 40).
- **Kartenblatt** (Deck, Wantliste, KI-Vorschlag): bei „In der Sammlung“ der Knopf „+1 in die Sammlung“ mit der Edition der Karte.

## Partien-Tagebuch, Probehand & Mana-Check, Neuerscheinungs-Radar (Version 42)

**Partien-Tagebuch** – Knopf „Partien“ im Deck. Collection `games`, ein Dokument je Deck (`games/<deck-id>`): `{ list: [{ id, at: "YYYY-MM-DD", res: "win"|"2"|"3"|"4"|"loss"|"", opp, stars: [Karten], dead: [Karten], note }] }`, neueste zuerst. Kein Feld ist Pflicht. Auswertung: Partien, Siege, Ø Platz, „hat oft geglänzt“, „war oft tot“. Im Deckkopf eine Zeile „Partien: …“. Die KI bekommt über `deckBrief` eine Kurzfassung (Zähler, glänzende/tote Karten, letzte Notizen) – in schnellen Vorschlägen, Gespräch, Kartenidee, Diskussion und Tiefenrecherche.

**Probehand & Mana-Check** – in „Analyse“. Probehand: 7 Karten aus dem Ziel-Build (ohne Commander/Cuts), London-Mulligan (in Commander erster Mulligan frei, Karten für unten antippen), danach Karte für Karte ziehen. Mana-Check: Simulation mit 4.000 Starthänden – Ø Länder, Anteil 2–4 Länder, „2-Mana-Ramp in Runde 2“ (≥ 2 Länder und eine Ramp-Karte ≤ 2 Mana unter den ersten 9 Karten), Commander pünktlich (Zug-für-Zug: ziehen ab Zug 1, ein Land pro Zug, Ramp sofort, wirkt ab dem nächsten Zug), Farbsymbole gegenüber Farbquellen der Länder.

**Neuerscheinungs-Radar** – geplante Aufgabe „Deckkasten: Neuerscheinungs-Radar (3. und 17.)“, 4:37 Uhr, Anleitung `tools/radar.md` (im Artifact und hier), Skriptteil `sync.py radar --dump --since --out` (neue Erstdrucke seit `since` bei Scryfall, Kennzeichen Universes Beyond, je Deck Kandidaten in Farbidentität). Claude wählt höchstens 5 Karten je Deck und schreibt sie als `ai/<deck-id>.radar` (Format wie `deep`, mit `bild`); Stand in `meta/radar` (`checked`, `sets`, `decks: {id: Anzahl}`). Die App zeigt „Neuerscheinungen“ in der KI-Werkstatt (Quelle `radar`, rein/raus wie gewohnt) und einen Hinweis im Deckkopf. Der tägliche Abgleich liest `radar` und `own` mit, damit die Karten Bilder bekommen.

## Freies Gespräch in der KI-Werkstatt (Version 38)

Ganz oben in der Werkstatt: „Mit der KI sprechen“ (Gespräch über das ganze Deck, mit Schnellfragen und Spracheingabe). Die KI kennt Deck, Strategie, Regeln, die aktuelle Vorschlagsliste und – wenn verfügbar – die Werkzeuge `freie_karten` und `karteninfo`.
- Karten, die sie empfiehlt oder zum Rausnehmen vorschlägt, und Karten, die Simon ins Gespräch bringt (mit Urteil), legt sie über das Werkzeug `vorschlag` in die Vorschlagsliste; ohne Werkzeuge über einen ```` ```vorschlaege ```` -Block am Antwortende, den die App ausliest und ausblendet.
- Die Liste ist `ai/<deck-id>.quick` (dieselbe wie bei „Schnelle Vorschläge“, Überschrift „Vorschläge“); Einträge aus dem Gespräch tragen `chat: true` und `quelle` („Gespräch“ / „Simons Idee“, ggf. `urteil`). Neue schnelle Vorschläge behalten offene Gesprächs-Karten.
- Gespräch gespeichert in `ai/<deck-id>.chat` (höchstens 40 Beiträge; Antworten der KI mit `added`: welche Karten in die Liste kamen). „Neues Gespräch“ leert es.
- Neue Reihenfolge: Gespräch → Knöpfe (Schnelle Vorschläge, Tiefenrecherche; Wunsch und Erklärung zum Aufklappen) → Vorschläge → Tiefenrecherche → eingeklappt: „Karte gezielt einschätzen lassen“ und „Strategie & Regeln“.

## Umbauliste und Konflikte (Version 37)

**Umbauliste** (Regal → Listen): alle physischen Handgriffe über alle Decks, filterbar nach Decks, sortierbar „nach Deck“ oder „nach Fundort“ (Ordner, Deck, Druckliste).
- Schrittarten: *Rein* (Include einstecken), *Umzug* (Original steckt als Cut in einem anderen Deck), *Original einsetzen* (Karte fehlt in der Hauptliste, freies Original vorhanden), *Proxy tauschen* (Proxy durch freies Original ersetzen), *Raus* (Cut herausnehmen: zurück in den Ordner, Proxy aussortieren).
- Vergabe der Originale: zuerst fehlende Karten der Hauptlisten, dann Includes, dann Proxy-Tausch; Quelle zuerst ein Cut-Original aus einem anderen Deck, dann ein freies Original im Ordner (Sammlung − als Original verbaut − als Cut noch in Decks).
- Includes ohne freies Original (Kauf/Proxy) sind standardmäßig ausgeblendet (Schalter); abgehakt heißt „als Proxy eingesetzt“.
- Häkchen liegen in `meta/umbau` (`checked: { "<schritt-key>": iso }`). „In die Decks übernehmen“ wendet die abgehakten (sichtbaren) Schritte an: Includes ins Hauptdeck (Original bzw. Proxy), Cuts entfernen, ersetzte Karten werden Original; je Deck ein Eintrag im Verlauf.
- Im Deckkopf: Hinweis auf offene Handgriffe mit Link auf die gefilterte Umbauliste.

**Konflikte** (Regal → Listen): Karten, die in Hauptlisten und Includes (inkl. Cube, ohne Cuts) öfter als Original stehen, als die Sammlung hat. Je Verwendung „hier Proxy“ (eine Kopie). Zweite, eingeklappte Gruppe: als Original eingetragen, aber gar nicht in der Sammlung (meist Builds) – „als fehlend“ / „als Proxy“. Der Deckkopf warnt bei echten Konflikten.

## Täglicher Abgleich (seit 27.11.2026)

Geplante Aufgabe täglich 5:43 Uhr. `sync.py check` prüft ohne Downloads, ob Karten (Decks, Sammlung, `ai`, `imports`) noch keine Kartendaten haben; nur dann voller Abgleich, am 1. und 15. immer (Preise). Karten, die Scryfall nicht kennt, stehen im Bilddokument unter `unknown` und lösen keinen vollen Abgleich aus.

## Eigene Kartenidee (Version 36)

KI-Werkstatt, Abschnitt „Eigene Kartenidee einschätzen lassen“: Kartenname (Vorschlagsliste aus den Kartendaten, deutscher Name geht auch – die KI ermittelt den englischen), optional „statt …“ (Karte aus dem Deck) und Begründung. Die KI (`sample`, mit den Werkzeugen `karteninfo`/`freie_karten`, falls verfügbar) liefert Urteil, Note 1–10, Einschätzung, Stärken, Schwächen, was dafür raus könnte und Alternativen.

Gespeichert in `ai/<deck-id>.own` (neueste zuerst, höchstens 30): `{ name, typ, mana, text, urteil, note, einschaetzung, staerken[], schwaechen[], ersetzt, alternativen[{name, grund}], frage: {statt, why}, at }`. Übernehmen markiert `handled["own:inc:<Name>"]`; „Diskutieren“ nutzt dieselben Gespräche wie die KI-Vorschläge; „Entfernen“ löscht die Idee aus der Liste. Bild und Preis neuer Karten kommen mit dem nächsten Abgleich (der `ai` mit einliest).

## Kartenblatt und KI-Werkstatt (Version 35)

- Kartenblatt (Deck und Sammlung): oben links auf dem Bild `+` / `−` für die Anzahl (`−` endet bei 1; ganz entfernen weiter über „Entfernen“).
- KI-Vorschlag für eine Karte, die schon im Deck ist: Knopf „+1 Kopie“ bzw. „Weitere Kopie als Include“.
- Übernommene Vorschläge stehen in `ai/<deck-id>.handled` (`"<quick|deep>:<inc|cut>:<Name>": {at}`) und verschwinden aus der Liste; abgelehnte (Zeilen „Nicht vorschlagen/cutten“ in den Deck-Regeln) ebenfalls. Beide stehen unten in aufklappbaren Listen „Abgelehnte Vorschläge“ („Wieder anzeigen“ entfernt die Regelzeile) und „Übernommene Vorschläge“ („Wieder in die Liste“).

## KI-Vorschläge mit Kartenbild (seit 26.11.2026)

Vorschläge in der KI-Werkstatt (`ai/<deck-id>`, Felder `quick` und `deep`) zeigen immer ein Kartenbild:
1. Sprite aus dem Abgleich, wenn die Karte schon in den Kartendaten ist;
2. sonst das Feld `bild` des Vorschlags (Scryfall-Bild-URL, `https://cards.scryfall.io/…`);
3. sonst die Scryfall-Namenssuche als Bild (`api.scryfall.com/cards/named?format=image&exact=…`).

Bei Vorschlägen von Claude wird `bild` deshalb immer mitgeliefert (siehe CLAUDE.md).

**Wichtig:** Externe Bilder (Scryfall) werden in der App nicht angezeigt. Verlässlich sind nur die Bildbögen aus dem Abgleich. `sync.py prepare` nimmt deshalb auch alle Karten aus `ai` (Vorschläge) und `imports` (Import-Stapel) auf, wenn diese im Dump liegen. Die Import-Ansicht nutzt ebenfalls zuerst den Bildbogen.

## Import prüfen (seit 26.11.2026)

Ansicht im Regal: „Import prüfen“ (Zähler = noch offene Karten). Neue Karten werden dort vor dem Übernehmen in die Sammlung geprüft.

**Datenformat** – Collection `imports`, ein Dokument = ein Import-Stapel, Dokument-ID `imp-<Zeitstempel>`:

```
{ name, at, note, binder,
  rows: [{ n, q, lang, dn, src, s, c, f, t, mc, cands, ok, skip, done }] }
```

| Feld | Bedeutung |
|---|---|
| `name`, `at`, `note` | Anzeigename, Zeitpunkt (ISO), Notiz |
| `binder` | zuletzt gewählter Zielordner (wird beim Übernehmen gesetzt) |
| `n` | englischer Kartenname |
| `q` | Anzahl |
| `lang` | immer `en` – alle Karten werden auf Englisch geführt, auch deutsche Originale |
| `dn` | (nicht mehr verwendet) |
| `src` | Herkunft, z. B. „Foto 2“ oder „eingefügt“ |
| `s`, `c` | gewählte Edition: Set-Code, Sammlernummer (leer = noch nicht gewählt) |
| `f` | Foil |
| `t`, `mc` | Typzeile, Manakosten |
| `cands` | Editionen zur Auswahl: `[set, nummer, jahr, setname, preis_eur, bild_url, gibt_es_auf_deutsch]` |
| `ok` | geprüft (Edition wählen setzt es automatisch) |
| `skip` | nicht importieren |
| `done` | übernommen (Zeitpunkt) |

**Bilder** – jede Import-Karte zeigt sofort ein Bild: gewählte Edition (`cands`-Bild-URL), ohne gewählte Edition die neueste Edition mit Bild als Vorschau, sonst direkt von Scryfall (`/cards/<set>/<nr>?format=image` bzw. Namenssuche). Claude legt Stapel immer mit vollständigen `cands` inkl. Bild-URL an.

**Ablauf**
1. Stapel anlegen: entweder per Texteinfügen in der App (eine Karte pro Zeile, englische Namen, Set/Nummer optional) – `cands` bleibt dann leer und die Editionen kommen aus `prints` – oder Claude legt einen Stapel mit vollständigen `cands` an (z. B. aus Fotos).
2. Pro Karte Edition, Anzahl, Foil wählen; „geprüft“ oder „nicht importieren“ setzen. Eine Sprachauswahl gibt es nicht: alles ist Englisch.
3. Unten den Ordner wählen (oder neuen anlegen) → alle geprüften Karten gehen über `addToCollection` in die Sammlung; sie werden im Stapel als `done` markiert. Offene Karten bleiben im Stapel.

`addToCollection` speichert keine Sprache: alle Karten in der Sammlung gelten als englisch (Simons Regel seit 26.11.2026).

Gesicherte Stapel: `sammlung/importe/` (Kartenliste als Markdown + Rohdaten als JSON).

## Import-Stapel über Scryfall ergänzen (`sync.py enrich`)

Für Stapel, die in der App per Texteinfügen entstanden sind (`cands` leer):

1. Dokument lesen: `ArtifactData` `get`, `collection: "imports"`, `doc_id: "<id>"`, `out_dir: "$W/dump"`.
2. `python3 app/tools/sync.py enrich --doc $W/dump/imports/<id>.json --out $W/<id>.json --id <id>`
   - Englischer Name über `/cards/named`. Schlägt das fehl, wird der Name als gedruckter Name gesucht (`lang:<Sprache>` bzw. `lang:de`, `include_multilingual=true`). Die Karte wird mit dem englischen Namen und `lang: en` eingetragen.
   - `cands` = alle Papier-Editionen (neueste zuerst) mit Scryfall-EUR-Preis, Bild-URL; das letzte Feld (gab es auf Deutsch) wird nicht mehr ausgewertet; dazu `t` und `mc`.
   - Gibt es nur eine Edition, wird sie vorausgewählt (nicht als geprüft markiert).
   - Zeilen mit vorhandenen `cands` oder `done` bleiben unverändert (`--all` lädt die `cands` neu).
3. Zurückschreiben **nur nach Simons Freigabe**: `ArtifactData` `set`, `collection: "imports"`, `doc_id: "<id>"`, `file_path` = Ausgabedatei, `if_version` = gelesene Version (das Skript gibt den Aufruf aus).
