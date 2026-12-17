# Markdown & Diagrams

## General

- Write file content in German (exception: `instructions/`, `AGENTS.md` and `CLAUDE.md` are in English). Reply in chat in German if the user writes in German.
- In prose and tables write "zum Beispiel"; "z. B." is only for diagrams.
- Save files as UTF-8 without BOM, with LF line endings (`.gitattributes` enforces LF for `*.md`).
- Make key terms bold. Put English additions in parentheses, italic: `**Begriff** _(term)_`.
- Put comparisons and pros/cons in tables.
- Notes: `> **Merke:** …` (key fact), `> **Faustregel:** …` (rule of thumb), `> **Achtung:** …` (typical mistake or trap).
- Statistics: use real data with source, period and retrieval date, or label them as fictional.
- Never invent sources or results. If fetching or validation isn't possible, tell the user.

## Diagrams

- Draw every diagram as SVG. Don't use Mermaid or downloaded raster images (PNG, JPEG, WebP).
- Embed images as `![Alt text](relative/path.svg)`. Don't use `<picture>` (the GitHub app shows no image then) and no PNG copies.
- Check that content and arrow directions match the text.
- Number the steps in a diagram like the list in the text.
- Keep a diagram at most about 900 px wide; wrap longer flows into several rows.

### SVG Rules

These rules don't apply to the user's own drawings (for example `*.drawio.svg`). Don't change or replace those without being asked.

- Save as `_X.Y-img/<name>.svg` in the subtopic folder (lowercase, underscores) and embed it on its own line, with blank lines around it: `![Alt text](relative/path.svg)`. The alt text and one `<title>` element describe the content.
- Hand-written, static SVG: a fixed `width`, `height` and matching `viewBox`, no scripts, no external resources, no `<foreignObject>`. Write all text as `<text>`/`<tspan>`.
- Colors: fill `#ececff`, borders `#9370db`, lines `#9e9e9e`, plus the fills `#a5d6a7` (green), `#ffe082` (yellow), `#90caf9` (blue) to group or highlight. Use further pastel fills only if more than 4 groups are needed (for example the 7 OSI layers). Keep the background transparent. Text directly on the background is `#9370db`, text on fills is `#333333`.
- Don't rely on color alone: add a label or a legend, and use solid and dashed lines for different line types.
- Arrowheads: `<marker orient="auto">`. Don't use `auto-start-reverse` (some renderers draw it wrong); for two-way arrows, define a second, mirrored marker.
- Font: `font-family="Segoe UI, Helvetica, Arial, sans-serif"`, at least 12 px.
- Keep numbers and definitions in the Markdown as well (for example a table with the activity list). For pure flows, a descriptive alt text is enough.
- Validate: render the final SVG on a dark (`#0d1117`) and a light (`#ffffff`) background. All text must be readable and nothing may be clipped or overlap.
