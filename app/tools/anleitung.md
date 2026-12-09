# Deckkasten-Abgleich (geplante Aufgabe)

Deckkasten: https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C
Diese Anleitung und das Skript liegen als Dateien im Artefakt selbst (kein Repo nötig).

Arbeitsordner anlegen: `W=$(mktemp -d)`.

0. **Skript holen** – `Artifact` `action: "read"`, `url` wie oben, `path: "tools/sync.py.txt"`, `out_dir: "$W"`; Datei nach `$W/sync.py` kopieren.
   Pillow prüfen mit `python3 -c "from PIL import Image"`. Schlägt das fehl (vorinstalliertes Pillow ist teils defekt): `python3 -m venv $W/venv && $W/venv/bin/pip install -q pillow` und alle folgenden Befehle mit `$W/venv/bin/python` statt `python3` ausführen.
1. **Dump lesen** – je ein `ArtifactData` `action: "list"`, `query.limit: 1000`, `out_dir: "$W/dump"` für `decks`, `collection`, `ai`, `imports`, `cardinfo`, `images` (KI-Vorschläge und Import-Stapel bekommen so ebenfalls Bilder).
1a. **Vorprüfung** (täglicher Lauf) – `python3 $W/sync.py check --dump $W/dump`. Am 1. und 15. des Monats (Europe/Berlin) immer weiter mit Schritt 1b (Preise). An allen anderen Tagen nur weiter, wenn `voller_abgleich_noetig` true ist; sonst hier aufhören und nur eine Zeile berichten („Abgleich: keine neuen Karten“).
1b. **Rest des Dumps** – ebenso `oracle` und `prints` nach `$W/dump` lesen (werden für das Aufräumen gebraucht).
2. **Vorbereiten** – `python3 $W/sync.py prepare --dump $W/dump --out $W/out` (lädt Scryfall- und Cardmarket-Daten, dauert einige Minuten).
3. **Bilder hochladen** (nur wenn `upload_files` in der Ausgabe nicht leer ist) – `Artifact` mit `url`, `asset: true`, `file_paths` = Dateien aus `$W/out/upload/` (max. 25 pro Aufruf).
   Die Ergebniszeilen unverändert nach `$W/out/assets.txt` schreiben, dann `python3 $W/sync.py finalize --out $W/out`.
4. **Schreiben** – jede Datei `$W/out/batches/batch_NN.json` als `ArtifactData` `action: "batch"`, `writes` = Dateiinhalt.
5. **Aufräumen** – danach `$W/out/deletes.json` als `ArtifactData` `batch` (bei mehr als 50 Einträgen in Portionen). Fehler beim Löschen sind harmlos.
6. **Kartenindex** (nur am 1. und 15. des Monats) – kompletter Kartenbestand für die Kartensuche der App-KI (`kartensuche`, `karteninfo`). `ArtifactData` `list` für `cards` mit `query.limit: 1000`, `out_dir: "$W/dump"`, dann `python3 $W/sync.py kartenindex --out $W/kidx --dump $W/dump` (lädt die Scryfall-Bulk-Daten, dauert etwa 5 Minuten). Jede Datei `$W/kidx/batches/batch_NN.json` als `ArtifactData` `batch` schreiben, danach `$W/kidx/deletes.json` als `batch` (alte Generation; bei mehr als 50 Einträgen in Portionen).
7. **Bericht** – kurz auf Deutsch: neue Bilder, Preisstand, unbekannte Karten (`missing` aus der Ausgabe), ggf. Kartenindex (Zahl der Karten).

Nur `cardinfo`, `oracle`, `prints`, `images`, `cards` schreiben. Decks und Sammlung nie verändern.
Bei Netzfehlern (403 vom Proxy) abbrechen und den Host nennen.

## Import-Stapel ergänzen
`python3 $W/sync.py enrich --doc <imports-dokument.json> --out <neu.json> --id <id>` ergänzt Zeilen ohne `cands` über Scryfall (englischer Name, alle Editionen, Bild, DE-Verfügbarkeit). Zurückschreiben in `imports` nur nach Freigabe (Details: `app/README.md` im Repo mtg).
