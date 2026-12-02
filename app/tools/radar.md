# Neuerscheinungs-Radar (geplante Aufgabe, 3. und 17. des Monats)

Deckkasten: https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C
Diese Anleitung und das Skript liegen als Dateien im Artefakt selbst (kein Repo nötig). Arbeitssprache Deutsch, Kartennamen Englisch.

Arbeitsordner anlegen: `W=$(mktemp -d)`.

0. **Skript holen** – `Artifact` `action: "read"`, `url` wie oben, `path: "tools/sync.py.txt"`, `out_dir: "$W"`; Datei nach `$W/sync.py` kopieren.
1. **Letzte Prüfung** – `ArtifactData` `get`, `collection: "meta"`, `doc_id: "radar"`. Feld `checked` (YYYY-MM-DD) = Datum der letzten Prüfung; `since` = dieser Tag. Gibt es das Dokument nicht: `since` = heute minus 30 Tage.
2. **Dump lesen** – je ein `ArtifactData` `action: "list"`, `query.limit: 1000`, `out_dir: "$W/dump"` für `decks` und `oracle`.
3. **Kandidaten** – `python3 $W/sync.py radar --dump $W/dump --since <since> --out $W/radar.json`.
   Die Ausgabe nennt neue Sets, Zahl neuer Karten und Kandidaten je Deck (passende Farbidentität, noch nicht im Deck, bei Commander legal).
   Keine neuen Karten → nur Schritt 6 (mit `decks: {}`), eine Zeile Bericht, fertig.
4. **Auswahl** – `$W/radar.json` lesen. Für jedes Deck streng auswählen: **höchstens 5 Karten**, nur echte Verbesserungen für die Strategie (`goal`), unter Beachtung der Deck-Regeln (`aiRules`; Zeilen „Nicht vorschlagen: …“ sind verbindlich) und Simons Regeln unten. Lieber keine als schwache Vorschläge. Kartentext genau lesen, Power-Level-Ziel (`plWant`) beachten.
   Universes-Beyond-Karten (`universes_beyond: true`) nur, wenn das Deck bereits Karten derselben Welt spielt und die Karte außergewöhnlich gut passt.
5. **Schreiben** – je Deck mit Treffern: `ArtifactData` `get`, `collection: "ai"`, `doc_id: "<deck-id>"`. Existiert es: `update` mit `if_version`, sonst `set`. Nur das Feld `radar` schreiben (deep, quick, chat, own, handled, talks nicht anfassen):
   `{"at": "ISO-Zeit", "sets": ["…"], "analyse": "1–2 Sätze, was neu ist und warum es passt", "includes": [{"name": "…", "typ": "…", "mana": "…", "text": "Oracle-Text, max. 220 Zeichen", "bild": "<bild aus radar.json>", "grund": "1–2 Sätze", "quelle": "Kauf", "preis": "<eur>"}], "cuts": []}`
   Ein altes `radar` wird ersetzt.
6. **Stand merken** – `ArtifactData` `get` `meta/radar`, dann `set` (mit `if_version`, wenn es existiert): `{"checked": "<heute YYYY-MM-DD>", "at": "ISO-Zeit", "sets": ["…"], "decks": {"<deck-id>": <Anzahl Vorschläge>, …}}`.
7. **Bericht** – kurz auf Deutsch: neue Sets, je Deck die vorgeschlagenen Karten (oder „nichts Passendes“).

Die Bilder kommen mit dem täglichen Abgleich am nächsten Morgen in die Bildbögen (er liest `ai.radar` mit).
Nur `ai/*` (Feld `radar`) und `meta/radar` schreiben. Decks, Sammlung, Imports nie verändern.
Bei Netzfehlern (403 vom Proxy) abbrechen und den Host nennen.

## Simons Regeln (Kurzfassung aus CLAUDE.md)
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien; jedes Deck hat seine eigene Identität.
- Power-Level-Ziel des Decks einhalten; keine Game Changer über das Ziel hinaus.
- Reiner Ramp muss mit 2 Mana in Runde 2 kommen können (Ausnahme: Ramp-Decks, 2-Mana-Commander); 3-Mana-Artefakte nur mit eigenem starkem Effekt.
- Land Destruction nur gezielt und strategisch begründet.
- Sol Ring nicht vorschlagen; nicht zu viel Bibliothek-Durchsuchen, keine Tutoren in Einsteigerdecks.
- Universes-Beyond-Karten eher nicht, verschiedene Fremdwelten nicht mischen.
- Budget ist wichtig; teure Einzelkarten können als Proxy laufen.
