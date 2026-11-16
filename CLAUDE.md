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
- Begriffe: **Includes** und **Cuts**. In den Dateien heißen die Abschnitte technisch weiterhin `SIDEBOARD` (= Includes) und `MAYBEBOARD` (= Cuts), damit der ManaBox-Import funktioniert. Im Gespräch und in Notizen nur „Includes“ und „Cuts“ verwenden.
- Includes gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr verfügbar.
- Cuts gelten im Ziel-Build bereits als entfernt – auch wenn sie physisch noch im Deck stecken.
- Binder = alle Karten im Bestand (Sammlungsexport + Zugänge seit Export), die in keinem Deck und nicht im Cube stehen. Belegt sind: Hauptliste und Includes jeder Liste in `commander/decks/`, `commander/builds/`, `andere-formate/` sowie alle Karten in `cube/Cube.txt`. Cuts sind nicht belegt und zählen zum Binder. Abgleich nach Anzahl, nicht nur nach Name. Der Binder-Name im ManaBox-Export („Simson“) ist dafür nicht maßgeblich.

## Deckstatus
Jedes Deck (und jeder Build) bekommt einen Statuspunkt:
- 🔴 Rot: Die aktuelle Liste oder der Ziel-Build (Hauptliste − Cuts + Includes) hat nicht die zugelassene Kartenzahl.
- 🟡 Gelb: Kartenzahl stimmt, das Deck ist spielbar und es fehlt nichts, aber es sind Proxies enthalten oder Cuts sind noch nicht gegen die Includes getauscht.
- 🟢 Grün: Kartenzahl stimmt, keine Proxies, keine offenen Cuts/Includes.

## Proxies
- Karten in Decklisten, die nicht im Sammlungsexport vorkommen, sind Proxies bzw. noch nicht vorhanden.
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.

## Änderungen
- Beschlossene Deckänderungen aktualisiert Claude direkt in der jeweiligen Textdatei hier im Repo (ManaBox-Importformat beibehalten) und committet sie mit einer kurzen Beschreibung der Änderung. Simon übernimmt sie in ManaBox.
- Änderungen direkt in ManaBox exportiert Simon neu ins Repo; die neueste Datei gilt.

## Deckbau
- Cuts anderer Decks gelten bei der Deckplanung als frei verfügbar, auch wenn sie physisch noch nicht entnommen wurden, und sollen bevorzugt für Includes genutzt werden.
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
