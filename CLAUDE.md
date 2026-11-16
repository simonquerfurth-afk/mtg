# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Kartennamen und Regeltexte auf Englisch.

## Ordnerstruktur
- `sammlung/ManaBox_Collection.csv` – Sammlungsexport aus ManaBox = physischer Bestand (nur Originale)
- `sammlung/Zugänge seit Export.txt` – Karten, die seit dem letzten Export dazugekommen sind
- `commander/decks/` – fertige Commander-Decks (ManaBox-Exporte)
- `commander/builds/` – unfertige, noch nicht gespielte Commander-Builds
- `andere-formate/` – Nicht-Commander-Decks (Dandân, 60-Karten-Builds)
- `cube/Cube.txt` – Cube-Liste
- `notizen/projektnotizen.md` – bisherige Entscheidungen und Deck-Konzepte

## Bestand & Listen
- Hauptquelle für Sammlung und Decks ist ManaBox. Arbeitsstand sind die ManaBox-Exporte in diesem Repo.
- Die jeweils neueste vollständig übermittelte Sammlungs-/Ordnerliste gilt als aktueller Bestand und ersetzt alle früheren Versionen.
- Der Sammlungsexport ist der physische Bestand (nur Originale). Decks, die nur als Listen existieren, sind Planungslisten.
- SIDEBOARD = fest geplante Includes; sie gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr frei verfügbar.
- MAYBEBOARD = geplante Cuts; sie gelten im Ziel-Build bereits als entfernt.
- Binder = alle Karten im Bestand (Sammlungsexport + Zugänge seit Export), die in keinem Deck geplant sind. Geplant heißt: Hauptliste oder SIDEBOARD einer Liste in `commander/decks/`, `commander/builds/` oder `andere-formate/` (MAYBEBOARD zählt nicht). Abgleich nach Anzahl, nicht nur nach Name. Der Binder-Name im ManaBox-Export („Simson“) ist dafür nicht maßgeblich.

## Proxies
- Karten in Decklisten, die nicht im Sammlungsexport vorkommen, sind Proxies bzw. noch nicht vorhanden.
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.

## Änderungen
- Beschlossene Deckänderungen aktualisiert Claude direkt in der jeweiligen Textdatei hier im Repo (ManaBox-Importformat beibehalten) und committet sie mit einer kurzen Beschreibung der Änderung. Simon übernimmt sie in ManaBox.
- Änderungen direkt in ManaBox exportiert Simon neu ins Repo; die neueste Datei gilt.

## Deckbau
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
