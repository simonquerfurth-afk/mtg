# Simons Deckkasten – Sicherung

App: https://claude.ai/artifact/MrbWgis5GfkcJ3NL5xM86C (Hauptquelle; diese Dateien sind nur Sicherungen).

- `deckkasten.html` – vollständiges HTML der veröffentlichten Seite (Stand 26.11.2026, Version 26 „Import prüfen“, Artifact-Version 1795718513-8c50).
- `tools/anleitung.md` – Anleitung für den Abgleich (liegt auch im Artifact unter `tools/anleitung.md`).
- `tools/sync.py` – Abgleich-Skript (im Artifact als `tools/sync.py.txt`): Bilder, Cardmarket-Preise, Editionen (`prints`), Kartentexte (`oracle`), Funktions-Tags; außerdem `backup` für die Repo-Sicherung.

Die Datenbank (Collections `decks`, `collection`, `cardinfo`, `oracle`, `prints`, `images`, `imports`, `ai`) liegt nicht hier, sondern im Artifact (`ArtifactData`).

## Import prüfen (seit 26.11.2026)

Ansicht im Regal: „Import prüfen“ (Zähler = noch offene Karten). Neue Karten werden dort vor dem Übernehmen in die Sammlung geprüft.

**Datenformat** – Collection `imports`, ein Dokument = ein Import-Stapel, Dokument-ID `imp-<Zeitstempel>`:

```
{ name, at, note, binder,
  rows: [{ n, q, lang, dn, src, s, c, f, t, mc, cands, ok, skip, done }] }
```

| Feld | Bedeutung |
|---|---|
| `name`, `at`, `note` | Anzeigename, Zeitpunkt (ISO), Notiz |
| `binder` | zuletzt gewählter Zielordner (wird beim Übernehmen gesetzt) |
| `n` | englischer Kartenname |
| `q` | Anzahl |
| `lang` | Sprache (`en`, `de`, `fr`, `it`, `es`, `pt`, `ja`, `ru`, `zhs`, `ko`) |
| `dn` | gedruckter (z. B. deutscher) Name |
| `src` | Herkunft, z. B. „Foto 2“ oder „eingefügt“ |
| `s`, `c` | gewählte Edition: Set-Code, Sammlernummer (leer = noch nicht gewählt) |
| `f` | Foil |
| `t`, `mc` | Typzeile, Manakosten |
| `cands` | Editionen zur Auswahl: `[set, nummer, jahr, setname, preis_eur, bild_url, gibt_es_auf_deutsch]` |
| `ok` | geprüft (Edition wählen setzt es automatisch) |
| `skip` | nicht importieren |
| `done` | übernommen (Zeitpunkt) |

**Ablauf**
1. Stapel anlegen: entweder per Texteinfügen in der App (eine Karte pro Zeile, englische Namen, Set/Nummer optional, eine Sprache für alle) – `cands` bleibt dann leer und die Editionen kommen aus `prints` – oder Claude legt einen Stapel mit vollständigen `cands` an (z. B. aus Fotos).
2. Pro Karte Edition, Sprache, Anzahl, Foil wählen; „geprüft“ oder „nicht importieren“ setzen. Bei deutschen Karten zeigt die Auswahl „DE ✓“ für Editionen, die es auf Deutsch gab, und warnt sonst.
3. Unten den Ordner wählen (oder neuen anlegen) → alle geprüften Karten gehen über `addToCollection` in die Sammlung; sie werden im Stapel als `done` markiert. Offene Karten bleiben im Stapel.

`addToCollection` speichert die Sprache (`lang`, nur wenn nicht Englisch) mit und fasst Zeilen verschiedener Sprachen nicht mehr zusammen.

Gesicherte Stapel: `sammlung/importe/` (Kartenliste als Markdown + Rohdaten als JSON).
