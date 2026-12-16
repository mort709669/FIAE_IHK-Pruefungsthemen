---
applyTo: "Prüfungsvorbereitung/Abschlussprüfung Teil 1/**,Prüfungsvorbereitung/Anki/**,CHANGELOG.md"
description: "Version numbers and changelog for AP1 entries and Anki cards"
---

# Versioning

`CHANGELOG.md` (German) is the only changelog. It holds two versions: overall (entries and cards) and Anki cards.

- Scope: only `Prüfungsvorbereitung/Abschlussprüfung Teil 1/` and `Prüfungsvorbereitung/Anki/`. Changes in any other folder never raise a version and never appear in the changelog.
- Format `vMAJOR.MINOR.PATCH`; a raised digit resets the digits after it to 0.
- PATCH: typo, broken link, small design fix. MINOR: new entry, section, exercises, cards or diagrams. MAJOR: new structure, layout change for all cards, new card set.
- The overall version rises with every change in scope, also if only cards change; the largest change decides. The Anki version rises only if cards change.
- Raise once per commit, not per edit: if the top version is not committed yet, extend its section. Exception: `v1.0.0` is closed, the next change raises it.
- Anki: set `VERSION` in `Anki/Erstellung/build_apkg.py` and build. The build names the file `FIAE-AP1_anki-cards_vX.Y.Z.apkg` and deletes the previous one. The folder stays `Anki`.
- Update the table at the top of `CHANGELOG.md` and add a section above the latest version: `## vX.Y.Z`, the date as `_DD.MM.YYYY_`, then `### 📖 Hefteinträge` and `### 🃏 Anki-Karten (vX.Y.Z)` with `<br>` between them. Omit a part without changes. Separate versions with `<br>`, `---`, `<br>`. The version rules stay in the collapsed `<details>` at the top.
- Describe MINOR and MAJOR changes in a few bullets for readers; PATCH gets one short bullet.
- Link every mentioned entry (relative path from the repo root, URL-encoded). For the cards link the folder `Anki/Import`, not the `.apkg`, because the build deletes the previous file. If an entry is renamed, fix its links here too.
- Don't rename `cards_v2/` or the decks in Anki for a new version; the `v2` in file names and card ids is not the version.
