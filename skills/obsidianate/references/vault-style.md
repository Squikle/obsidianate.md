# Vault style (optional)

`vault-style.css` is an optional CSS snippet that makes a built vault easier to scan. It is neutral: it names no person, project or folder, and it leaves the theme's backgrounds alone in light and dark mode. It only adds: with the snippet off, every note reads the same. Its one copy is the worked example's: `examples/orrin-bay-library/.obsidian/snippets/vault-style.css`.

## Offer it once

`rebuild.py status <vault>` prints a second line about the style:

| Line | Do |
|---|---|
| `OFFER STYLE: …` | Offer the snippet in the plan gate (step 3), as one row with its own yes or no. Record the answer with `rebuild.py mark <vault> style-on` or `style-off`. |
| `STYLE answered on …` or `STYLE answered off …` | Don't offer it again. Emit the snippet on `on`, leave it out on `off`. |

The answer lives in `<vault>/.obsidianate/vault.json` (`style`, `style_decided`), next to the keep-or-rebuild answer. A user who changes their mind turns the snippet on or off in Obsidian; no rerun asks again.

## Emit it

Two entries in `spec.json`'s `files`. `deep_merge` replaces a list, so `enabledCssSnippets` names every snippet the vault keeps, the width snippet too:

```json
{ "path": ".obsidian/snippets/vault-style.css", "content": "<the text of the example's vault-style.css>" },
{ "path": ".obsidian/appearance.json", "json": { "enabledCssSnippets": ["wide-notes", "vault-style"] }, "merge": true }
```

## What it styles

| Part | How it looks | Selectors and variables |
|---|---|---|
| Tables in notes | a line under every row and between columns; a quiet header on a light panel; a faint row tint on hover | `--table-border-*`, `--table-header-*`, `--table-row-background-hover` on `body` |
| Tables in Bases views | the same lines; each group heading on the panel | `--bases-table-*`, `.bases-group-heading` |
| Tables inside callouts | the same lines (see the note below) | `.callout { --table-border-color; --bases-table-border-color }` |
| Owner and status cells in Bases | slate pills | `.bases-td[data-property$="owner"]`, `[data-property$="status"]` |
| A checked `blocked` checkbox in Bases | its cell filled red, the box red | `.bases-td[data-property$="blocked"]:has(input:checked)` |
| Callouts | `info` and `note` in the accent, `warning` in amber, with no blend | `.callout[data-callout=…] { --callout-color }` |
| H2 headings | the heading colour, with a rule under them | `--h2-color`, `.markdown-rendered h2` |
| Mermaid diagrams | centred in a thin frame, shrunk to fit the note's width and at most 720px tall, never cropped | `.markdown-rendered .mermaid`, `.cm-embed-block > .mermaid`, `--mermaid-*` |

A property name ending in `owner`, `status` or `blocked` gets the look, so the snippet fits any vault that uses those names. People colours or per-value colours belong to the vault's own snippet, not to this one.

**Why some themed tables have no lines:** inside a callout, Obsidian builds the table line colour with `color-mix()` from `--callout-color`. A snippet that sets `--callout-color` as an RGB triple (`126, 156, 216`, the old format) makes that mix invalid, and the lines disappear. Set full colours only (`var(--vs-accent)`, `#1a58ab`), and set the line colour inside `.callout` yourself.

## Contrast

Text colours reach at least 4.5:1 on their ground in both modes (WCAG 2.x), measured against Obsidian's default backgrounds (`#ffffff`, `#1c1c1c`) and each pill's own fill. A vault that changes a colour checks it again before it ships.

## Check it

In the render check ([verify.md](verify.md#without-the-cli)): with the snippet on, a table in a note, one in a callout and one in a Bases view each show a line under every row, in light and dark mode; an owner cell is a pill; every diagram sits centred with no scrollbar at the note's width.
