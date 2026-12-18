# AP1 Notebook Entries

## Naming

| Element | Pattern |
| ------- | ------- |
| Topic | `X. Titel/` + `X.0__Übersicht__.md` + `X.0__Zusammenfassung__.md` |
| Subtopic | `X.Y Titel/` + `X.Y.0__Übersicht__.md` + `X.Y.0__Zusammenfassung__.md` |
| Entry | `X.Y.Z Titel.md` |
| Nested entry | `X.Y.Z Titel/X.Y.Z.N Titel.md` |
| Complete overview | `__Komplettübersicht__.md` + `_0-img/` in the AP1 root folder |
| Keyword index | `__Stichwortverzeichnis__.md` in the AP1 root folder |
| Images | `_X.Y-img/` in the subtopic folder, also for nested entries (`../_X.Y-img/…`); `_X.0-img/` in the topic folder |

Never use `#` in folder or file names: the GitHub app shows no images in such folders.

Relevance marker `◆`–`◆◆◆`: only in `AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md`, in the overview files (after the title or link) and in the diagrams of the complete overview.

## Entry Template

Start new entries from this example. If the structure changes, update it here.

````markdown
> Prüfungsvorbereitung\Abschlussprüfung Teil 1\2. Kundenberatung\2.3 Kundenberatung\2.3.3 Nutzwertanalyse.md

> ⬆️ [Zurück zu 2.3 Kundenberatung](2.3.0__%C3%9Cbersicht__.md) | [Themenübersicht](../../AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md)

---
<br>

# Titel

- [Grundlagen](#grundlagen)
- [Prüfungswissen](#prüfungswissen)
- [Weitere Informationen](#weitere-informationen)

<br>

## Grundlagen

Inhalt.<sup>[1](#quellenverzeichnis)</sup>

<br>

## Prüfungswissen

- Kernaussagen, Querverweise

<br>

## Weitere Informationen

- [Wikipedia: Verwandter Begriff](https://de.wikipedia.org/wiki/Verwandter_Begriff) (Beschreibung)
- [X.Y.Z Verwandter Eintrag](X.Y.Z%20Verwandter%20Eintrag.md)

<br>

### Quellenverzeichnis

1. [Wikipedia: Begriff](https://de.wikipedia.org/wiki/Begriff), abgerufen am TT.MM.JJJJ

---
<br>
````

- The path line starts at the repo root and uses backslashes. For deeper nesting, add one `../` to each nav link.
- The table of contents links every `##`, but not `###` or `####`.
- Use `###` for parts of a longer section and `####` only for a series of similar items (for example one example per parameter). Don't skip levels, except for `### Quellenverzeichnis`.
- A series of similar `####` items may be separated with `---`.
- Optional exercises go in `## Übungen mit Lösung` directly before `Prüfungswissen`: one `### Übung N: …` each, with the solution in `<details>` and your own tasks labeled as such.
- The last two sections are `Prüfungswissen` and, if needed, `Weitere Informationen`. `### Quellenverzeichnis` comes after them.

## Overview Files (no path line)

Subtopic overview `X.Y.0__Übersicht__.md`:

```markdown
# 2.1 Märkte (Übersicht) ◆

> ⬆️ [Zurück zu 2. Kundenberatung](../2.0__%C3%9Cbersicht__.md) | [Themenübersicht](../../AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md)

<br>

> 📝 Kurzüberblick: [2.1.0 Zusammenfassung](2.1.0__Zusammenfassung__.md)

| Hefteinträge |
| ------------ |
| [2.1.1 Marktformen](2.1.1%20Marktformen.md) |

<br>
```

Topic overview `X.0__Übersicht__.md`: same layout, with the nav link `[Zurück zur Themenübersicht](../AP1-…md)` and `## Unterthemen` as a link list to the `X.Y.0__Übersicht__.md` files.

When you add a new entry, also add it to:
1. the table in `X.Y.0__Übersicht__.md`
2. `AP1-Themen-Fachinformatiker-Anwendungsentwicklung.md`, section "Themengebiete auf einen Blick", as a list item under its bold subtopic. Keep this section short: one collapsed `<details>` per topic, short names, links only on entries and summaries. Each topic row is an SVG card, `_0-img/menue_N.svg`, so the menu looks the same without CSS and on phones. Update the number of entries and the `wichtig:` label only in the `alt` text, then run `python _0-img/menue_erstellen.py`; it reads the `alt` texts and writes all cards (they switch between light and dark and adapt to the width themselves). Keep `<a name="menue-N">` around the image in `<summary>`: without it GitHub turns the image into a link and a click no longer opens the row. Keep the content as a `>` quote. `assets/markdown-menu.css`, loaded by the `<link>` line above the menu, only adds extras such as "Alles aufklappen"; nothing may depend on it. Don't use `<style>` blocks (GitHub shows their content as text).
3. both summaries, see below.
4. the complete overview `__Komplettübersicht__.md`: both diagrams in `_0-img/`, and the tables if a phase, subtopic or cross-chapter thread changes. Do the same when you rename or delete an entry.
5. the keyword index `__Stichwortverzeichnis__.md`: one line per keyword, alphabetical under its letter (ä = a, ignore hyphens), the keyword itself linked to the `##` or `###` section that explains it, then only the entry number (short lines for phones, no table): `- [**RAID**](…#raid) _(meaning)_ · 3.3.1 · auch [6.4.8](…)`. Link the most detailed entry on the keyword, the others after `auch`. Add synonyms as their own line (`Balkenplan`) and the meaning of abbreviations in italics. Also update it when you rename, move or delete a section.

## Summary Files

**Whenever you add, change, rename or delete an entry, update its summaries in the same task:** `X.Y.0__Zusammenfassung__.md` and `X.0__Zusammenfassung__.md`. Skip this only if the change doesn't affect the summarized content (for example typos or sources). Use an existing summary as the model.

- **Subtopic summary:** path line, nav links, table of contents, `## Auf einen Blick` (intro, diagram, a `Zusammenhang` note), then one `## X.Y.Z Titel` per entry: 1–3 sentences of definition, the most important table(s) under a bold heading, `**Das Wichtigste:**` with the points from `Prüfungswissen`, and `➡️ [Zum Hefteintrag](…)`.
- **Topic summary:** same head and `## Auf einen Blick`, then one `## X.Y Titel` per subtopic: one bullet per entry, a `Zusammenhang` note and a link to the subtopic summary.
- Only summarize what the entries say. No source markers; the last line is `_Die Quellen stehen in den verlinkten Hefteinträgen._`
- Diagram `zusammenhaenge.svg` in `_X.Y-img/` or `_X.0-img/`: always for topics, for subtopics only if there is a real flow or structure. Update it when entries or their relations change.

## Sources

- Cite only sources you fetched and checked against the text. Fix or remove claims you can't verify.
- Preferred sources: gesetze-im-internet.de, BSI/Bundeskartellamt/Destatis, standards (RFC, Scrum Guide), Gabler, Wikipedia.
- Put the marker `<sup>[n](#quellenverzeichnis)</sup>` at the end of a sentence, list item or table cell. For tables and diagrams, put it on the intro sentence; if there is none, add `_Quelle: <sup>[n](#quellenverzeichnis)</sup>_` below.
- No markers in headings, code or diagrams. Number from 1 in order of first use; numbers in the text and the list must match 1:1.
- List format: `1. [Herausgeber: Titel](URL), abgerufen am TT.MM.JJJJ`.
- No source needed for mnemonics, fictional people or your own calculations (recheck calculations).
- Label your own content below the table or diagram: `_Eigene Übersicht_`, `_Eigene Rechnung_`, `_Eigenes Beispiel_` or `_Eigene Darstellung_`. Mark invented values or outputs as invented.
- `Quellenverzeichnis`: everything used directly as a source, and nothing else.
- `Weitere Informationen`: links to further reading or closely related topics, also internal entries, that were **not** used as a source.
- Never list the same page in both sections. If nothing is left for `Weitere Informationen`, delete the section and its table-of-contents line.
- Don't use `[^1]` footnotes; the VS Code preview doesn't show them.

## Links

- Use relative paths (except the full-size link of a diagram, see `markdown.md`), URL-encoded: space `%20`, `Ü` `%C3%9C`, `ä` `%C3%A4`, `ö` `%C3%B6`, `ü` `%C3%BC`, `ß` `%C3%9F`, `,` `%2C`, `&` `%26`.
- Anchors: lowercase, spaces → `-`, no punctuation, umlauts stay. Example: `## Vor- und Nachteile` → `#vor--und-nachteile`.
- After changes, check that all links and anchors resolve.

## `<br>`

Goal: every new part of an entry is visibly separated from the one before, and what belongs together stays together. Put `<br>` on its own line with blank lines around it (except directly under `---`).

**Put `<br>` before:**

- every `##`, and every `###` or `####` that doesn't directly follow another heading.
- a bold label line that introduces a list, table, diagram or code block (`**Aufgaben des ISB:**`), unless it directly follows a heading.
- a table, diagram or code block that follows a list. If an intro line ending in `:` stands in between, put the `<br>` before that line.
- a table that follows running text longer than about 100 characters.
- a bold paragraph (`**Beispiele:** …`) that follows a list of 4+ items.

**Put `<br>` after** (if more content follows in the same section):

- a table, diagram or code block. A source or caption line directly below belongs to it; put the `<br>` after that line.
- a note (`> **Merke:** …`).

**Don't use it:**

- directly after a heading.
- between a label or short intro and its content, between a task (`> **Fiktives Beispiel:** …`) and its solution, or between a query and its result table.
- before a note or a `➡️` link that closes a list or paragraph.
- inside lists or paragraphs (exception: line breaks in notes, see `markdown.md`), or twice in a row.

Treat a series of similar sections the same way. The overview files and the topic menu keep their own layout.
