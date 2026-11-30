# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Kartennamen und Regeltexte auf Englisch.

## Ordnerstruktur
- Hauptquelle ist die App **Simons Deckkasten** (claude.ai-Artifact https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C). ManaBox wird nicht mehr genutzt. Die Dateien im Repo sind Backups im Importformat der App.
- `sammlung/Sammlung.txt` – physischer Bestand (nur Originale), nach Ordnern
- `sammlung/Binder.txt` – frei verfügbare Karten (siehe „Binder“), wird beim Backup neu erzeugt
- `commander/decks/` – fertige Commander-Decks
- `commander/builds/` – unfertige, noch nicht gespielte Commander-Builds
- `andere-formate/` – Nicht-Commander-Decks (Dandân, 60-Karten-Builds mit Präfix „[Build]“)
- `kuechentischdecks/` – Küchentischdecks (60 Karten)
- `cube/Cube.txt` – Cube-Liste
- `notizen/projektnotizen.md` – bisherige Entscheidungen und Deck-Konzepte
- `tools/backup.py` – schreibt einen Datenbank-Dump der App als Importdateien ins Repo

## Listenformat
- Jede Liste, die Claude erstellt (Decks, Binder, Wantlisten, Vorschläge zum Übernehmen), steht in genau diesem Importformat – immer mit Edition und Sammlernummer:
  `1 Kartenname (SET) Nummer` – optional `*F*` (Foil) bzw. `*E*` (Etched), am Zeilenende optional `#proxy`, `#fehlt` oder `#original`.
- Abschnitte in eckigen Klammern: `[COMMANDER]`, `[COMPANION]`, `[DECK]` oder eigene Gruppen wie `[KREATUREN]`, dann `[INCLUDES]` und `[CUTS]`. Notizen als `// …` am Anfang.
- Ist die Edition unklar, die Edition aus der Sammlung nehmen; sonst eine reguläre, günstige Edition – nie Zeilen ohne Edition.

## Backup
- Mindestens einmal pro Woche werden alle Decks, Listen und die Sammlung aus der App gelesen (ArtifactData, Collections `decks` und `collection`), mit `tools/backup.py` als Importdateien ins Repo geschrieben und committet. Das erledigt eine wöchentliche geplante Aufgabe.
- Strategie, KI-Regeln und Power-Level eines Decks stehen im Backup als Kommentarzeilen oben in der Datei (`// Strategie: …`, `// KI-Regeln:`, `// Power-Level: …`), danach die Notizen.

## Bestand & Listen
- Die App ist der aktuelle Stand; die neueste Fassung gilt und ersetzt frühere Versionen.
- Die Sammlung ist der physische Bestand (nur Originale). Decks sind Planungslisten.
- Begriffe: **Includes** und **Cuts** – im Gespräch, in Notizen und in den Dateien (`[INCLUDES]`, `[CUTS]`).
- Includes gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr verfügbar.
- Cuts gelten im Ziel-Build bereits als entfernt – auch wenn sie physisch noch im Deck stecken.
- Kartenstatus: Hauptliste ohne Markierung = Original. Includes ohne Markierung = fehlt: Sie sind nicht im Deck und nicht zwingend in der Sammlung. `#proxy` = als Proxy im Deck, `#original` = Original im Deck.
- Binder = alle Karten der Sammlung, die in keinem Deck, Build und nicht im Cube belegt sind. Belegt sind Hauptliste und Includes jeder Liste (inkl. Cube); Proxies belegen keine Sammlungskarte. Cuts sind nicht belegt und zählen zum Binder. Abgleich nach Anzahl, nicht nur nach Name. Ordnernamen in der Sammlung (z. B. „Simson“) sind dafür nicht maßgeblich.

## Deckstatus
Ziel-Build = Hauptliste ohne Cuts plus Includes. Zugelassene Kartenzahl je Format: Commander immer 100, mit Companion 101 (Companion zählt extra); andere Formate laut Zielgröße der Liste in der App.
In der Deckliste der App steht vor jedem Namen ein Statuspunkt:
- 🔴 Rot: Der Ziel-Build oder das aktuelle Deck hat nicht die zugelassene Kartenzahl (Commander mit weniger oder mehr als 100 Karten ist nicht legal spielbar) – oder in der Hauptliste fehlen Karten. Aktuelles Deck = Hauptliste + noch nicht entnommene Cuts + Includes, die als `#proxy`/`#original` schon im Deck sind.
- 🟡 Gelb: Kartenzahl stimmt, nichts fehlt, das Deck ist spielbar – aber es sind Proxies drin oder Cuts sind noch nicht gegen Includes getauscht.
- 🟢 Grün: Kartenzahl stimmt, keine Proxies, keine offenen Cuts oder Includes.

## Proxies
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.
- Proxy-Druckliste = fehlende Karten (nicht `#proxy`), abzüglich freier Originale in der Sammlung. Frei ist ein Original, wenn es in keiner Liste als Original verbaut ist (Cuts zählen als frei). Solche Karten werden aus dem Binder eingesetzt statt gedruckt.

## Änderungen
- Beschlossene Deckänderungen trägt Claude direkt in der App ein und aktualisiert danach die Backup-Dateien im Repo (Commit mit kurzer Beschreibung der Änderung).

## Deckbau
- Cuts anderer Decks gelten bei der Deckplanung als frei verfügbar, auch wenn sie physisch noch nicht entnommen wurden, und sollen bevorzugt für Includes genutzt werden.
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
