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
- **Mermaid:** a ```` ```mermaid ```` block renders. Add `class NodeName internal-link;` to make a node a link. A style that stays readable at a glance is in [Mermaid style](#mermaid-style).
- **Footnotes:** `text[^1]` with `[^1]: note`.

### Mermaid style

Draw concepts and flows, not official text. A requirement, a decision's wording or a policy is quoted verbatim with its source; a diagram may sit beside it and never replaces it.

Use one style for every diagram in a vault, so a legend explains them all and a reader learns it once.

- **One `classDef` per node kind,** one colour per kind at low alpha (`fill:#3b82f633,stroke:#3b82f6`: the fill is the colour with `33` appended, the stroke is solid). Anything outside the project's control gets a dashed stroke (`stroke-dasharray:4 3`).
- **One shape per kind:** person a stadium `([ ])`, external a hexagon `{{ }}`, actor (a person or a role on the team) rounded `( )`, store a cylinder `[( )]`, step or code a box `[ ]`.
- **A `subgraph` per boundary** (a team, a machine, a phase).
- **Numbered edge labels per flow:** `|1 ask|`, `|2 check|` for the main flow; a letter prefix for each side flow (`L1`, `C1`), one letter per flow.
- **Arrow means something:** solid `-->` a call or hand-over, dotted `-.->` a read or something async, thick `==>` a last resort.
- **Close with** `class A,B,C internal-link`, listing only nodes whose text equals a note's name, so each one opens its note.
- **Put the legend in one note** and embed it in a collapsed callout under each diagram: `> [!info]- Legend: colours and arrows` then `> ![[Diagram legend]]`.

**Sequence diagrams.** Pick a `sequenceDiagram` when the order of calls between parties is the point, and a `flowchart` when the shape of the connections is. A sequence diagram follows the same palette and meanings:

- **`autonumber`, and one `box rgba(R,G,B,0.2) kind` per node kind,** with the colours of the flowchart's `classDef`s at alpha 0.2.
- **Arrows:** solid `->>` a call, dashed `-->>` a read, a status that updates by itself or a reply that comes later; a self-call (`A->>A`) for a check or decision; `opt` for a step that happens only sometimes, `alt` / `else` for two cases.
- **A step table under it, keyed by the automatic number:** `| # | Step | Detail |`, one row per step that needs words (a range such as `2-3` is fine), with links to the notes it names. Skip steps that need no words.
- **A zoom series:** number the notes `1a`, `1b` for structure (who is involved, where things are kept) and `2a`, `2b` for flows, and end a diagram's intro with a link to the next one.
- **Each title is a question with its one-line answer under it.** The file name is the title without the question mark.
- **A proposed or replaced diagram says so:** `status: proposed` with a warning callout, or `status: superseded` kept beside its successor "for comparison".

Copy-me templates are `examples/orrin-bay-library/templates/Diagram template.md` (flowchart) and `Sequence template.md`. Finished diagrams are `examples/orrin-bay-library/diagrams/1a …` (flowchart) and `2a …` (sequence).

## Credits

Adapted and extended from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-markdown`), MIT License, © 2026 Steph Ango.
