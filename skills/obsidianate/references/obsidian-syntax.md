# Obsidian Markdown: what a converted vault uses

Obsidian extends CommonMark and GitHub Flavored Markdown. This page covers only the parts a converted vault needs, plus the traps. Full docs: <https://help.obsidian.md/obsidian-flavored-markdown>.

## Links

```markdown
[[Note]]                    link by file name (no extension, no folder)
[[folder/Note]]             path link; use it when two files share a name
[[Note|Shown text]]         alias
[[Note#Heading]]            section;  [[Note#Heading#Sub]] nested heading
[[Note#^block-id]]          block; mark the block with " ^block-id" at the end of its line
[[#Heading]]                heading in the same note
[[Things.base#View name]]   a base view
[text](https://…)           external links only
```

- Links resolve by **file name**, not by the `aliases` property and not by the H1. A bare `[[Alias]]` stays unresolved.
- Inside a table cell, escape the alias pipe: `[[Note\|Shown]]`.
- GitHub-style anchors (`[Risks](#key-risks)`) do not navigate in Obsidian. In vault notes, use `[[#Key risks]]`. In shared docs, leave them; they work on GitHub and GitLab, and the Outline pane covers navigation in Obsidian.
- A heading link must match the heading text. A heading that contains `# | ^ : [ ]` makes a fragile target, because those characters mean something inside a link. Run the checker, and confirm such links in the app.
- A file name with a dot (`Release v1.5.md`) links fine as `[[Release v1.5]]`, but the Obsidian CLI treats the dot as the start of an extension; pass the full name with `.md` there.
- File names must not contain `\ / : * ? " < > |`. Avoid `# ^ [ ]` as well, because they break links.

## Embeds

`!` in front of a link renders the target in place:

```markdown
![[Note]]                   whole note
![[Note#Heading]]           one section: from the heading to the next heading of the same or higher level
![[Note#^block-id]]         one block (a paragraph, list or table with a block id)
![[Things.base]]            a base, first view
![[Things.base#View name]]  a base, named view
![[image.png|400]]          image, 400 px wide
```

- An embedded section brings its sub-headings along. To embed one table from a long section, give the table a block id: a line with `^table-id` directly after it. That edits the doc, so it needs the user's yes.

## Callouts

```markdown
> [!warning] Title text
> Body line.

> [!info]- Collapsed by default
> Body.
```

Types: `note`, `abstract` (`summary`, `tldr`), `info`, `todo`, `tip` (`hint`, `important`), `success` (`check`, `done`), `question` (`faq`), `warning` (`caution`), `failure` (`fail`), `danger` (`error`), `bug`, `example`, `quote`. Add `-` after `]` to collapse by default or `+` to start expanded and foldable. Callouts nest with `> >`.

A link or embed can target a whole callout (give it a block id on the line after it), not a line inside one. Keep text that other notes link line by line outside callouts.

## Properties

Frontmatter is YAML between `---` lines at the very top of the file.

```yaml
---
tags:
  - shop/service
aliases:
  - Billing service
status: Blocked
owners:
  - "[[Payments team]]"
due: 2026-12-01
done: false
---
```

- **Quote every wikilink:** an unquoted `[[X]]` is a nested YAML list, not a link.
- **A value is a link only when the whole value is one wikilink.** A Base, and the Properties panel, render
  `"[[Fix login|🔧 Fix login]]"` as a link and `"🔧 [[Fix login]]"` as plain text; so does `"Due: [[Fix login]], [[Add search]]"`.
  Put an icon or a label in the alias, and give a list one link per item: `["[[Fix login|🔧 Fix login]]", "[[Add search|🔧 Add search]]"]`.
  A generated Markdown table that shows the same value escapes the alias pipe (`[[Fix login\|🔧 Fix login]]`).
  A sentence that holds links (a reason, a note) stays text in a Base: keep it, or move it to the body.
  The checker warns on a short label beside a link. Source: Obsidian help, Bases syntax, "Files and links".
- **A link outside the vault, in a property:** `"[ABC-12](https://tracker.example.com/browse/ABC-12)"` shows the label and opens the URL from the Properties panel and from a Base cell (measured in 1.15.1); a bare URL opens too but shows whole; a bare key is text in the panel. A list holds one link per item.
- `tags` take no `#`, no spaces, and at least one non-digit character. Nest them with `/`.
- Keep properties flat. Obsidian cannot show or query nested objects.
- Strings that contain `: # [ ] { } , & * ? | < > = ! % @` or a backtick need quotes.

### Property types

Set them in `.obsidian/types.json` so every note uses the same type:

```json
{ "types": { "status": "text", "owners": "multitext", "tier": "number", "due": "date", "done": "checkbox" } }
```

The type names are `text`, `multitext` (list), `number`, `checkbox`, `date`, `datetime`, plus `aliases` and `tags` for those two keys.

## Other syntax worth using

- **Tasks:** `- [ ] open question`, `- [x] answered`. Obsidian search finds them with `task-todo:`, the CLI with `obsidian tasks todo`.
- **Comments:** `%%hidden in reading view%%`, for notes to maintainers.
- **Highlights:** `==text==`.
- **Mermaid:** a ```` ```mermaid ```` block renders. Add `class NodeName internal-link;` to make a node a link. Which kind to pick, and a style that stays readable at a glance, are in [Mermaid style](#mermaid-style).
- **Footnotes:** `text[^1]` with `[^1]: note`.

### Mermaid style

Draw concepts and flows, not official text. A requirement, a decision's wording or a policy is quoted verbatim with its source; a diagram may sit beside it and never replaces it.

**The kind is your choice.** Pick it by what the note needs to show. The flowchart and the sequence diagram in the example are two good diagrams, not the allowed set, and a table or a list beats any diagram when it says the thing faster.

| The note needs to show | Consider | It fits when |
|---|---|---|
| How things connect or hand over | `flowchart` | the shape of the connections is the point |
| Who calls whom, in order | `sequenceDiagram` | the order of calls between parties is the point |
| Relations and data | `erDiagram`, `classDiagram` | what points at what and how many on each side (ER: records or notes and their properties; class: things with behaviour or inheritance) |
| States | `stateDiagram-v2` | something has a closed set of statuses and only some moves between them are allowed; it is the picture of a `status` property |
| Time | `gantt`, `timeline` | gantt: steps with lengths and an order (`after`); timeline: dated events in a row, with no dependencies |
| Structure | `mindmap`, `block-beta` | mindmap: one topic split into branches; block: parts laid out in the grid they occupy |
| Numbers | `xychart-beta`, `pie` | a few values compared, with the figures also in a table |

Anything else Mermaid draws is allowed when it shows the thing best. Obsidian draws a ```` ```mermaid ```` block with its own renderer, so a newer kind may show an error block in an older app: open the note in reading view before you hand it over ([verify](verify.md)), and judge every diagram there ([What Obsidian draws](#what-obsidian-draws)).

**Rules for every kind**, so one legend explains them all and a reader learns the style once:

- **One palette, one meaning.** One colour per kind of thing at low alpha (`fill:#3b82f633,stroke:#3b82f6`: the fill is the colour with `33` appended, the stroke is solid); anything outside the project's control is dashed (`stroke-dasharray:4 3`). The classes are `person` purple `#a855f7`, `actor` orange `#f97316`, `step` blue `#3b82f6`, `store` green `#22c55e`, `external` and `wait` slate `#64748b` dashed, `gate` amber `#eab308`, `milestone` teal `#14b8a6`, `unverified` red `#ef4444` (fill `11`, dash `2 2`) and `missing` (`fill:none`, dashed); a diagram copies their `classDef` lines from the legend exactly, and under the legend every box takes one ([What Obsidian draws](#what-obsidian-draws)). Use `classDef` where the kind has it (flowchart, state, class); where it has none (ER, gantt) use the kind's own marks, and say so in the legend.
- **One legend note for all kinds, drawn once,** embedded in a collapsed callout under each diagram: `> [!info]- Legend: colours and arrows` then `> ![[Diagram legend]]`. It is a small flowchart that draws each shape in its colour, then each arrow kind between two plain boxes `A` and `B`, in rows of at most 3 (stack the rows with invisible links, `C ~~~ P`), each labelled on the drawing in 1 to 3 words. Like every diagram it has its one-line caption, above the drawing. Under it go at most 2 lines of text: each arrow kind's whole meaning where the label cannot hold it (a dotted arrow is a read or something that arrives later; a thick one is the last resort when the usual path has failed), then what the other kinds add (a sequence diagram's boxes and arrows, a state, an ER line's ends, a gantt bar), and no table. It draws exactly the shapes and arrow kinds the vault's diagrams use, none extra and none missing, so check it again after every redraw. A reader recognises a shape faster than a table describes it, and nobody reads a long legend. Never copy the drawing into another note: the checker flags a copy and names the embed to use. Finished example: `examples/orrin-bay-library/concepts/Diagram legend.md`.
- **Arrow labels in plain words.** A label says what moves, in 1 to 4 words a reader understands without the table below (`desk reads the catalogue`, `van brings the book`). Only a step of the main flow adds its number, with a period, so the order shows (`1. asks`; `6 one per request` reads as a count of six); no label carries an id or a group code (`C3`, `K2-K4`, `M, W`): a reader would have to scroll to the table and back for each one. The table under a chart names each arrow by the same words, so the two still match. A note or a group is named in words too, never by a letter. The overview `0a` is the one exception: its arrows carry the step number alone, and its table carries the words (below).
- **A read runs from what is read to its reader, and its label names the reader:** `S -.->|desk reads new loans| R`, not `R -.->|new loans| S` and not `S -.->|new loans| R`. Without its reader a read label reads backwards, as if the store pushed the loans.
- **The layout follows the data.** A part most arrows touch, usually the store, sits in the middle, not at the edge. Every part that writes it has its write arrow and every reader its read; a chart that shows only reads says that nothing fills the store. Each step sits on the part that does it, never on another part. Read every chart cold before you hand it over ([verify.md](verify.md#cold-read-test)).
- **Every edge is written forward:** `A -.->|label| B`. Never `A <-.- B` or `A <-- "label" --- B`: Obsidian's renderer draws such an edge with no arrowhead, or with the head at the wrong end, and `A <--|label| B` does not parse. Steer the layout with forward edges, the order of declarations and subgraphs. Never with invisible links (`~~~`): each adds a rank the reader cannot see, so boxes sit apart or in an order no drawn arrow explains, and the next edit moves them. Never with `%%{init}%%` spacing below Mermaid's default (`nodeSpacing` and `rankSpacing` 50): it squeezes the chart until labels crowd into the boxes. Fold a long chart into rows instead (below), but only where every part stays drawn once. The legend note is the one exception: it stacks its rows with `~~~`. The checker warns on a reversed edge, on an invisible link outside the legend and on spacing below the default.
- **One flow, one picture.** One flow is never split into frames that draw a part twice; a whole picture beats near square. A part drawn twice (the end of one row repeated at the start of the next, an outside part drawn once on the way in and once on the way out) makes one chart read as two or three, and the reader loses the path between them. Draw each part once with its arrows part to part, and let the chart run past the size band below when the flow needs it. The checker warns on a box text that two boxes of one chart draw in different frames, and anywhere in the overview `0a`; and on a step arrow that runs from one frame to another instead of part to part, which splits the flow the same way.
- **One place, then embed.** A diagram lives in one note: its diagram note, or the note that explains its property. Another note that shows it, the hub included, embeds the heading above it (`![[<diagram note>#<heading>]]`) rather than copying the block, so a change is made once. The checker flags an exact copy of a diagram.
- **One question per diagram.** The title is the question, with its one-line answer under it; the file name is the title without the question mark. A diagram that grows past about a dozen nodes or tables answers two questions: split it.
- **A caption under the title,** one line: what the figure shows, and what its numbers or marks mean. A reader that cannot see the picture uses the caption and the table.
- **A table under it** for what the picture cannot hold: one row per step, state or relation that needs words, keyed by the diagram's own numbers or names, with a source or a link in the detail column.
- **Internal links.** In a flowchart, close with `class A,B,C internal-link`, listing only nodes whose text equals a note's name. Other kinds do not open notes from a node: link them in the table under the diagram.
- **A zoom series,** numbered by what it shows: `0a` for an overview of the whole thing, and `0b`, `0c` for its full chart when it has one (below); `1a`, `1b` for structure (who is involved, where things are kept), `2a`, `2b` for flows, `3a` for relations, `4a` for states, `5a` for time. End a diagram's intro with a link to the next or the wider one. Reuse an arrow's words, and a main-flow step's number, in the zoomed diagram, so a reader follows one thing across notes; the table under the zoomed chart names each arrow by the same words.
- **The overview `0a` draws the main path only,** so a reader sees the one thing every other chart zooms into:
  - **Default spacing,** no `%%{init}%%` spacing and no invisible links. **One picture:** the whole path in one connected chart, never folded into frames that repeat a part to stay inside the band below ([One flow, one picture](#mermaid-style)).
  - **Only the main path:** each part on it once, every arrow forward along it, labelled with its step number alone (`|5.|`). The one arrow that may point back is the last step, when it closes the loop to the outside part the path came in from, the part step 1 starts at or reaches (the answer sent back to the loan network that asked): write it forward (`DESK -->|9.| NET`) and it runs up the chart's side into that box. Never repeat a box to avoid it.
  - **A numbered table under the chart:** one row per step, its words, and the note that zooms into it.
  - **Side arrows go to the zoomed notes:** a part beside the path, a write back, an escalation, a job. Before you drop one from the overview, check that its zoomed note draws it, else add it there; a second table under the overview names, per side arrow, the note that draws it.
  - **Measured and checked:** near square when the whole path fits it; a long path stays one chart past the band below, as long as it fits the hub's width; measured in the app, every arrowhead seen on a screenshot ([verify](verify.md#render-check-with-the-obsidian-cli)).
  - The checker warns on an overview with more than 12 labelled arrows (a path of about nine steps with a fork or two), on an arrow that points back up the path other than the last step's return to the outside part, and on a part drawn twice.
- **What changed in a drawing is in git, never in the note:** no "Redrawn on" line or "What changed" section; the note shows only the current chart.
- **A proposed or replaced diagram says so:** `status: proposed` with a warning callout, or `status: superseded` kept beside its successor "for comparison".
- **Say what a worked-back or assumed value is.** A date or number that is not stored in a property is marked as derived or assumed in the caption and the table; one that is stored is linked, not copied.
- **Near square, tall over wide, and nothing scrolls, unless that splits one flow.** A whole picture beats near square ([One flow, one picture](#mermaid-style)): a flow that cannot fold with every part drawn once stays one chart past the band, taller first. A note is narrow and long, so a wide diagram shrinks until its text is unreadable, or scrolls sideways. Measure the rendered SVG at its natural size:

  | Measure | Aim | Allowed | Reshape when |
  |---|---|---|---|
  | Width / height | 0.8–1.0 | 0.6–1.25 | over 1.25 (too wide) or under 0.6 (a thin strip) |
  | Width | up to 640px | up to 720px | over 720px, about a note's readable width with a sidebar open |
  | Height | up to 640px | up to 720px | over 720px, about one laptop screen |
  | Nodes side by side | 3 | 4 | 5 or more in one rank |

  Start a flowchart with `flowchart TB`, a few nodes per rank. A chain of 4 or more may fold into stacked `subgraph`s of at most 3 nodes, each `direction LR` with a title that names the group (`subgraph S1["The ask"]`). Every arrow ends at the node it means. Link a titled fold (`S1 --> S2`) only when the arrow means the whole group; a step that runs from one node to another stays a node edge (`M -->|2. asks| T`), and the layout changes instead (another direction, no fold, or one column, even past the ratio and the 720px), since Mermaid drops a fold's `direction` once one of its nodes links outside it. Never link an untitled fold (`subgraph S1[" "]`): Mermaid aims the arrow at the fold's middle, so it seems to start or end at whichever node sits there; the checker warns on one. So a chain whose every step is an arrow between parts cannot fold without drawing the part at each fold twice: never fold it, draw it as one column. Use `LR` for the whole chart only when it measures nearer to square than `TB`. Wrap a label over about 28 characters with `<br>`, at most 3 lines. Before folding into rows, try a kind that says what a table cannot: a state diagram for the life of one thing, a sequence diagram for who calls whom in what order, a flowchart with named frames for what belongs together. A path that goes in and comes back out is one column whose last arrow runs up the side to where it came in, not a U of two frames that draws its end twice. A diagram of several questions that stays outside the band after that: split it by question; one flow stays whole. The ratio does not bind a `gantt`, which takes the note's width and a row per bar, nor a `sequenceDiagram`, which takes a column per participant: keep a gantt to a few bars and a sequence to the participants the story needs.

  **One exception: the full chart, as two twins.** When readers need every part and arrow in one place ("show me the whole system"), keep that one chart past the band, bounded:

  - `0b <subject> top to bottom` is the source; `0c <subject> left to right` is the same chart with `flowchart TB` swapped for `flowchart LR`. A tall screen reads one, a wide screen the other.
  - The vault's build writes `0c` from `0b` between two `%%` markers, and its `--check` warns when they differ; an editor edits `0b` only. The build also warns past a box cap (about 30), so the chart cannot grow without limit.
  - Each twin's first line says what it shows, which way it scrolls (the tall twin down, the wide one sideways), and links the overview `0a` for a quick look. Its size, the band and the box cap go in the editors' note, never in the twin ([design.md](design.md#3-short-notes-one-fact-in-one-place)).
  - `0b` sets `cssclasses: [full-chart-tall]` and `0c` sets `cssclasses: [full-chart-wide]`, so each fits the pane in one direction and scrolls the other, instead of shrinking to the note in both ([vault-style.md](vault-style.md#what-it-styles)). Copy-me: `examples/orrin-bay-library/templates/Full chart template.md`.
  - The hub embeds `0a` and links both twins in one line above it. Every other diagram stays in the band, or runs past it as one flow ([One flow, one picture](#mermaid-style)).
  - **A long overview at its natural size:** the hub sets `cssclasses: [natural-charts]`, so the embedded `0a` keeps 16 px box text instead of shrinking to 720 px tall, and the page scrolls down ([vault-style.md](vault-style.md#what-it-styles)).

#### What Obsidian draws

Obsidian 1.15 draws Mermaid with **Pele** (1.13.0 in 1.15.1: `lib/pele.min.js` inside `/Applications/Obsidian.app/Contents/Resources/obsidian.asar`), a Mermaid-compatible renderer with its own layout and its colours from CSS variables, not mermaid.js. A Mermaid CLI or mermaid.live picture is no evidence of what a reader sees: its default theme tints every box lavender and every frame yellow, so a diagram with no `classDef` looks coloured there and plain grey in the app. Render in the app, dark theme and light, and look at the screenshot ([verify](verify.md#render-check-with-the-obsidian-cli)); to keep the user's window untouched, start a second app with its own `--user-data-dir` and `--remote-debugging-port` on a copy of the vault, and screenshot each `.mermaid` element over the debugging port.

Eight faults a reader sees at once, each with its rule:

- **Numbers read in order.** A numbered series (`P0`…`P7`, `G1`…`G4`, steps `1`, `2`) runs down the chart along its arrows, so no arrow path runs from a higher number to a lower one (`P6 → G4 → P5` reads backwards). When the work's real order differs from the numbers, draw the real order: a phase that runs beside another branches off the box both follow, and sits beside it. Renumber only when the order itself is wrong. A vault's diagram check warns on a path from a higher number to a lower one of the same letter.
- **Every box has its arrow.** A box no drawn arrow touches, neither the box nor a frame around it, floats: the layout drops it at the top or under the chart, and the reader cannot tell what it follows. Draw the arrow that says what it follows (`G1 -->|either answer| P7`); an invisible link (`~~~`) places it without saying so, and is the legend's alone. A vault's diagram check warns on a floating box and on `~~~` outside the legend.
- **A milestone is not a step.** A step is work and takes time; a milestone is a point the chart reaches (the doors open, a stop) and is a flag, `M>"Doors open"]:::milestone`. A vault's diagram check warns on a flag without the class and on the class on another shape; choosing which nodes are milestones is the author's.
- **Colours the legend promises, in the app.** Under the legend every box takes a palette class, by `:::class` or a closing `class A,B step` line; a box with none renders in the theme's plain grey, which the legend does not explain. No hex colour of your own and no `style` line: Pele draws the given colour as is, and `#eee` reads near white on the dark theme. A vault's diagram check warns on a box with no palette class, on a `classDef` that differs from the legend's and on a `style` line.
- **Gates drawn one way.** In one chart every gate sits inside its phase's frame, or none does: a gate outside one frame while the others sit inside reads as a different kind of thing. Pele, like Mermaid, drops a frame's `direction LR` once one of its boxes links outside the frame, so a row that ends in its gate turns into a column; a plan of phases and gates draws best as one top-down chain with no frames, each phase into its gate. A vault's diagram check warns on mixed gates, and on a `direction LR` frame no arrow touches: Pele stacks its boxes in a column, while top-down without the line puts them in a row.

- **A step number takes its period.** Write `1. asks`, `S2'. mail`, `1-4. fills` in a label: Pele draws `1. asks` as plain text, quoted (`|"1. asks"|`) or not, and inside a node (`"1. first<br>2. second"`) too, with no list marker; `6\.` shows the backslash. Without the period the number reads as a count. `autonumber` badges in a sequence diagram need nothing. A vault's diagram check warns on an arrow label whose step number, alone or before words, has no period.
- **No figure with a unit in a label.** Pele wraps a label at its spaces to fit the box, so `2 d` can break into `2` over `d`, and `USD 2.29` the same way. A duration, a date, a cost or a size goes in the table under the chart, keyed by the step number; the label keeps the words. One exception: a step's end date on a line of its own (`3. Shelves fitted<br>by 14 Jan`), which is short enough not to wrap.
- **Plain words in a label, not short names.** A label says what a thing does (`loan from another library`, `online catalogue`, `Excel file`, `picture`), never an abbreviation a first-time reader must look up (`ILL + OPAC`); an abbreviation stays only when the glossary explains it, and the caption or table under the chart links that row. A vault's diagram check warns on an all-caps word of 2 to 6 letters in a label that its Glossary lacks, beside a short allow-list (PDF, HTTP, CPU).

`check_vault.py` runs none of these diagram checks: a vault that wants them adds them to its own build script (`tools/`), run before every hand-over, and the render in the app stays the proof.

**Flowchart.** One shape per kind: person a stadium `([ ])`, external a hexagon `{{ }}`, a gate an amber hexagon, a milestone a flag `>"…"]`, a check a rhombus `{ }`, actor (a person or a role on the team) rounded `( )`, store a cylinder `[( )]`, step a box `[ ]`. A `subgraph` per boundary (a team, a machine, a phase); the boundary's label may carry its rule. Edge labels in plain words, the main flow's steps numbered in order (`|1. asks|`, `|2. desk looks|`); a side flow has words only. A solid arrow `-->` is a call, a hand-over or a write, dotted `-.->` a read or something async, thick `==>` a last resort.

**Sequence diagram.** Same palette and meanings:

- **`autonumber`, and one `box rgba(R,G,B,0.2) kind` per node kind,** with the colours of the flowchart's `classDef`s at alpha 0.2.
- **No `;` in a message:** it ends the statement, and Obsidian shows a parse error in place of the diagram (`D->>D: on the shelf: hold it; out: reserve it`); write a comma. A vault's diagram check warns on one.
- **Arrows:** solid `->>` a call, dashed `-->>` a read, a status that updates by itself or a reply that comes later; a self-call (`A->>A`) for a check or decision; `opt` for a step that happens only sometimes, `alt` / `else` for two cases. A write into a store is an arrow to the store's participant, and a hand-over to another part is an arrow to that part, never a self-call. A read's text names its reader (`S-->>R: desk reads the new loan`).
- **The step table is keyed by the automatic number:** `| # | Step | Detail |`, a range such as `2-3` is fine; skip steps that need no words.

**Relations (ER).** One entity per kind of note, its rows the plain properties (a link is a line, not a row). Label each line with the property that holds it, and say in the table which note writes it. Use the crow's-foot ends for how many; the cardinality is a claim about the data, so check it against the notes. Entities keep the app's colours.

**States.** One state per value of the property, written as the property's own words; one arrow per move that is allowed, so a move that is not drawn is not allowed; `[*]` marks where it starts and ends. Colour a state by where the thing is, from the same palette.

**Time (gantt).** Name each bar by its id and words. Use `after` for what the note's `waits_on` says, `done`, `active` and `crit` for state, and `milestone` for a date with no length. A bar that shows a stored date links it in the table; a latest or assumed date says so.

**What Pele draws of a gantt (Obsidian 1.15.1, measured 2026-12-17):** bars with their names beside them, sections as bands, `milestone` as a diamond, `crit` red, `done` grey, `active` outlined, month ticks with `tickInterval 1month` and `axisFormat %d %b`. A `:` inside a bar's name ends the name (`2. Gate: compare` shows as `2. Gate`): write a comma. `excludes weekends` shades every weekend into stripes that bury short bars; leave it out when the dates are given. `todayMarker off` keeps a red line for the day you look from off the chart. Put a milestone's date in its name (`G1 go or no-go, 4 Jan`), since the axis shows only month ticks. A gantt of 15 rows over six months measured 598×427, inside the 720 px limit.

Copy-me templates are `examples/orrin-bay-library/templates/Diagram template.md` (flowchart), `Sequence template.md` and `Full chart template.md` (the full-chart twins); for another kind copy the matching finished diagram and keep the note's shape (title as a question, answer line, caption, diagram, legend, table). Finished diagrams are `examples/orrin-bay-library/diagrams/`: `1a` (flowchart), `2a` (sequence), `3a` (relations), `4a` (states), `5a` (time).

## Credits

Adapted and extended from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-markdown`), MIT License, © 2026 Steph Ango.
