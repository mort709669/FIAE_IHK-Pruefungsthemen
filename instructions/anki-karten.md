# Anki Flashcards (AP1)

The card set covers all 128 entries. `python build_apkg.py` in `Anki/Erstellung/` (needs `pip install genanki anki`) builds `cards_v2/AP1_X.Y_Thema.json` into `Anki/Import/FIAE-AP1_anki-cards_v<VERSION>.apkg`. Raise `VERSION` first, see `versioning.md`.

Learning happens on the phone: short, large, readable at 390 px.

Everything needed to create cards lives in `Anki/Erstellung/`: `build_apkg.py`, `cards_v2/`, `template/` (`front.html`, `back.html`, `style.css`, the single CSS source for all note types), `diagrams_v2.py` (inline SVG) and `abkuerzungen.json` (glossary). `Anki/Import/` contains only the generated `.apkg`; never edit it by hand.

## JSON

```json
{ "deck": "Fachinformatik Abschlussprüfung::AP1::1 Planung::1.1 Projekte ◆◆",
  "tags": ["AP1", "Relevanz::2", "Projektmanagement"],
  "cards": [{ "id": "v2-1-1-projekt-merkmale", "nr": 1, "type": "basic", "tags": ["Quelle::1.1.1"], "Question": "…", "Back": "…" }] }
```

- `deck`: copy the exact name from the card file of the subtopic; renaming it creates a new deck. Keep deck names short (phone), with the `◆` of the topic overview at the end.
- Deck tags: `AP1`, `Relevanz::N` (N = number of `◆` in the topic overview), topic. Card tags: `Quelle::X.Y.Z` plus `Rechnen`, `Prüfungsfalle`, `Zuordnung`, `MultipleChoice`, `RichtigFalsch`, `FehlerFinden`, `Lückenbild`. `Typ::…` is added automatically.
- `id`: unique, lowercase, hyphens, v2 with the prefix `v2-X-Y-`; it is the Anki GUID. **Never rename it** (creates duplicates).
- `nr`: unique card number, shown at the top right. New cards get the next free number (highest + 1), also in the middle of a file. Never renumber.
- Fields are one-line HTML: `<br>` for breaks, no tabs or newlines, `\"` for quotes, `&gt;` for `>`.

## Types

| `type` | Note type | Fields | Use |
| ------ | --------- | ------ | --- |
| `basic` | `**Simple Modern**` | `Question`, `Note`, `Front`, `Definition`, `Example`, `Warning`, `Back` | Questions, scenarios, tables, multiple choice, true/false, find the error |
| `cloze` | `**Simple Modern** (Gap)` | `Question`, `Front`, `Text`, `Warning`, `Back Extra` | Question with gaps `{{c1::…}}` |
| `typecloze` | `**Simple Modern** (Gap Typing)` | `Question`, `Text`, `Warning`, `Back Extra` | Short gaps the user types |
| `eingabe` | `**Simple Modern** (Input)` | `Question`, `Note`, `Front`, `Answer`, `Example`, `Warning`, `Back` | Typed number, digits or letters (matching, order, calculations) |
| `reverse` | `**Simple Modern** (Reverse)` | `Term`, `Meaning`, `Note` | Abbreviations, both directions |

Don't change note type names or IDs in `build_apkg.py` (Anki matches by ID).

Fields: `Question` blue, `Note` hint (for example how to type the answer), `Front` diagram or options A–D, `Definition` purple, `Example` grey (calculation steps), `Warning` orange (`<b>Achtung:</b> …`), `Back` answer.
Markup: keywords in `<b>`, lists instead of sentences, result as `<div class=\"result\">…</div>`, true/false as `<div class=\"richtig\">✔ RICHTIG</div>` or `<div class=\"falsch\">✘ FALSCH</div>` at the very start of `Back` (the build script moves it above the answer block) plus a one-line reason.

Formulas and calculations, in every field except `Answer`:

- Write them as `[[f:P = U × I = 18 W]]`. The build adds the font (`.formel` in `style.css`), italic variables and non-breaking spaces; don't write `<var>`, `<sup>` or `&nbsp;` yourself.
- Powers: `2ⁿ`, `1.024³` or `2^(32 − Präfix)`; index: `FAZ(D)`. New variables go into `VARIABLE` in `build_apkg.py`.
- `<b>` for the result goes inside: `[[f:12 + 6 = <b>18</b>]]`. If the whole formula is bold, put `<b>` around it.
- What counts as a formula, and what stays outside: see "Formulas and Calculations" in `markdown.md`. One step per line (`<br>`).

Line structure in `Back` (lines separated by `<br>`, the build turns them into paragraphs and lists):

- One thought per line. `<b>Begriff:</b> …` or `<b>Begriff</b> – …` at the start of a line or list item becomes an orange term (`--term`), and so does any `<b>` at the start of a list item. Other `<b>` becomes purple (`--strong`), except in colored boxes; blue is only for links.
- `+ …` and `− …` for pros and cons, `✔ …` and `✘ …` for yes and no: one point per line, shown in green and red.
- `1) …` or `A) …` for numbered solutions, one per line.
- Signal words with a colon: `Besser:`, `Lösung:` (green), `Nachteil:`, `Problem:` (red).
- A line that starts with one of these words becomes a box (`KASTEN` in `build_apkg.py`): `Merke:`, `Merksatz:`, `Eselsbrücke:`, `Faustregel:`, `Tipp:`, `Formel:` (teal), `Achtung:`, `Ausnahme:`, `Wichtig:`, `Falle:` (orange), `Beispiel:` (grey). At most one or two boxes per card.

Hints and gap diagrams:

- `Tipp` (only `basic` and `eingabe`): collapsed hint on the front. Every card with the tag `Rechnen` needs one: formula or approach, never the result.
- `[[svg:name?Feld;Feld]]` in `Front`: diagram with gaps (`?`); the back shows the solved diagram automatically, so `Back` needs only one explaining line. Each `Feld` must match exactly one cell of a diagram built with `neu("name", baustein, …)`. Tag: `Lückenbild`. Put these cards at the end of the file, so they come after the full diagram.

## Rules

- v2 stays below 1500 cards. Never ask the same question twice: search `cards_v2/` first. One card per note, so clozes use only `c1`; use `reverse` sparingly.
- Every v2 answer ends with `Mehr: …` and one or two links: `[[wiki:Artikeltitel|Text]]` (German Wikipedia) or `[[link:https://…|Text]]` (law, BSI). Check that the page exists and is no disambiguation page.
- The build adds the header (`FIAE – AP1` from the tag `AP1`, the version from `VERSION` via `%%VERSION%%` in `style.css`, topic, subtopic, `◆`, number), the list of abbreviations and the footer (`Mehr` links, `Heft X.Y.Z Titel`, linked to the entry on GitHub via `REPO` in `build_apkg.py`); don't write them yourself.
- The tags `Rechnen`, `FehlerFinden` and `Prüfungsfalle` appear as labels in the header (`.etikett` in `style.css`, via `{{Tags}}`). Set them only if they fit.
- The list of abbreviations is always collapsed.
- Abbreviations must be spelled out on the card. The build does this from `abkuerzungen.json` and stops if one is missing: add it there, or to `ohne` if it needs no explanation (`IT`, `GB`, SQL keywords). For another meaning on one card, use `"abk": {"IPS": "In-Plane Switching"}`; `""` hides an entry.
- Tables: at most 4 short columns, long words with `&shy;`.
- One fact per card; facts must match the source entry `X.Y.Z Titel.md`. Don't invent content; add it to the entry first.
- Vary forms per topic: definition, gaps, abbreviations, matching, order, calculation, multiple choice, true/false, find the error. Card count is not fixed; ◆◆◆ topics get more depth.
- Answers at most about 8 lines.
- `eingabe`: plain answer without spaces (`3681`, `BDFAEC`, capital letters); explain the input in `Note`; shuffle numbers and letters.
- Recompute every number; diagram values must match the cards.

## Diagrams

No Mermaid (needs JavaScript and internet). Use `[[svg:name]]` in any field. Register the diagram in `diagrams_v2.py` with `neu("name", baustein, …)`; use the building blocks there (`ablauf`, `kette`, `kreis`, `schichten`, `spalten`, `baum`, `matrix`, `pyramide`, `sequenz`, `balken`, `zeitstrahl`, `tabelle`) before drawing by hand. Put formulas and calculations in backticks (`` "Leistung|`P = U × I`" ``), not in `[[f:…]]`; they must fit on one line. `~` marks a hyphenation point, a step without subtitle is `"Titel||b"`. Use only `currentColor` and semi-transparent fills (dark and light mode); accents blue `#0a84ff`, red `#ff3b30`. Width 340 px, font at least 12.5, vertical layouts.

## CSS

Edit only `Anki/Erstellung/template/style.css`. The import updates an existing note type only if the set contains cards of that type and the package is newer (Update note types: If newer). If the note type was edited in Anki later, choose Always. Don't use blue for emphasis; reuse the color variables and their meaning (comment at the top of the file).

## Validate and Import

1. `python build_apkg.py` runs without errors.
2. Import the `.apkg` into an empty collection with the `anki` package and render all cards. Gap card backs must not show `[...]` (back template uses `{{cloze:Text}}`, not `{{FrontSide}}`).
3. Check one card per type at 390 px in dark mode (`python -m http.server` and the browser). Stop the server and delete temporary files and `__pycache__`.
4. In Anki: File → Import. Cards with the same `id` are updated. If fields of a note type changed, existing cards are only updated with Merge note types on and both update options set to Always (or after deleting the old deck). Tell the user.
