# Magic: The Gathering – Arbeitsregeln

Sprache: Deutsch. Karten immer auf Englisch (Name, Regeltext, Sprache), auch wenn Simon eine deutsche Karte nennt oder fotografiert: englischen Namen über Scryfall ermitteln.

## Quelle: App „Simons Deckkasten“
- https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C, Datenbank über `ArtifactData` (Collections `decks`, `collection`, `imports`, `games`, `ai`). Simon arbeitet in der App; vor jeder Arbeit den aktuellen Stand dort lesen. Technik, Formate und Abgleich: `app/README.md`, `app/tools/anleitung.md`.
- Dateien im Repo (`sammlung/`, `commander/decks|builds/`, `andere-formate/`, `cube/`, `notizen/`) sind nur Sicherungen. ManaBox wird nicht mehr genutzt.
- Neueste vollständige Sammlungsliste = physischer Bestand (nur Originale) und ersetzt frühere. Karten in Decks ohne Eintrag in der Sammlung sind Proxies bzw. fehlen; Proxies sind für teure Einzelkarten okay.
- SIDEBOARD = fest geplante Includes (für andere Decks nicht mehr frei), MAYBEBOARD = geplante Cuts.

## Änderungen
- Beschlossene Deckänderungen direkt in der App eintragen (vorher lesen, mit `if_version` schreiben), dann Repo-Sicherung aktualisieren und direkt auf `main` committen.
- Kartenvorschläge kommen in die KI-Werkstatt (`ai/<deck-id>`, Feld `deep`, `deepState` = fertig), nicht nur in den Chat; jeder mit Feld `bild` (Scryfall `image_uris.normal`, doppelseitig `card_faces[0]`). Import-Stapel immer mit vollständigen `cands` inkl. Bild-URL (`sync.py enrich`). Danach immer den Abgleich laufen lassen (`app/tools/anleitung.md`), sonst fehlen die Bilder.

## Vorschläge
- Deckeigene Strategie und Regeln stehen in der App je Deck (Sicherung `notizen/deck-strategien.md`) und haben Vorrang.
- Partien-Tagebuch (`games/<deck-id>`) einbeziehen: oft tote Karten sind Cut-Kandidaten.
- Cuts nur, wenn das Deck seine Sollzahl erreicht hat; sonst freie Plätze füllen. Jeder Vorschlag mit Begründung.
- Erst freie Originale aus der Sammlung, dann Zukauf mit groben Preisen.
- Power-Level-Ziel einhalten, keine Game Changer darüber hinaus.
- Precons und Geschenke (Disa, Ms. Bumbleflower, Talrand) behalten Sol Ring und ihre DNA.

## Deckbau
- Ungewöhnliche, interaktive Konzepte mit echten Entscheidungen; keine monotonen Strategien, jedes Deck mit eigener Identität.
- Vorhandene Karten nutzen, aber kein Deck nur deshalb bauen. Budget zählt, ist aber für ein besseres Konzept flexibel.
- Land Destruction nur gezielt und begründet.
- Reiner Ramp muss in Runde 2 kommen (2 Mana); Ausnahmen: Ramp-Decks (z. B. Arixmethes), 2-Mana-Commander, 3-Mana-Artefakte mit eigenem starkem Effekt (Cursed Mirror, Midnight Clock).
- Kartentexte und Interaktionen prüfen; bei Unsicherheit recherchieren statt annehmen.
