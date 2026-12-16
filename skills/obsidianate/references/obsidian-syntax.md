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

Anything else Mermaid draws is allowed when it shows the thing best. Obsidian ships its own Mermaid, so a newer kind may show an error block in an older app: open the note in reading view before you hand it over ([verify](verify.md)).

**Rules for every kind**, so one legend explains them all and a reader learns the style once:

- **One palette, one meaning.** One colour per kind of thing at low alpha (`fill:#3b82f633,stroke:#3b82f6`: the fill is the colour with `33` appended, the stroke is solid); anything outside the project's control is dashed (`stroke-dasharray:4 3`). Use `classDef` where the kind has it (flowchart, state, class); where it has none (ER, gantt) use the kind's own marks, and say so in the legend.
- **One legend note for all kinds,** embedded in a collapsed callout under each diagram: `> [!info]- Legend: colours and arrows` then `> ![[Diagram legend]]`.
- **One question per diagram.** The title is the question, with its one-line answer under it; the file name is the title without the question mark. A diagram that grows past about a dozen nodes or tables answers two questions: split it.
- **A caption under the title,** one line: what the figure shows, and what its numbers or marks mean. A reader that cannot see the picture uses the caption and the table.
- **A table under it** for what the picture cannot hold: one row per step, state or relation that needs words, keyed by the diagram's own numbers or names, with a source or a link in the detail column.
- **Internal links.** In a flowchart, close with `class A,B,C internal-link`, listing only nodes whose text equals a note's name. Other kinds do not open notes from a node: link them in the table under the diagram.
- **A zoom series,** numbered by what it shows: `1a`, `1b` for structure (who is involved, where things are kept), `2a`, `2b` for flows, `3a` for relations, `4a` for states, `5a` for time. End a diagram's intro with a link to the next or the wider one. Reuse an arrow's number or name in the zoomed diagram, so a reader follows one thing across notes.
- **A redraw says what changed:** end the note with the one to three differences from the drawing it replaces, so no one has to compare the two by eye.
- **A proposed or replaced diagram says so:** `status: proposed` with a warning callout, or `status: superseded` kept beside its successor "for comparison".
- **Say what a worked-back or assumed value is.** A date or number that is not stored in a property is marked as derived or assumed in the caption and the table; one that is stored is linked, not copied.
- **Near square, tall over wide, and nothing scrolls.** A note is narrow and long, so a wide diagram shrinks until its text is unreadable, or scrolls sideways. Measure the rendered SVG at its natural size:

  | Measure | Aim | Allowed | Reshape when |
  |---|---|---|---|
  | Width / height | 0.8–1.0 | 0.6–1.25 | over 1.25 (too wide) or under 0.6 (a thin strip) |
  | Width | up to 640px | up to 720px | over 720px, about a note's readable width with a sidebar open |
  | Height | up to 640px | up to 720px | over 720px, about one laptop screen |
  | Nodes side by side | 3 | 4 | 5 or more in one rank |

  Start a flowchart with `flowchart TB`, a few nodes per rank. Fold a chain of 4 or more into `subgraph`s of at most 3 nodes, each `direction LR`, stacked one under another; link the subgraphs to each other (`s1 --> s2`), not their nodes, since Mermaid drops a subgraph's `direction` once one of its nodes links outside it. A fold is layout, not a boundary: give it no title and no frame (`subgraph S1[" "]`, then `style S1 fill:none,stroke:none`). Use `LR` for the whole chart only when it measures nearer to square than `TB`. Wrap a label over about 28 characters with `<br>`, at most 3 lines. A diagram that stays outside the band after that answers two questions: split it. The ratio does not bind a `gantt`, which takes the note's width and a row per bar, nor a `sequenceDiagram`, which takes a column per participant: keep a gantt to a few bars and a sequence to the participants the story needs.

**Flowchart.** One shape per kind: person a stadium `([ ])`, external a hexagon `{{ }}`, actor (a person or a role on the team) rounded `( )`, store a cylinder `[( )]`, step a box `[ ]`. A `subgraph` per boundary (a team, a machine, a phase); the boundary's label may carry its rule. Numbered edge labels per flow: `|1 ask|`, `|2 check|` for the main flow, a letter prefix for each side flow (`L1`, `C1`), one letter per flow. A solid arrow `-->` is a call or hand-over, dotted `-.->` a read or something async, thick `==>` a last resort.

**Sequence diagram.** Same palette and meanings:

- **`autonumber`, and one `box rgba(R,G,B,0.2) kind` per node kind,** with the colours of the flowchart's `classDef`s at alpha 0.2.
- **Arrows:** solid `->>` a call, dashed `-->>` a read, a status that updates by itself or a reply that comes later; a self-call (`A->>A`) for a check or decision; `opt` for a step that happens only sometimes, `alt` / `else` for two cases.
- **The step table is keyed by the automatic number:** `| # | Step | Detail |`, a range such as `2-3` is fine; skip steps that need no words.

**Relations (ER).** One entity per kind of note, its rows the plain properties (a link is a line, not a row). Label each line with the property that holds it, and say in the table which note writes it. Use the crow's-foot ends for how many; the cardinality is a claim about the data, so check it against the notes. Entities keep the app's colours.

**States.** One state per value of the property, written as the property's own words; one arrow per move that is allowed, so a move that is not drawn is not allowed; `[*]` marks where it starts and ends. Colour a state by where the thing is, from the same palette.

**Time (gantt).** Name each bar by its id and words. Use `after` for what the note's `waits_on` says, `done`, `active` and `crit` for state, and `milestone` for a date with no length. A bar that shows a stored date links it in the table; a latest or assumed date says so.

Copy-me templates are `examples/orrin-bay-library/templates/Diagram template.md` (flowchart) and `Sequence template.md`; for another kind copy the matching finished diagram and keep the note's shape (title as a question, answer line, caption, diagram, legend, table). Finished diagrams are `examples/orrin-bay-library/diagrams/`: `1a` (flowchart), `2a` (sequence), `3a` (relations), `4a` (states), `5a` (time).

## Credits

Adapted and extended from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-markdown`), MIT License, © 2026 Steph Ango.
