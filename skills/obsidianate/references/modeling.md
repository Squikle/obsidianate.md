# Modeling docs as a vault

How to turn a set of docs into entity notes, properties, relations and views. The example at the end runs through one project.

## Vault root

- An existing `.obsidian/` folder marks the vault root. Use it.
- Otherwise, use the deepest folder that contains every doc to embed. Embeds and links resolve only inside the vault.
- In a code repository, a `docs/` folder is usually a better root than the repo root, which would index source files too. Put the choice in the plan.
- In a git repository, propose adding `.obsidian/workspace*.json` to `.gitignore`. Obsidian rewrites those files on every click.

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
- **Relations:** a list of quoted wikilinks, such as `owners: ["[[Team A]]"]`. Also link the same notes in the body (a callout line is enough). `file.hasLink()` and the graph then see them for certain.
- **Sources:** a `source` property holding a link to the exact section the data came from (`"[[architecture#Billing]]"`).
- **Types:** declare each key's type in `.obsidian/types.json` (see [obsidian-syntax.md](obsidian-syntax.md#property-types)). One key, one type in every note; mixed types make Obsidian show a type-conflict warning.
- **Tags:** one tag per entity type, namespaced: `<project>/<type>`, such as `shop/service`. The base filters on folder and tag, so a stray note in the folder stays out.
- **Free text:** keep it short (one line, such as `main_gap`). Longer prose belongs in the docs and gets embedded.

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

- **H1** equals the file name.
- **The verdict callout** comes first. Its type tracks the state: `success` (fine), `warning` (needs work), `danger` (blocked or broken), `info` (neutral). The title carries the 2–3 key properties so the note reads well without the properties panel.
- **Details** embeds the source section. When an entity's text lives in several docs, embed one section per doc under its own sub-heading.
- **Related** links the other entities and the other sections that mention this one.

## Hub note

The hub is the vault's start page. Put it at the vault root and name it after the project.

1. Frontmatter: `tags`, `aliases`, plus project facts (links to the tracker, the repo, the due date).
2. An `abstract` callout with the verdict or summary in 2–4 lines, with counts.
3. One `##` heading per main view, each followed by `![[Things.base#View name]]`. Put embedded bases directly under headings, not inside callouts; nobody has confirmed that a base inside a collapsed callout renders.
4. A table of the source docs and what each holds, as wikilinks.
5. Links to the remaining views, the canvas and the docs.

A plain base embed (`![[X.base#View]]`) shows the base's own filters. An inline ```` ```base ```` block shows a per-note query, where `this` is the note that holds the block.

## Views

| Reader question | View | Configuration |
|---|---|---|
| What is the overall picture? | Table grouped by the main enum | `groupBy` + `groupOrder`, `summaries: {file.name: Filled}` for counts |
| What is blocked or at risk? | Filtered table | View-level `filters` on the enum |
| Who owns what? | Table grouped by owner | `groupBy: owners`. Whether a list property groups per item or per whole list is unverified; check the render. For a strict per-owner list, use the inline base in each owner note |
| What is the state of the work? | Kanban | `groupBy` a **note** property such as `status`, `groupOrder` lists every column. Dragging edits the property |
| Browse visually | Cards | A few short properties |
| Everything | Wide table | Every property; good for bulk editing |
| What belongs to this team or component? | Inline base in that note | `file.hasLink(this.file)` filter |

Formulas supply icons and orderings (see [bases.md](bases.md#patterns)). Keep 4–7 views per base. Name views by the question they answer, because embeds pick a view by its exact name.

## Optional extras

- **Canvas:** a board with one group per enum value and file cards coloured by state. Worth it when the spatial grouping says something that a table doesn't. See [canvas.md](canvas.md).
- **Width snippet:** [`assets/wide-notes.css`](../assets/wide-notes.css) widens notes and tables. Wide tables are common in converted docs.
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
