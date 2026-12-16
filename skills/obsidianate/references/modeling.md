# Modeling docs as a vault

How to turn a set of docs into entity notes, properties, relations and views. The example at the end runs through one project.

## Vault root

- An existing `.obsidian/` folder marks the vault root. Use it.
- Otherwise, use the deepest folder that contains every doc to embed. Embeds and links resolve only inside the vault.
- In a code repository, a `docs/` folder is usually a better root than the repo root, which would index source files too. Put the choice in the plan.
- In a git repository, propose adding `.obsidian/workspace*.json`, `.obsidian/plugins/` and `.obsidian/community-plugins.json` to `.gitignore`. Obsidian rewrites the workspace files on every click, and plugin code is per machine.
- Obsidian also rewrites `graph.json`, `app.json`, `appearance.json` and open `.base` files when the user changes a setting or clicks a column header. It saves some of these a few seconds after the change. Keep them tracked so the vault opens with the intended graph, views and settings, and commit the user's changes when they ask.
- `graph.json` changes on every zoom (`scale`) and every time the graph opens or closes (`close`). A git clean filter drops just those two keys, so using the graph leaves git clean while real setting changes still show:

  ```bash
  # .gitattributes:   **/.obsidian/graph.json filter=obsidian-graph
  # .gitfilters/obsidian-graph.py: json.load(stdin), pop "scale" and "close", json.dumps(indent=2, ensure_ascii=False)
  git config filter.obsidian-graph.clean "python3 .gitfilters/obsidian-graph.py"   # once per clone; say so in the README
  ```
- Keep the vault root short: the hub note and a README. Generated reports go to `reports/`, superseded files to `archive/`, a glossary to `reference/`. Moving a file keeps wikilinks working (they resolve by name), but plain-text path citations and generated relative links (`../raw/x.txt`) must be updated.
- One folder per note kind, an index in each, raw evidence in `raw/`, pictures in `images/`, per-change notes in `changelog/`: the layout and the reasons are in [design.md](design.md).

## How much structure

Most doc sets are read more than they are queried. Size the vault to the reader's questions, not to everything that could be a record.

- **Default:** the hub, links, section embeds and a filtered graph. Add an entity type only where a reader asks a question across its members ("which decisions are still proposed?"). One or two types is normal for a few dozen to a few hundred docs; zero is a valid answer.
- **A note earns its file** when other notes link to it from more than one place, a view lists it by its properties, or it is worth opening on its own. Otherwise it is a heading in its parent, linked as `[[Parent#Heading]]`. Steps of a how-to, options in a comparison and one-line items stay sections. In one generated vault, moving such parts back into their parent's sections cut 61 notes to 21 and lost the reader nothing; every extra note is one more node in the graph and one more hop.
- **A property earns its place** when a view or a relation uses it ([Designing properties](#designing-properties)). **A tag** when it groups 2 or more notes; one-off keywords go in a list property, found with `[keywords:x]`. In one vault 149 of 204 keyword tags were used once, and the tag pane became a list of one-offs.
- **A base earns its place** when it answers a question over more rows than a reader can scan in the note itself. A list that grows as notes are added (the notes that link here) is an embedded base view; a short fixed list is plain links.

## Finding entities

An **entity** is a thing the docs describe repeatedly with the same attributes. Signals, strongest first:

| Signal | Example | Entity | Properties come from |
|---|---|---|---|
| A table with one row per thing | Services table: name, owner, status | One note per row | The columns |
| The same `## <Name>` heading in several files | `## Billing` in `architecture.md`, `runbook.md`, `costs.md` | One note per name | Facts stated in each section |
| Files with one shape | `adr/0007-*.md`, each with `Status:` and `Date:` lines | One note per file, or properties on the file itself | The fixed lines |
| List items with fixed fields | `- **Risk:** … **Owner:** … **Severity:** …` | One note per item | The labelled fields |
| Names that many docs mention | Team names, components, people | One note per name, mainly as link targets | Little; their value is backlinks and inline bases |

If a thing shows up fewer than 3 times, keep it as plain text. A base with two rows adds nothing.

When the entity already is a file (an ADR, say), adding properties to that file means editing a doc. Propose a separate note in its folder that embeds the file, unless the user wants frontmatter added to the doc itself.

## Designing properties

- **Start from questions.** List the questions a reader asks: "What is blocked?", "Who owns what?", "What is in progress?", "What is slow?". Each question becomes a view, and each view needs specific properties. Drop any property that no view and no relation uses.
- **Keys:** `snake_case`, the same key and meaning across every entity type (`status` everywhere, not `state` in one folder).
- **Enums:** a closed set of values written identically, for example `status: Blocked | Ready | In progress | Done`. List the allowed values in the plan. Sort orders and icons come from formulas, not from extra properties.
- **There is no dropdown type.** The property types are text, list, number, checkbox, date, date & time and tags. The value editor suggests values already used for that key somewhere in the vault, so a value no note uses yet is not offered, and a key shared by several entity types (`status` on risks, decisions and services) offers all of their values.
- **Two states → checkbox.** Use a checkbox for any yes/no state (`taken`, `solved`, `blocks_release`): a real toggle that can't be mistyped. Keep text only for states that may grow (`open`, `fixed`, later `won't fix`).
- **Closed items hide themselves.** A done-style checkbox drives every view: views filter `!solved`, one extra view lists the solved ones, totals skip them, and the graph filter drops them (`-[solved:true]`). When closing one item should change another (an accepted decision makes a dependent task required or moot), the generator warns until someone resolves it.
- **Derive, don't ask, and derive live.** A value that follows from others (a service's "ready to release" from its open blocking risks) is a base formula over the linked notes' properties ([bases.md](bases.md#patterns)), so ticking a checkbox updates it with no build. The generator writes only structure: reverse link lists, which change when notes are added, not when states change. Never a hand-set copy, and never a generator-written state or count; both drift. Say in the editors' note which values are live.
- **Relations:** a list of quoted wikilinks, such as `owners: ["[[Team A]]"]`, on the side that owns the relation ([Relations](#relations)). Frontmatter links count in `file.links`, `file.hasLink()`, backlinks and the graph, so the body needs no second copy. Seen in the app: a `file.hasLink(this.file)` view on an entity listed every note whose property alone linked it.
- **Sources:** a `source` property holding a link to the exact section the data came from (`"[[architecture#Billing]]"`).
- **Key names:** check each new key against every existing note, the hub note included. A key that already holds a URL in one note and a list in another is a type conflict.
- **Types:** declare each key's type in `.obsidian/types.json` (see [obsidian-syntax.md](obsidian-syntax.md#property-types)). One key, one type in every note; mixed types make Obsidian show a type-conflict warning.
- **Tags:** one tag per entity type, namespaced: `<project>/<type>`, such as `shop/service`. The base filters on folder and tag, so a stray note in the folder stays out.
- **Body lines that restate properties** (a "Size: 3 days" line under a `size` property) are written by the generator
  from the property, or dropped. Hand-kept copies drift: one vault had 25 stale ones within a week.
- **Free text:** keep it short (one line, such as `main_gap`). Longer prose belongs in the docs and gets embedded.
- **`what`:** every entity has a one-line `what` property saying what the note is. A table with a `what` column lets a reader or a model choose a note without opening any.
- **`owner` holds one link.** Bases groups a list property as one combined group, so two owners make one odd group, not two. A thing with two next actors becomes two notes joined by a wait.
- **`id`:** a note kind that people cite (gap, bug, decision) has an `id` property equal to the file name's prefix, one prefix per kind, numbers never reused. See [design.md](design.md#2-name-each-note-by-an-id-plus-words).

## Relations

A relation written on both sides, or as a property plus a matching body list, needs every edit twice and drifts. Give each relation one owner:

- **Owner:** the side that holds the per-pair context, or else the side that changes more often. Example: a risk note owns `services:` because "why this risk matters to this service" is about the risk.
- **Per-pair context:** a list property on the owner, one line per target, in the form `Target name: text`, such as `impact: ["Checkout: totals differ until fixed."]`. Keep the text plain; links inside formula output are not known to render.
- **Other side:** one shared view, embedded in each note: `![[Risks.base#This service]]`, with the view filtered by `list(services).contains(this)` and a formula that picks the line for `this` ([bases.md](bases.md#patterns)). One query file serves every note, and the view updates as soon as the owner changes.
- **Derived wording:** text such as "blocks the release" comes from a formula over the owner's property, not typed per pair.
- **Migrating existing lists:** first check that every copy agrees (body bullets, the property on each side) and report the differences. Move each pair's context into the owner's list, and drop wording a formula now supplies.
- **Outside Obsidian:** GitHub and GitLab show the embed as text. A generated portable file (a report, an export) renders the same rows as a static table.

## Note anatomy

Every entity note has the same shape:

```markdown
---
tags:
  - shop/service
status: Blocked
owners:
  - "[[Payments team]]"
tier: "1"
source: "[[architecture#Billing]]"
jira:
---
# Billing

> [!warning] Blocked · tier 1
> **Main gap:** card vault migration has no owner.
> **Owners:** [[Payments team]]

## Details

![[architecture#Billing]]

## Related

- [[Card vault migration]]
- Runbook: [[runbook#Billing]]
```

- **File name** is an id plus words for a cited kind (`GAP-02 Export drops the time zone`), the plain subject for the rest (`Billing`). **H1** equals the file name and is a short noun phrase (under about 60 characters), since it is every link's text; a full statement goes in the first line of the body. A renamed path leaves the old file and its links behind, so keep the path once emitted, and rename only as a deliberate move with its links fixed. Do not park the old title in `aliases` ([design.md](design.md#8-keywords-how-a-reader-or-model-finds-a-note-by-a-word)).
- **Size:** a kind has a prose-line budget (frontmatter, tables, code and embeds don't count), stated in the editors' note; evidence beyond it goes to `raw/`. See [design.md](design.md#3-short-notes-one-fact-in-one-place).
- **Agent rule:** a decision-style note may open, under the H1, with one line `Agent rule: <what a reader must do or never do>`. It is the only line a model needs.
- **The verdict callout** comes first. Its type tracks the state: `success` (fine), `warning` (needs work), `danger` (blocked or broken), `info` (neutral). The title carries the 2–3 key properties so the note reads well without the properties panel.
- **Details** embeds the source section. When an entity's text lives in several docs, embed one section per doc under its own sub-heading.
- **Related** holds outgoing links that say what the relation is ("replaces [[Old API]]"), which no property holds. The notes that link here are a base view (`file.hasLink(this.file)`), never a written list: the view updates when one is added or deleted, a written list goes stale.
- **Reading order:** the verdict, the main content, then supporting detail (evidence tables, long lists) in a collapsed callout, and heavy media and raw output last. A link can target a whole callout but not a line inside it, so keep block ids and link targets out of callouts.
- **Status rows** (in the verdict callout or a status table) each state only their own finding. When the cause belongs to another row, this row names only its effect, in plain words.

## Hub note

The hub is the vault's start page, read by people opening Obsidian for the first time. Put it at the vault root and name it by its subject in plain words ("Shop service health", not a ticket key); keep the ticket key in a property, not an alias.

1. Frontmatter: `tags`, plus project facts (links to the tracker, the repo, the due date).
2. A `tip` callout "Start here", 3–5 lines: what this page holds, where the other tables are (`views/`), what to send to someone without Obsidian, and a link to the editors' note.
3. A collapsed `note` callout "Words used here": one plain line for each of 3–5 domain words.
4. The summary or key findings, then the one main view embedded under its heading. A main chart is embedded from its diagram note, never copied; when the vault has full-chart twins, one line above the overview links them ([obsidian-syntax.md](obsidian-syntax.md#mermaid-style)). Put embedded bases directly under headings, not inside callouts; nobody has confirmed that a base inside a collapsed callout renders.
5. A "Views" table: the reader's question, then a link to the view note that answers it.
6. A "Graph" section: how to open it (`Cmd+G`, `Ctrl+G` on Windows) and a table of what each colour means. Colours follow properties, so say they update by themselves.
   - **One colour per meaning.** Each entity type and each state gets its own colour, never reused. Keep red for blocked
     and green for ready; give in-between states other hues (orange, yellow), and pick icons whose rendered colour
     matches the graph colour (emoji moons render yellow, whatever state they stand for).
   - **The graph reads stored properties only.** Colour groups query `[status:blocked]`, not base formulas. A state the
     graph must show is a property the generator writes, so it lags until the next build; the editors' note says so.
   - **Show what matters, not every note.** Filter the graph to the notes that hold something up (a `graph_hold`
     checkbox the generator sets on anything that blocks), rather than every open item of a type.
7. A "Get the latest version" line for git-backed vaults: Settings → Community plugins → Turn on → Browse, search Git, Install, Enable. Beside it, one optional line for zooming a diagram: the same steps with Zoomdrag (`diagram-zoom-drag`), which adds zoom, drag and full screen to every diagram and image.

Make the hub, or a `README`, a **router**: a table `I want to know | Open`, one row per question a reader asks, each linking the one note, folder index or view that answers it. A reader or a small model gets from the first page to any note in two hops. Keep a one-line "Words used here" instead of a glossary tour; the glossary note is a link.

Everything for editors (how the generator works, which properties are derived, which note owns which relation, the folder table) goes in a separate note such as `reference/How to edit this vault.md`. The hub links to it in one line.

A base embed (`![[X.base#View]]`) runs that view inside the note, and `this` is the embedding note. A view that filters on `this` therefore gives each note its own rows from one shared file. Use that in place of copying an inline ```` ```base ```` block into every note.

## Views

| Reader question | View | Configuration |
|---|---|---|
| What is the overall picture? | Table grouped by the main enum | `groupBy` + `groupOrder`, `summaries: {file.name: Filled}` for counts |
| What is blocked or at risk? | Filtered table | View-level `filters` on the enum |
| Who owns what? | Table grouped by a single-valued `owner` | A list property groups as one combined group, so use one `owner` link per note. Each owner's note embeds a shared `This owner` view filtered by `owner == this` |
| What is the state of the work? | Kanban | `groupBy` a **note** property such as `status`, `groupOrder` lists every column. Dragging edits the property |
| Browse visually | Cards | A few short properties |
| Everything | Wide table | Every property; good for bulk editing |
| What belongs to this team or component? | Shared view embedded in each note | `list(owners).contains(this)` or `file.hasLink(this.file)` filter |
| What happened, in what order? | Table sorted by `date` ASC | Decisions, incidents, releases; reads as a story, oldest first |
| What should we act on first? | Priority table | Numeric formulas such as `list(services).length`, sorted DESC; counts across notes (items only this one holds) as live `asFile()` formulas. Show "unblocks N" and "reaches N" ([bases.md](bases.md#patterns)) |
| What changed lately? | Changelog table | One append-only note per change; the view sorts by `date` DESC |

Formulas supply icons and orderings (see [bases.md](bases.md#patterns)). Keep 4–7 views per base. Name views by the question they answer, because embeds pick a view by its exact name.

**One note per view.** Give each view a note in `views/` named by its question ("Risks that block the most services"), holding one sentence on how to read it and `![[Risks.base#…]]`. The sidebar then reads like a menu, and the formulas stay in one `.base` file. Splitting views into separate `.base` files would copy every formula into each.

## Cases: one person each

When work passes between people (asks, hand-offs, follow-ups), model each person's part as its own **case**: a note with one `owner`, holding one action or question for that person. Two people acting means two cases, linked by `held_by` (who waits on whom). A case table then reads per person, and nobody opens their case to find someone else's to-do in it.

```markdown
---
owner: "[[Mira Thorne]]"
what: "should the branch open on Sundays?"
done: false
---
# C-07 Sunday opening

Should the new branch open on Sundays?
- **Yes:** the rota gains a Sunday shift from March.
- **No:** it opens six days, as planned.
- **Details:** [[#Details]], below the log.

## Log

- 2026-12-14: put to her at the staff meeting (minutes, item 4).
- 2026-12-16: she asked for the footfall numbers first.

## Details

The reasons, the example and the links: written once, here.
```

- **The top is for the owner, and cheap to read:** at most 6 lines above `## Log`. The first line and `what` are the question or the action itself, never the owner's name and never "ask <owner>": "Should the branch open on Sundays?", not "ask Mira about Sundays". Then what each answer starts, a screenshot when one makes the question clear, and a link to the details.
- **The log is append-only:** dated one-liners, newest last, each with its source (a message, a meeting, a merge). A line is never rewritten, moved or deleted; a correction is a new line. Only the top and the frontmatter change, to stay current, so a reader sees the state at the top and the history below.
- **A wrapper** is the shape for "may I ask that party?". The approver's case holds only the question (`Are you OK with Joss asking the council whether …?`), what yes and no start, why it is theirs, and `wraps: "[[C-06 …]]"`, the case it asks about. The details live once, in the wrapped case; the wrapper never copies them.
- **A resolved case moves to an `Archive/` folder** with its file name and id. It is never deleted, because links and the changelog point at it, and moving is as cheap. Views and owner pages filter on the open folder (`file.inFolder("cases/Open")`); a `Closed` view reads the archive.

## Optional extras

- **Canvas:** a board with one group per enum value and file cards coloured by state. Worth it when the spatial grouping says something that a table doesn't. See [canvas.md](canvas.md).
- **Width snippet:** [`assets/wide-notes.css`](../assets/wide-notes.css) widens notes and tables. Wide tables are common in converted docs.
- **Graph view:** `.obsidian/graph.json` holds a `search` filter in search syntax (`path:x`, `tag:#a/b`, `[key:value]`, `-`, `OR`, parentheses). Wrap an `OR` list before excluding: `(path:a OR path:b) -path:bases`. With "Existing files only" off, `.base` files can show as loose nodes; exclude their folder, or add it to Settings → Files and links → Excluded files, which also hides it from search. Centre it on the main entity type and add a folder only when its notes link mainly to that type. Leave out hubs, reports, glossaries, view notes, logs, one-note-per-event records and shared-mechanism notes: they are metadata, or they link to everything and pull the graph into one knot. Before adding a folder, count its links to notes other than the main type; those make the web. After filtering, check that most notes still have an edge; over half orphaned means the filter dropped the notes that connect them. Write `search` only when it is empty or still the one you wrote; a search the user typed is theirs (a `merge: true` write replaces it). Colour groups apply the first matching query, so list `["status":"a"]` per value and then `["status":]` as a catch-all, and put a state group (`path:risks [accepted:true]`) above its type group. Pick colours for the other types that differ clearly from the state colours.
- **Raw evidence:** keep verbatim output, logs and exports in `raw/`, and link a 40-line summary note to a heading in the raw file ([design.md](design.md#10-raw-evidence-in-an-archive-summaries-in-the-notes)). Tab-separated or fixed-width output reads better as Markdown tables. Generate the tables from the file rather than pasting them: put cells containing `<`, `{`, `[`, `*` or `|` in backticks, escape `|`, right-align numeric columns, fold tables over about 30 rows into a collapsed callout, and keep JSON and logs as fenced text. Check that every token of the file appears in the table, in order.
- **A long source doc cited by line number:** keep it verbatim, because other files cite its lines. Generate one note per section from its line range (store the range as a property), and turn bold lead-ins (`- **Metric:** …`) into headings so links can target `#Metric`. Replace each line citation with a heading link by finding the cited phrase in the section.
- **Two reports:** a generator can write a full portable report and a brief one for non-technical readers (verdicts, open items and decisions only). Links in the brief to what it leaves out point to the full report's anchors (`REPORT.md#slug`), so one set of notes feeds both.
- **Task checkboxes** in owner notes for open questions (`- [ ] …`). Obsidian's task search and the CLI's `tasks` command find them.

## Worked example

The project has `docs/architecture.md`, with a table of 6 services (name, owner, status, tier) and one `## <Service>` section each; `docs/adr/0001…0009-*.md`, each with `Status:`; and 3 team names spread across the docs.

| Entity | Folder, tag | Properties | Embeds |
|---|---|---|---|
| Service (6) | `services/`, `shop/service` | `status`, `tier`, `owners`, `source` | `![[architecture#<Service>]]` |
| Decision (9) | `decisions/`, `shop/decision` | `status`, `date`, `affects` (services), `source` | `![[0007-use-queues]]` (whole file) |
| Team (3) | `teams/`, `shop/team` | `channel` | None; holds an inline base of the services that link it |

- **`Services.base` views:** By status (grouped table), Blocked, By owner, Board (kanban on `status`), All properties.
- **`Decisions.base` views:** By status, Recent (sorted by `date` DESC).
- **Hub note `Shop docs.md`:** a summary callout ("6 services: 1 blocked; 9 decisions: 2 proposed"), then Services by status, Blocked and Decisions by status.
