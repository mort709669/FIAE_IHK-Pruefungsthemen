# Instructions for AI Agents

German study material for the IHK final exam part 1 (AP1), IT specialist for application development: Markdown notebook entries, SVG diagrams and Anki cards.

The rules are in `instructions/`. **Before you create, change, rename or delete a file, read every rule file whose scope matches.** They are not loaded automatically.

| Scope | Read first |
| ----- | ---------- |
| Any Markdown file or SVG diagram | [instructions/markdown.md](instructions/markdown.md) |
| `Prüfungsvorbereitung/Abschlussprüfung Teil 1/` | [instructions/ap1-hefteintraege.md](instructions/ap1-hefteintraege.md) and [instructions/versioning.md](instructions/versioning.md) |
| `Prüfungsvorbereitung/Anki/` | [instructions/anki-karten.md](instructions/anki-karten.md) and [instructions/versioning.md](instructions/versioning.md) |
| `CHANGELOG.md` | [instructions/versioning.md](instructions/versioning.md) |
| `instructions/`, `AGENTS.md`, `CLAUDE.md` | [instructions/authoring.md](instructions/authoring.md) |

## Chat commands

- `/commit-msg` (also without the slash): suggest one short English commit message in a code block. Don't commit.
  - Base it on the uncommitted changes; if something is staged, only on that.
  - One line, imperative, about 70 characters at most.
  - Version prefix only for the commit that publishes a new overall version in the public repo: `v1.2.2: Restyle topic menu, serve PNG diagrams on phones`. Summarize all changes since the last published version there. Commits in the private repo get no version.
  - Also suggest it unasked at the end of your reply after a larger finished task (several files, or a new or reworked feature), not after small fixes or questions.
