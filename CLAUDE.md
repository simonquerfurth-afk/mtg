# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Kartennamen und Regeltexte auf Englisch.

## Ordnerstruktur
- `sammlung/ManaBox_Collection.csv` – Sammlungsbestand (letzter Export vom 13.11.2026) = physischer Bestand (nur Originale)
- `sammlung/Zugänge seit Export.txt` – Karten, die seitdem dazugekommen sind (laufend fortgeführt)
- `commander/decks/` – fertige Commander-Decks
- `commander/builds/` – unfertige, noch nicht gespielte Commander-Builds
- `andere-formate/` – Nicht-Commander-Decks (Dandân, 60-Karten-Builds)
- `cube/Cube.txt` – Cube-Liste
- `notizen/projektnotizen.md` – bisherige Entscheidungen und Deck-Konzepte

## Bestand & Listen
- ManaBox wird nicht mehr verwendet. Einzige Quelle für Sammlung und Decks ist dieses Repo.
- Die jeweils neueste vollständig übermittelte Sammlungs-/Ordnerliste gilt als aktueller Bestand und ersetzt alle früheren Versionen.
- Der Sammlungsexport ist der physische Bestand (nur Originale). Decks, die nur als Listen existieren, sind Planungslisten.
- SIDEBOARD = fest geplante Includes; sie gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr frei verfügbar.
- MAYBEBOARD = geplante Cuts; sie gelten im Ziel-Build bereits als entfernt.

## Proxies
- Karten in Decklisten, die nicht im Sammlungsexport vorkommen, sind Proxies bzw. noch nicht vorhanden.
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.

## Änderungen
- Beschlossene Deckänderungen aktualisiert Claude direkt in der jeweiligen Textdatei hier im Repo (bisheriges Listenformat beibehalten: `Anzahl Name (SET) Nummer`) und committet sie mit einer kurzen Beschreibung der Änderung.
- Neue Karten trägt Claude in `sammlung/Zugänge seit Export.txt` ein.
- Änderungen gehen direkt auf `main` (keine Entwurfs-Branches, keine Pull Requests), damit Simon sie sofort sieht.
- Simon bearbeitet Dateien auch selbst. Vor jeder Arbeit holt Claude den neuesten Stand von `main`; Simons Änderungen haben Vorrang.

## Deckbau
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Ramp (gilt für alle Decks): Reiner Ramp muss in Runde 2 kommen können (2 Mana); Ausnahmen nur Ramp-Decks (z. B. Arixmethes) und 2-Mana-Commander. 3-Mana-Artefakte sind okay, wenn sie einen eigenen starken Effekt haben und nebenbei Mana machen (z. B. Cursed Mirror, Midnight Clock).
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
