# Markdown & Diagrams

## General

- Write file content in German (exception: `instructions/`, `AGENTS.md` and `CLAUDE.md` are in English). Reply in chat in German if the user writes in German.
- In prose and tables write "zum Beispiel"; "z. B." is only for diagrams.
- Save files as UTF-8 without BOM, with LF line endings (`.gitattributes` enforces LF for `*.md`).
- Make key terms bold. Put English additions in parentheses, italic: `**Begriff** _(term)_`.
- Put comparisons and pros/cons in tables.
- Notes: `> **Merke:** …` (key fact), `> **Faustregel:** …` (rule of thumb), `> **Achtung:** …` (typical mistake or trap).
- In `Prüfungsvorbereitung/Abschlussprüfung Teil 1/`, put a GitHub alert line directly above the note: `> [!IMPORTANT]` for Merke, `> [!CAUTION]` for Achtung, `> [!TIP]` for Faustregel and Tipp, `> [!NOTE]` for Zusammenhang and Hinweis. Nothing else on that line.
  - The signal word stands alone, then one sentence per line, each line except the last ending in `<br>`: `> **Merke:**<br>`. Also inside `<details>` and for grey quotes with a signal word (`> **Fiktives Beispiel:**<br>`, `Praxis`, `Aufgabe`).
  - Chains with 3+ steps that don't fit on one short line: one step per line, starting with `→`. Break long enumerations (`**Zutritt** = …, **Zugang** = …`) the same way.
  - No alert inside `<details>` (GitHub shows `[!TIP]` as text there) and none for the grey quotes.
- Statistics: use real data with source, period and retrieval date, or label them as fictional.
- Never invent sources or results. If fetching or validation isn't possible, tell the user.

## Formulas and Calculations

Applies to every formula and calculation: in prose, tables, lists, exercises and summaries. Anki cards use `[[f:…]]` instead of the HTML, see `anki-karten.md`.

- No `$` or `$$` (the GitHub app doesn't render them) and no code blocks or inline code. Wrap each formula in `<span class="formel">…</span>`; the font comes from `assets/markdown-menu.css`, GitHub shows its normal font.
- Example: `<span class="formel"><var>P</var><sub>zu</sub> =&nbsp;270&nbsp;W&nbsp;/&nbsp;0,90 =&nbsp;**300&nbsp;W**</span>`
- `<var>` only for symbols and abbreviations used as variables (`P`, `n`, `FEZ`). Words, numbers and units stay upright.
- Powers as `<sup>`, indices as `<sub>`; no `²`, `ⁿ`, `^` or `P(zu)`. Use `−` and `≈`; for multiplication and division keep the signs the entry already uses (`×` or `·`; `/`, `:` or `÷`).
- `&nbsp;` between number and unit and after `=` and operators. Keep a normal space before `=`, in long formulas and in tables with 3+ columns also before operators, so that lines break there on phones.
- One calculation: its own line or inside the sentence. Several steps: a list, one step per bullet. Three or more labeled steps: a table with two columns (`Schritt | Rechnung`, `Position | Rechnung`).
- Text stays outside the span: labels (`Höhe:`), conclusions (`→ reicht`) and notes in parentheses.
- Don't chain different values with `=`: write `340 / 1.020 = 0,333 h` and `0,333 h × 60 = 20 min` as two formulas.
- Not a formula: definitions (`Router = L3`), program code, pseudocode and its variables, addresses, hash values and aligned bit patterns. They stay as text or code.

## Diagrams

- Draw every diagram as SVG. Don't use Mermaid or downloaded raster images (PNG, JPEG, WebP).
- Embed images as `![Alt text](relative/path.svg)`. Don't use `<picture>` (the GitHub app shows no image then) and no PNG copies.
- In `Prüfungsvorbereitung/Abschlussprüfung Teil 1/`, link each diagram to its raw file in the public repo, so phones open it full size and zoomable (the GitHub app shows a linked SVG file as code): `[![Alt text](relative/path.svg)](https://raw.githubusercontent.com/mort709669/FIAE_IHK-Pruefungsthemen/main/<path from repo root, URL-encoded>)`. The link works once the diagram is published.
- Check that content and arrow directions match the text.
- Number the steps in a diagram like the list in the text.
- Keep a diagram at most about 900 px wide; wrap longer flows into several rows.

### SVG Rules

These rules don't apply to the user's own drawings (for example `*.drawio.svg`). Don't change or replace those without being asked.

- Save as `_X.Y-img/<name>.svg` in the subtopic folder (lowercase, underscores) and embed it on its own line, with blank lines around it, as described above. The alt text and one `<title>` element describe the content.
- Hand-written, static SVG: a fixed `width`, `height` and matching `viewBox`, no scripts, no external resources, no `<foreignObject>`. Write all text as `<text>`/`<tspan>`.
- Colors: fill `#ececff`, borders `#9370db`, lines `#9e9e9e`, plus the fills `#a5d6a7` (green), `#ffe082` (yellow), `#90caf9` (blue) to group or highlight. Use further pastel fills only if more than 4 groups are needed (for example the 7 OSI layers). Keep the background transparent. Text directly on the background is `#9370db`, text on fills is `#333333`.
- Don't rely on color alone: add a label or a legend, and use solid and dashed lines for different line types.
- Arrowheads: `<marker orient="auto">`. Don't use `auto-start-reverse` (some renderers draw it wrong); for two-way arrows, define a second, mirrored marker.
- Font: `font-family="Segoe UI, Helvetica, Arial, sans-serif"`, at least 12 px.
- Formulas and calculations: `font-family="Cambria, Cambria Math, STIX Two Text, Georgia, serif"` on the `<text>` or on a `<tspan>` around the formula part, 1 px larger than the surrounding text, variables in `<tspan font-style="italic">`. Labels, position names (`= Bezugspreis`) and code keep the normal font.
- Keep numbers and definitions in the Markdown as well (for example a table with the activity list). For pure flows, a descriptive alt text is enough.
- Validate: render the final SVG on a dark (`#0d1117`) and a light (`#ffffff`) background. All text must be readable and nothing may be clipped or overlap.
