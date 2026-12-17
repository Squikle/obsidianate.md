# Designing a vault that is cheap for AI to read

A vault is good when a small model (Haiku-class) answers a question from it by reading a few hundred lines, not the vault. Every rule below serves that: find the right note in 1–2 hops, read only that note, trust what it says. People gain from the same rules, because short, named, linked notes are what they want too.

Size comes first: a vault is only as big as its docs need ([How much structure](modeling.md#how-much-structure)). Every extra note is one more hop and one more thing to keep true, so promote a section to a note only when it earns its file. The rules below apply to the notes, folders and views you do create.

Rules, most important first. Each says what to do and what it saves.

## 1. A reading order, and every note within 2 hops

- **Entry file:** `AGENTS.md` at the vault root (agent rules, 4–7 KB at most) plus `README.md` or the hub note. Tool-specific files (`CLAUDE.md`) say one line: "Read AGENTS.md first."
- **README is a router:** a table `I want to know | Open`, one row per question a reader asks, each linking the one note, folder index or view that answers it. Not a tour, not an introduction.
- **Every folder with more than a handful of notes has an index:** a note (`index.md`) or a view (`![[Items.base#All]]`) that lists its notes with one line each (the `what` property). A model reads the index, then one note.
- **Test it:** README → index → note is 2 hops. A note 3 or more hops deep, or reachable only by search, needs a README row.
- **Saves:** the model never lists the vault, greps blind or opens a long note to see whether it is the right one.

## 2. Name each note by an id plus words

- Pattern: `<ID> <words that say what it says>.md`, for example `GAP-02 Export drops the time zone.md` or `2026-03-04 Move billing to queues.md`. The id is stable and short; the words are the summary a model reads from a directory listing.
- One id prefix per note kind (`GAP-`, `BUG-`, `DEC-`, `T-`), numbers never reused, the id also in an `id` property. Folder = kind: `gaps/`, `bugs/`, `decisions/`.
- An id in running text is a link (`[[GAP-02 Export drops the time zone|GAP-02]]`), never plain text: a plain id cannot be followed or counted. A foreign tracker key goes in a `jira`-style property as a bare key.
- Notes that have no id (concepts, people, services) take their plain subject name: `Billing.md`. Never `notes2.md`, `final.md` or a date alone.
- **Saves:** `ls` or one file-name grep answers "which note is it", and a question mentioning `GAP-02` maps to a file without reading anything.

## 3. Short notes, one fact in one place

- **Size budget per kind**, in prose lines (frontmatter, tables, code and embeds don't count): for example entity note ≤ 25, task ≤ 40, decision ≤ 15, hub ≤ 60. A budget is a number written in the editors' note and checked by the build; go over only for evidence (a `file:line`, a query, a measured number).
- **Each fact lives in one note;** elsewhere it is a link `[[note#Heading|label]]` or an embed. A copy goes stale and a model cannot tell which copy is true.
- **Keep sources, cut narration:** `file:line`, ticket keys, measured numbers stay; history, how-we-found-it and repeated caveats go. What you cut is your own narration, never the source's words: see the next bullet.
- **Readers first: a reader's note never explains the vault's own mechanics.** No pixel sizes, size rules, box counts, build steps, checks, or how the note was made. A reader's note says what the thing is and how it works; the vault's mechanics go in the editors' note, and what changed goes in git.
- **Official text keeps its original words.** A requirement, a decision's wording, a policy or anything quoted from a source stays verbatim with its source (a clause, a date, a link). A summary, table or diagram may sit beside it, never in its place: a paraphrase loses details no one can recover.
- **Closed items shrink** to a 3-line stub: what it was, why it closed, a link.
- **Saves:** a note read whole costs a few hundred tokens, so a model can open five and still have room.

## 4. State lives in properties, not prose

- Status, owner, done, outcome, dates are properties with closed vocabularies. A body never says "waiting on", "as of Tuesday" or "in review"; a view reads the property.
- Every note has a `what` property: one line saying what the note is, so a table of notes answers "what is this" without opening any.
- A decision-style note opens with an `Agent rule:` line, the one thing a model must obey from it ("Never re-propose option B"). Read it first, and the rest only when needed.
- **Current state has one home:** the README, the index and the views. Everything else holds stable facts and the properties the views read.
- **Saves:** a status question is answered by one view; nobody greps prose for "blocked".

## 5. Generated views, not hand-kept lists

- A list that follows from properties is a Base view embedded where it is read (`![[Tasks.base#This service]]`), so it is never stale. See [bases.md](bases.md#patterns).
- Counts, "can start / waits on" and reverse lists ("used by", "blocks") are live formulas over forward links. Only structure that changes when notes are added (a reverse link list, an id check) is written by a build script, which also prints `WARN` for each broken rule. Never type a count.
- Give a plain-Markdown copy to readers who lack Obsidian: a generated `reports/Status.md` with the same rows as static tables. One set of notes feeds both.
- **Saves:** one small view replaces reading every note it summarises; a model reads the view's page, not 40 notes.

## 6. Rank by what it unblocks

- A priority view answers "what first?" with numbers that sort: **unblocks N** (items that wait on this one alone, so closing it frees them), **reaches N** (every item that waits on it, including those waiting on others too) and the open items waiting on its outcome. Sort by those, descending. Pattern: [bases.md](bases.md#patterns).
- Name the columns in the reader's words ("Services unblocked when done"), and say in the view note how each is counted.
- **Saves:** the model reads one ranked table instead of reasoning over the dependency graph.

## 7. Links make a graph with meaning

- Links are wiki-style and typed by property: `owners`, `blocks`, `depends_on`, `affects`. Each relation has one owning side ([modeling.md](modeling.md#relations)); the other side is an embedded view. Reverse lists are views, not typed lists.
- Link at first use to the exact section, `[[note#Heading|label]]`. A bare "see also" list that repeats frontmatter links is cut.
- Hubs, glossaries and indexes link to everything, so exclude them from the graph filter; the graph then shows the real web ([modeling.md](modeling.md#optional-extras)).
- Colour by property (kind, state) and keep one colour per meaning.
- **Saves:** a model follows a link instead of searching, and a broken or missing link is a `WARN` rather than a silent gap.

## 8. Keywords: how a reader or model finds a note by a word

- **File names carry the words** (rule 2). Rename a note to change its words; links follow a rename.
- **No `aliases`.** An alias hides a renamed id, and the link check cannot see it (links resolve by file name, so a typed `[[Alias]]` stays unresolved). An id appears as a link, never as an old-id alias. A tracker key goes in its own property.
- **A glossary note** defines each domain word once, in a line. Other notes link it on first use rather than redefining.
- **Namespaced tags** name the kind (`<project>/<kind>`); a base filters on the tag, so a stray file in the folder stays out, and leaves out the templates folder (`'!file.inFolder("templates")'` in its top-level `and`), because each template carries its type's tag and would show as a row. The checker warns on a base that lists a type with a template and does not leave the folder out.
- **Saves:** a Haiku-class model searching for a word hits the right file name or glossary line first.

## 9. Ownership per person or team

- `owner` is **one** value (one note link), not a list: a Bases view groups a list as a single combined group, so two owners would be one group, not two. An item with two next actors is two items, linked by a wait.
- **A wait is seen from both ends.** The waiting item names its blocker and the blocker's owner; the blocker's owner sees the wait on their own page. A wait only its waiter sees is lost work: the person who could end it never hears of it.
- Each person or team has a note (`people/`, `teams/`) that embeds the shared view for them: `![[Items.base#This owner]]`, filtered by `owner == this`. Their page is always their open work; nobody keeps it by hand.
- "Owner" means who acts next, not who reported it or who cares.
- **Saves:** "what is on Sam?" opens one note and reads one view.

## 10. Raw evidence in an archive, summaries in the notes

- Measurements, exports, logs, query output and long source text go to `raw/<folder>/<name>.md` (or `.txt`), verbatim and never edited. The note beside it is a summary of at most 40 lines that links a heading in the raw file.
- Tables from tab-separated or fixed-width output are generated, not pasted ([modeling.md](modeling.md#optional-extras)).
- Put raw files outside the graph filter and, if they are large, out of search (Settings → Excluded files).
- **Saves:** the model reads 40 lines by default and opens the raw file only when the exact number or line matters.

## 11. Attachments and visuals, with a text line

- Keep files in `attachments/` (documents) and `images/` (pictures), or in an `images/` folder beside the notes that use them. Name each one by what it shows. Embed with a width: `![[name.png|400]]`.
- **Prefer a diagram or a table to long prose, for concepts and flows** (never for official text: a requirement, decision wording or policy is quoted verbatim, with a diagram or summary beside it; see rule 3). A Mermaid diagram of the kind the thing needs (a flowchart for connections, a sequence diagram for the order of calls, an ER diagram for relations, a state diagram for statuses, a gantt for time), a table for options or comparisons, a Canvas for a spatial grouping, a screenshot for a screen, status icons and graph colours for state: each says in one glance what takes a page. Use one Mermaid style across the vault, with a shared legend ([Mermaid style](obsidian-syntax.md#mermaid-style)). One flow is never split into frames that draw a part twice; a whole picture beats near square: a reader who sees a part twice reads two charts and loses the path between them.
- **Every diagram or image has a one-line caption** in the note (what it shows, the date or version). A model reads text cheaply and images expensively, so the caption is what it uses.
- **Saves:** people get the picture, the model gets the caption, and neither pays for the other.

## 12. A changelog, people and templates

- `changelog/` holds one note per change to the vault, append-only: `YYYY-MM-DD <title>.md` with `date`, `author`, `kind`, `notes` (links) and `why` in frontmatter. A model asking "what changed lately" reads one view. A mistake gets a new entry that corrects the old one.
- `people/` holds one note per person (role, contact, what is waiting on them). `templates/` holds a copy-me note per kind, so a new note has the right properties.
- **Every note type in use has its template,** one per type (a note's first tag), with the type's properties and the headings each note of it keeps; a new type gets its template in the same change. A new note starts as a copy of its template, then a heading may add words after the template's own (`What each part did, and when`). Shape a missing template from the notes of its type that exist. The checker warns on a type with no template and on a note missing its template's headings.
- **Saves:** history never needs to be inferred from notes, and a new note starts in the right shape.

## 13. The vault's own rules file

`AGENTS.md` at the root says, in this order, and nothing else:

1. **Answer a question:** start at README; use the router rows; cite the notes used as `[[links]]`; say "not in the vault" rather than guess.
2. **Change the vault:** load the skill that built it first (this one, by name and path) and do the whole change by it; a new note starts from its type's template in `templates/`; pull first, edit in place, one fact per note, never edit generated blocks, run the build to 0 `WARN`, add a changelog note.
3. **Resolve an open item:** which property to set and what the build then updates.
4. **What the vault holds and does not hold:** stable facts and sources, not chat drafts or live pipeline state.
5. **Who to ask** when a call is not the agent's.

Link to the editors' note for the details; do not copy it. **Saves:** the model reads 4–7 KB once and knows how to behave.

## Plain docs beside a vault

A folder may hold a vault, plain Markdown, or a mix. Plain docs are valid: never flag them, convert them or add frontmatter unasked. Apply these rules to a note you create or a vault someone asks you to grow. A plain doc that follows rules 2 and 3 (named by what it says, short, one fact once) is already efficient.

## Navigation test

Before handing over, ask a small model five real questions (a status, a decision, an owner, a number, a "what changed"). Each answer must come from the README router and at most two further notes. The notes that took more are the fix list: add a router row, an index line, or an alias. Procedure: [verify.md](verify.md#navigation-test).
