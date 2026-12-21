---
tags: ["eastside/reference"]
what: "the editors' rules: properties, what is generated, size budgets, where each kind of note goes"
---
# How to edit this vault

For editors. Readers start at [[README]]; terms are in the [[Glossary]].

## Rules

- **Notes are the source.** Edit notes, then run `python3 tools/derive.py`. It writes each item's `blocks` list and [reports/Status.md](../reports/Status.md), and prints `WARN` for a broken rule. Never edit what it writes.
- **State is a property** (`done`, `outcome`, `owner`, `send_to`, `waits_on`), never prose such as "waiting on" or "as of Friday". The views read the properties.
- **One fact in one note.** Elsewhere link `[[note#Heading|label]]`; a table a base already shows is embedded, never copied.
- **Size budget** (prose lines; frontmatter, tables and embeds do not count): task 20, decision 30, home 60, measurement summary 40. Longer evidence goes to `raw/`.
- **An id in text is a link.** Ids are `T-nn`, `D-nn`, `M-nn`; numbers are never reused.
- **`aliases` on concept notes only.** Rename other notes with their links instead.
- **Official text keeps its original words.** A requirement is quoted verbatim with its source in `requirements/`; a summary or diagram sits beside it, never in its place, and other notes link to it.
- **Prefer a diagram or a table to long prose for concepts and flows,** and caption every diagram in one line. Pick the diagram kind by what the note shows (connections, order of calls, relations, states, time); Mermaid diagrams follow [[Diagram legend]]. Copy `templates/Diagram template.md` (flowchart) or `templates/Sequence template.md`, or the finished diagram of another kind.
- **Closing** is one checkbox. A closed note shrinks to a three-line stub.

## Properties

| Property | Holds |
|---|---|
| `id`, `what` | The id that starts the file name; one line saying what the note is |
| `owner` | One link to a person: who acts now |
| `send_to` | Who gets the item when the [[Glossary\|owner]] acts: a link to a person's or a body's note (`[[Town council]]`), or `nobody` when the owner finishes it. A party with no note gets one, so its name is a link. Needed while an item is open; it is the grouping of the `This owner` view |
| `waits_on` | Items this one waits on. The note that waits owns the link |
| `blocks` | Written by `tools/derive.py`: the reverse of `waits_on` |
| `done`, `outcome` | The checkbox; a closed decision also has its answer and source |

## What is live

`bases/Work.base` computes, with no build: **status** (done, waits, can start), **waits on (open)**, **blocker's owner** (the owner of each open blocker, as a link to that person's table), **reaches** (every open item waiting on this one) and **unblocks** (those whose last open wait is this one). Ticking `done` moves all of them.

## Where things go

| Folder | Holds |
|---|---|
| `tasks/`, `decisions/` | One note each, id first; an index `All tasks`, `All decisions` |
| `people/` | One note per owner, embedding the `This owner` view |
| `requirements/` | Official wording, verbatim with its source, and a short summary beside it |
| `measurements/`, `raw/` | A short summary per measurement; the full counts, never edited |
| `concepts/`, `reference/` | Glossary, [[Floor plan\|floor plan]], the diagram legend, these rules |
| `diagrams/` | Mermaid diagrams numbered as a zoom series (`1a` structure, `2a` a flow, `3a` relations, `4a` states, `5a` time); each title is a question |
| `attachments/`, `images/` | Documents received; pictures (the plan is SVG text, so a model can read it) |
| `changelog/` | One append-only note per change; the index is `All changes` |
| `templates/` | A copy-me note; copy it, never edit it in place |
| `reports/`, `bases/`, `tools/` | The plain-Markdown copy; the live queries; the generator |
