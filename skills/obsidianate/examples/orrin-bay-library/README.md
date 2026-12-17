---
tags: ["eastside/reference"]
what: "start here: the router to every question this vault answers, and the five test questions"
---
# Orrin Bay Library: the Eastside branch (start here)

An invented vault: the town library opening its second branch on Mill Lane, on 2027-03-06. It is the worked example for the obsidianate skill: copy its shape, not its words. Mira Thorne keeps it.

## Where things are

| I want to know | Open |
|---|---|
| What to close first | The table under "What first" below |
| What is on one person, and who gets each item next | [[Mira Thorne]], [[Joss Alder]] or [[Tamsin Vale]] |
| Every task, with what it waits on | [[All tasks]] |
| What was decided, and which options were turned down | [[All decisions]] |
| Why the branch is closed on Mondays | [[D-01 Open six days and close on Mondays]] |
| The raw numbers behind a decision | [[M-01 Footfall by day at the main branch]], then its raw file |
| Where the rooms and the children's corner candidates are | [[Floor plan]] |
| Which way a request for a missing book travels | [[1a Which way does a book request travel]] (a flowchart; the legend is [[Diagram legend]]) |
| Who does what, in order, when a visitor asks for a missing book | [[2a What happens when a visitor asks for a book that is not on the shelf]] (a sequence diagram) |
| Which kinds of note point at which, and where each link is written | [[3a Which notes point at which]] (a relations diagram) |
| Which states a book request can be in | [[4a Which states can a book request be in]] (a state diagram) |
| What must happen by when to open on 6 March | [[5a What must happen by when to open on 6 March]] (a gantt chart) |
| What the council requires of opening hours, in its own words | [[REQ-01 Opening hours of a new branch]] |
| What changed in the vault lately | [[All changes]] |
| A copy to send to someone without Obsidian | [reports/Status.md](reports/Status.md) |
| What a word means | [[Glossary]] |
| How to edit the vault, and the rules for agents | [[How to edit this vault]], [[AGENTS]] |

Diagram notes are numbered as a zoom series: `1a`, `1b` show the structure, `2a`, `2b` show a flow step by step, `3a` the relations, `4a` the states and `5a` the time. Each title is a question, with its one-line answer under it.

## What first

![[Work.base#What first]]

## Test the vault

A small model should answer each question from this page and at most two more notes. A model reads files as text, so a live view is only a line to it; the plain copy in `reports/` and the names in the folders carry the answer.

| Question | A model reads | A person opens | Notes opened |
|---|---|---|---|
| What should we close first? | [reports/Status.md](reports/Status.md), first row | "What first" above | 1 |
| What is on Joss, and who gets each item next? | `reports/Status.md`, rows whose Owner is Joss Alder | [[Joss Alder]] | 1 |
| Why is Eastside closed on Mondays, and what was turned down? | [[D-01 Open six days and close on Mondays]], then [[M-01 Footfall by day at the main branch]] for the numbers | the same | 2 |
| What holds up moving the first books, and who owns each blocker? | `reports/Status.md`, the row of [[T-05 Move the first books from the main branch\|T-05]] | [[T-05 Move the first books from the main branch]] | 1 |
| What changed lately? | the file names in `changelog/` (date, then title), then the newest note | [[All changes]] | 1 |

## What to copy from this vault

| Strength | Look at |
|---|---|
| Router, index per folder, reading order | this page, [[All tasks]], [[All decisions]], [[All changes]] |
| An id plus words in every name; every id is a link | `tasks/`, `decisions/` |
| State in properties, a `what` line, an `Agent rule` line | [[T-03 Fit the shelving in the reading room]], [[D-03 Fines at Eastside]] |
| One note per owner, grouped by who acts next | [[Joss Alder]], the `This owner` view in `bases/Work.base` |
| Each owner sees what waits on them | [[Joss Alder]], the `Waiting on you` view in `bases/Work.base` |
| Live status, waits on, unblocks N, blocker's owner | `bases/Work.base` |
| Decisions with the options not taken | [[D-01 Open six days and close on Mondays]] |
| Raw archive with a short summary beside it | [[M-01 Footfall by day at the main branch]] |
| Official wording kept verbatim with its source, a summary beside it | [[REQ-01 Opening hours of a new branch]] |
| A diagram as SVG text, with a caption | [[Floor plan]] |
| Mermaid in one style, a zoom series, a shared legend, copy-me templates; the kind is chosen by what the note shows | [[1a Which way does a book request travel]] (flowchart), [[2a What happens when a visitor asks for a book that is not on the shelf]] (sequence), [[3a Which notes point at which]] (relations), [[4a Which states can a book request be in]] (states), [[5a What must happen by when to open on 6 March]] (time), [[Diagram legend]], `templates/` |
| Attachments, a changelog, templates, people | `attachments/`, `changelog/`, `templates/`, `people/` |
| Generated structure and a plain-Markdown copy | `tools/derive.py`, `reports/Status.md` |

## How a rebuild would be done

This vault was built as notes from the start, and `.obsidianate/vault.json` records that, so the skill never asks about it again. Had it begun as plain docs, the skill would have asked once whether to keep them or rebuild them as notes. On a rebuild it would copy every original to `.obsidianate/originals/<date>/` first, write the notes from `templates/`, and finish only when `rebuild.py check` found nothing from the originals missing in the notes. `rebuild.py restore` would put the originals back.

The same file records that the optional style was offered once and taken (`"style": "on"`), so its snippet (`.obsidian/snippets/vault-style.css`, on in `appearance.json`) gives every table its lines and every diagram its frame.
