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
- **Mermaid:** a ```` ```mermaid ```` block renders. Add `class NodeName internal-link;` to make a node a link.
- **Footnotes:** `text[^1]` with `[^1]: note`.

## Credits

Adapted and extended from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-markdown`), MIT License, © 2026 Steph Ango.
