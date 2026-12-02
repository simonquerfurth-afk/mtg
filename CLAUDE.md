# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Kartennamen und Regeltexte auf Englisch.

Alle Karten immer auf Englisch – auch wenn Simon eine deutsche Karte nennt oder fotografiert: englischen Namen ermitteln (Scryfall) und die Karte überall (Decks, Sammlung, Imports, Vorschläge) als englische Karte führen, ohne Sprache Deutsch und ohne deutschen Namen.

## Ordnerstruktur
- `sammlung/ManaBox_Collection.csv` – Sammlungsbestand (letzter Export vom 13.11.2026) = physischer Bestand (nur Originale)
- `sammlung/Zugänge seit Export.txt` – Karten, die seitdem dazugekommen sind (laufend fortgeführt)
- `commander/decks/` – fertige Commander-Decks
- `commander/builds/` – unfertige, noch nicht gespielte Commander-Builds
- `andere-formate/` – Nicht-Commander-Decks (Dandân, 60-Karten-Builds)
- `cube/Cube.txt` – Cube-Liste
- `notizen/projektnotizen.md` – bisherige Entscheidungen und Deck-Konzepte
- `app/` – Sicherung des Deckkastens (HTML, Abgleich-Skript, Anleitung; Doku in `app/README.md`)
- `sammlung/importe/` – Sicherungen der Import-Stapel aus der App (Markdown-Liste + JSON)

## Bestand & Listen
- Hauptquelle für Decks, Builds, Cube und Sammlung ist die App **Simons Deckkasten** (https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C, Datenbank über `ArtifactData`, Collections `decks`, `collection`, `imports` und `games` – Partien-Tagebuch je Deck). Simon arbeitet in der App; Claude liest vor jeder Arbeit den aktuellen Stand aus der App. Bei Deckvorschlägen das Partien-Tagebuch (`games/<deck-id>`) einbeziehen: oft tote Karten sind Cut-Kandidaten, oft glänzende Karten bleiben.
- Import-Stapel (Collection `imports`) legt Claude immer mit Bildern an: jede Zeile mit vollständigen `cands` inkl. Scryfall-Bild-URL (bei per Text angelegten Stapeln `app/tools/sync.py enrich`). Die App zeigt zusätzlich jede Import-Karte sofort mit Scryfall-Bild, auch ohne gewählte Edition.
- ManaBox wird nicht mehr verwendet. Die Dateien im Repo sind nur Sicherungen der App.
- Die jeweils neueste vollständig übermittelte Sammlungs-/Ordnerliste gilt als aktueller Bestand und ersetzt alle früheren Versionen.
- Der Sammlungsexport ist der physische Bestand (nur Originale). Decks, die nur als Listen existieren, sind Planungslisten.
- SIDEBOARD = fest geplante Includes; sie gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr frei verfügbar.
- MAYBEBOARD = geplante Cuts; sie gelten im Ziel-Build bereits als entfernt.

## Proxies
- Karten in Decklisten, die nicht im Sammlungsexport vorkommen, sind Proxies bzw. noch nicht vorhanden.
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.

## Änderungen
- Beschlossene Deckänderungen trägt Claude direkt in der App ein (Dokument vorher lesen, mit `if_version` schreiben). Danach die Sicherung im Repo aktualisieren und mit kurzer Beschreibung direkt auf `main` committen.

## KI-Vorschläge (gilt für alle Decks)
- Strategie und deckeigene Regeln stehen in der App je Deck (Felder „Strategie“ und „Regeln für KI-Vorschläge“, Sicherung in `notizen/deck-strategien.md`). Deckeigene Regeln haben Vorrang.
- Cut-Empfehlungen nur, wenn das Deck seine Sollzahl bereits erreicht oder überschreitet; sonst füllt ein Vorschlag einen freien Platz. Jeder Vorschlag mit Begründung.
- Zuerst freie Originale aus der Sammlung prüfen, danach Zukauf (mit groben Preisen).
- Power-Level-Ziel des Decks einhalten; keine Game Changer über das Ziel hinaus.
- Precons und Geschenke (Disa, Ms. Bumbleflower, Talrand) behalten ihren Sol Ring und ihre DNA.
- Kartenvorschläge legt Claude als Vorschläge in die KI-Werkstatt der App (Dokument `ai/<deck-id>`, Feld `deep` im Format der Tiefenrecherche, dazu `deepState` = fertig), statt sie nur im Chat zu nennen. Jeder Vorschlag (Include und Cut) bekommt das Feld `bild` mit der Scryfall-Bild-URL (`image_uris.normal`, bei doppelseitigen Karten `card_faces[0]`), damit die App das Kartenbild direkt zeigt. Externe Bilder lädt die App nicht zuverlässig: Nach dem Anlegen von Vorschlägen oder Import-Stapeln läuft deshalb immer der Abgleich (`app/tools/anleitung.md`, inkl. `ai` und `imports`), damit die Karten in den eigenen Bildbögen stehen. Simon übernimmt oder lehnt sie in der App ab. Der Chat dient vor allem den Strategien.

## Deckbau
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Ramp (gilt für alle Decks): Reiner Ramp muss in Runde 2 kommen können (2 Mana); Ausnahmen nur Ramp-Decks (z. B. Arixmethes) und 2-Mana-Commander. 3-Mana-Artefakte sind okay, wenn sie einen eigenen starken Effekt haben und nebenbei Mana machen (z. B. Cursed Mirror, Midnight Clock).
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
