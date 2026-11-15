# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Kartennamen und Regeltexte auf Englisch.

## Hauptquelle: Deckkasten
- **Der Deckkasten ist die Hauptquelle für alle Decks, Builds, den Cube und die Sammlung:** https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C
- ManaBox wird nicht mehr verwendet. Alte ManaBox-Exporte gelten nicht mehr.
- Lesen und Ändern über das Tool `ArtifactData` (URL oben). Collections:
  - `decks/<id>` – ein Dokument pro Deck: `name`, `category` (commander | build | andere | andere-build | cube), `target`, `notes`, `sections[]` mit `{name, cards[]}`; Karte = `{q, n, s, c, f, e, st}` (Anzahl, Name, Set, Nummer, Foil, Etched, Status).
  - `collection/<buchstabe>` – Sammlung, `rows[]` mit `{q, n, s, c, f, e, b (Ordner), lang, sid, add}`, aufgeteilt nach Anfangsbuchstabe (`0` für Ziffern/Sonstiges).
  - `history/<deck-id>` – Verlauf (schreibt die Seite selbst).
  - `cardinfo`, `oracle`, `prints`, `images` – generierte Daten (Preise, Kartentexte, Editionen, Bilder). Nur über den Abgleich schreiben, nie von Hand.
- Vor jeder Änderung das betroffene Dokument lesen und mit der gelesenen `version` als `if_version` schreiben.

## Sektionen und Status
- `COMMANDER`, optional `COMPANION`, frei benannte Sektionen (z. B. KREATUREN, RAMP), dann `SIDEBOARD` und `MAYBEBOARD`.
- `SIDEBOARD` heißt in der Oberfläche **Geplante Includes** = fest geplante Includes; sie gelten im Ziel-Build bereits als gesetzt und sind für andere Decks nicht mehr frei.
- `MAYBEBOARD` = geplante Cuts; sie gelten im Ziel-Build bereits als entfernt.
- Ziel-Build = alle Sektionen außer Maybeboard. Ein Companion (Sektion COMPANION oder Karte mit Companion-Fähigkeit in COMMANDER) zählt extra: 100 + Companion ist korrekt.
- Kartenstatus `st`: `o` Original, `p` Proxy, `m` fehlt. Ohne `st` gilt: in Geplante Includes = fehlt, sonst = Original.
  - Proxy = spielbar, bleibt auf der Wantliste. Fehlt = steht auf der Proxy-Druckliste und der Wantliste.
  - Ein Deck ist spielbereit, wenn im Ziel-Build nichts auf „fehlt“ steht.

## Sammlung & Proxies
- Die Sammlung im Deckkasten ist der physische Bestand (nur Originale), nach Ordnern (Binder „Simson“, Precon-Decks, Zugänge).
- Neue Käufe trägt Simon im Deckkasten ein (Sammlung → „Zur Sammlung“) oder Claude auf Zuruf.
- Proxies sind für unverhältnismäßig teure Einzelkarten okay.

## Bilder, Preise, Kartentexte
- Abgleich mit Scryfall und Cardmarket per Skill `deckkasten-sync` (Skript `tools/deckkasten/sync.py`). Läuft automatisch am 1. und 15. jedes Monats (5:43 Uhr) als geplante Aufgabe und sonst auf Zuruf („Abgleich machen“, „Bilder und Preise aktualisieren“).
- Netz dafür: Umgebung „mtg“ (api.scryfall.com, data.scryfall.io, cards.scryfall.io, downloads.s3.cardmarket.com).
- Die geplante Aufgabe hat keinen Repo-Zugriff: Sie liest Skript und Anleitung aus dem Artefakt selbst (`tools/sync.py.txt`, `tools/anleitung.md`). Nach jeder Änderung an `tools/deckkasten/sync.py` beide Dateien im Artefakt neu veröffentlichen.

## Repo
- Die Textdateien im Repo sind nur noch **Sicherungen** aus dem Deckkasten (`sync.py backup`), nicht die Arbeitsquelle:
  - `commander/decks/`, `commander/builds/`, `andere-formate/`, `cube/Cube.txt` – Decklisten im Textformat des Deckkastens
  - `sammlung/Sammlung.txt` – Sammlung
  - `notizen/projektnotizen.md` – bisherige Entscheidungen und Deck-Konzepte
- Beschlossene Deckänderungen macht Claude direkt im Deckkasten. Danach Sicherung ins Repo schreiben und mit kurzer Beschreibung committen.

## Deckbau
- Ungewöhnliche, interaktive Konzepte mit relevanten Entscheidungen bevorzugen, keine monotonen Strategien.
- Vorhandene Karten sinnvoll nutzen, aber kein Deck nur bauen, weil Karten da sind.
- Jedes Deck braucht eine eigenständige Identität; Strategien nicht unnötig doppelt aufbauen.
- Budget ist wichtig, darf aber zugunsten eines besseren Konzepts flexibel sein.
- Land Destruction nur gezielt und strategisch begründet.
- Kartentexte und Regelinteraktionen sorgfältig prüfen; bei Unsicherheit recherchieren statt annehmen.
