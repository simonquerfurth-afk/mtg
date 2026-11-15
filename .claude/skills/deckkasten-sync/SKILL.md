---
name: deckkasten-sync
description: Gleicht den Deckkasten (Artefakt mit Decks und Sammlung) mit Scryfall und Cardmarket ab – Kartenbilder für neue Karten, tagesaktuelle Preise, Editionen, Kartentexte und Funktions-Tags – und sichert Decks und Sammlung als Textdateien im Repo. Nutzen bei „Bilder und Preise aktualisieren“, „Deckkasten abgleichen“ oder wenn die geplante tägliche Aufgabe startet.
---

# Deckkasten-Abgleich

Deckkasten: https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C
Skript: `tools/deckkasten/sync.py` (braucht Netz zu api.scryfall.com, data.scryfall.io, cards.scryfall.io, downloads.s3.cardmarket.com – Umgebung „mtg“).

Arbeitsordner: `W=$(mktemp -d)`; Pfade unten relativ dazu.

1. **Dump lesen** – je ein `ArtifactData`-Aufruf `action: "list"`, `query.limit: 1000`, `out_dir: "$W/dump"` für die Collections
   `decks`, `collection`, `images`, `cardinfo`, `oracle`, `prints`.
   Die Ausgabe nennt pro Dokument die Version; für das Löschen alter Generationen wird nur Version 1 gebraucht (generierte Dokumente werden nie überschrieben).
2. **Vorbereiten** – `python3 tools/deckkasten/sync.py prepare --dump $W/dump --out $W/out`
   Zeigt `plan.json`: Anzahl Karten, fehlende Karten, neue Bilder, `upload_files`.
3. **Bilder hochladen** (nur wenn `upload_files` nicht leer) – `Artifact` mit `url` des Deckkastens, `asset: true`,
   `file_paths` = die Dateien aus `$W/out/upload/` (max. 25 pro Aufruf). Die Ergebniszeilen
   (`"…/datei.jpg" … (id <32 hex>)`) unverändert in `$W/out/assets.txt` schreiben, dann
   `python3 tools/deckkasten/sync.py finalize --out $W/out`.
   (Ohne neue Bilder hat `prepare` `finalize` schon selbst ausgeführt.)
4. **Schreiben** – jede Datei `$W/out/batches/batch_NN.json` als `ArtifactData` `action: "batch"` mit `writes` = Dateiinhalt (alles Neuanlagen, kein `if_version`).
5. **Aufräumen** – erst wenn alle Batches geschrieben sind: `$W/out/deletes.json` als `ArtifactData` `batch` (alte Generationen, `if_version: 1`). Mehr als 50 Einträge → in Portionen.
   Schlägt ein Löschen fehl, ist das harmlos (die Seite nutzt immer die neueste vollständige Generation); im Bericht erwähnen.
6. **Sicherung ins Repo** – `python3 tools/deckkasten/sync.py backup --dump $W/dump` schreibt alle Decks und `sammlung/Sammlung.txt`.
   Bei Änderungen committen („Sicherung Deckkasten JJJJ-MM-TT“) und auf den Arbeitsbranch pushen.
7. **Bericht** – kurz auf Deutsch: neue Bilder, Preisstand, fehlende/unbekannte Karten (aus `plan.json` `missing`), gesicherte Dateien.

Regeln
- Nichts an Decks oder Sammlung in der Datenbank ändern – der Abgleich schreibt nur `cardinfo`, `oracle`, `prints`, `images`.
- Unbekannte Karten (`missing`) nicht raten, sondern im Bericht nennen.
- Bei Netzfehlern (403 vom Proxy) abbrechen und melden, welcher Host fehlt.
