# Vault style (optional)

`vault-style.css` is an optional CSS snippet that makes a built vault easier to scan, in light and dark mode. It is generic: it names no property, note or folder, so it works dropped into any vault with nothing else. Its one copy is the worked example's: `examples/orrin-bay-library/.obsidian/snippets/vault-style.css`. Its colours are OpenCode's theme ([`opencode.json`](https://github.com/sst/opencode/blob/dev/packages/tui/src/theme/assets/opencode.json)): an orange accent, purple headings and green code, on a white ground in light mode and a near-black one in dark mode.

## Offer it once

`rebuild.py status <vault>` prints a second line about the style:

| Line | Do |
|---|---|
| `OFFER STYLE: …` | Offer the snippet in the plan gate (step 3), as one row with its own yes or no. Record the answer with `rebuild.py mark <vault> style-on` or `style-off`. |
| `STYLE answered on …` or `STYLE answered off …` | Don't offer it again. Emit the snippet on `on`, leave it out on `off`. |

The answer lives in `<vault>/.obsidianate/vault.json` (`style`, `style_decided`), next to the keep-or-rebuild answer. A user who changes their mind turns the snippet on or off in Obsidian; no rerun asks again.

## Emit it

Two entries in `spec.json`'s `files`: the snippet's text, and the setting that turns it on. `deep_merge` replaces a list, so `enabledCssSnippets` names every snippet the vault keeps, the width snippet and a vault's own snippet too:

```json
{ "path": ".obsidian/snippets/vault-style.css", "content": "<the text of the example's vault-style.css>" },
{ "path": ".obsidian/appearance.json", "json": { "enabledCssSnippets": ["wide-notes", "vault-style"] }, "merge": true }
```

## A note a reader scans

The snippet is made for a note laid out scannable first ([design.md](design.md#3-short-notes-one-fact-in-one-place)); the layout reads as well with it off. Top to bottom:

1. The H1, then a `Core mental model` callout only when the note's questions come back to one root constraint: one or two blunt sentences.
2. The summary: a table, one row per item with its state, its owner and its link, or a diagram with its caption.
3. The details, lower or folded in a collapsed callout (`> [!info]- Details`, the `-` folds it). Every fact stays; only its place changes.

```markdown
# Reading room status

> [!important] Core mental model
> Nothing in the reading room moves until the children's corner has its place: the shelving order and the fitting both wait on that decision.

| Item | State | Owner |
|---|---|---|
| [[D-02 Where the children's corner goes\|D-02 Where the children's corner goes]] | open | [[Mira Thorne]] |
| [[T-04 Order the shelving\|T-04 Order the shelving]] | waits on D-02 | [[Joss Alder]] |
| [[T-03 Fit the shelving in the reading room\|T-03 Fit the shelving]] | waits on T-04 | [[Joss Alder]] |

> [!info]- Details
> The quotes, the dates and the evidence for each row.
```

The snippet draws the callout as a framed panel tinted by kind and the table with a hairline under every row, so the summary stands apart from the details; a folded callout shows its title only until it is opened.

## What it styles

| Part | How it looks | Selectors and variables |
|---|---|---|
| Palette and accent | each mode's own ground, text and accent, set through Obsidian's own variables, so the whole app takes them | `--background-*`, `--text-*`, `--interactive-accent`, `--accent-h`, `--accent-s`, `--accent-l` |
| The app frame | the ribbon, side panes and the tab, title and status bars on the frame colour, a clear step off the note (a soft grey in light mode, darker than the note in dark mode), opaque even with translucency on | `--titlebar-background`, `--tab-container-background`, `--ribbon-background`, `body.is-translucent` |
| The note's edge | the note sits a little above the frame: a faint highlight on its edge and a soft shadow on the frame at its sides and foot, none on the tab bar; it takes no clicks | `.workspace-split.mod-root::after` |
| Links | the link colour, never the text's, with a soft underline in that colour; an unresolved link dimmer, its underline dotted | `--link-*`, `.internal-link`, `.external-link` |
| Headings and lead-ins | H1 to H4 and a paragraph's opening bold words in the heading colour; the inline title in the text colour | `--h1-color` to `--h4-color`, `.el-p > p > strong:first-child` |
| Callouts | a framed panel tinted by kind, its colour on the left edge | `.callout[data-callout=…] { --callout-color }` |
| Tables in notes and in Bases views | a hairline under every row, no column lines, a quiet header; each Bases group heading on a band | `--table-*`, `--bases-table-*`, `.bases-group-heading` |
| Tables inside callouts | the same lines (see the note below) | `.callout { --table-border-color; --bases-table-border-color }` |
| Pills | tags and every list property's values: small, with 4px corners and room on both sides, the × on the pill's line; a value pill is slate, a link pill the link colour | `--tag-*`, `--pill-*`, `--vs-pill` |
| Checkboxes | the accent box with a tick that reads on it | `--checkbox-*` |
| Mermaid diagrams | centred in a thin frame, shrunk to fit the note's width and at most 720px tall, never cropped; an italic line right under one is its caption | `.markdown-rendered .mermaid`, `.cm-embed-block > .mermaid`, `--mermaid-*` |
| The diagram legend | no rule of its own: its drawing takes the palette's colours, and it holds the drawing plus at most 2 lines of text, never a table ([obsidian-syntax.md](obsidian-syntax.md#mermaid-style)) | none |
| A full chart | the note uses the pane's full width and its diagram sits in a frame one screen tall. `cssclasses: [full-chart-tall]`: the diagram fits the width and scrolls down. `cssclasses: [full-chart-wide]`: it fits the frame's height and scrolls sideways. Neither grows past its natural size or shrinks below 10 px box text; at that floor it scrolls both ways | `.full-chart-tall`, `.full-chart-wide`, `--full-chart-*` |

The palette is one block of `--vs-*` tokens per mode, `body:where(.theme-light)` and `body:where(.theme-dark)`, one colour per job:

| Tokens | Job |
|---|---|
| `--vs-page`, `--vs-side`, `--vs-panel` | the note's ground; the frame; code |
| `--vs-edge`, `--vs-lift` | the highlight on the note's edge; the shadow it casts on the frame |
| `--vs-header`, `--vs-band` | table headers; Bases group headings |
| `--vs-info-bg`, `--vs-warn-bg`, `--vs-good-bg`, `--vs-bad-bg` | callout grounds, by kind |
| `--vs-line`, `--vs-line-strong` | row hairlines; header and frame lines |
| `--vs-text`, `--vs-muted`, `--vs-faint` | body text; secondary text; placeholders |
| `--vs-accent`, `--vs-accent-fill`, `--vs-on-accent` | links; buttons and checkboxes; text and ticks on them |
| `--vs-head` | headings, lead-ins, info callouts |
| `--vs-green`, `--vs-warn`, `--vs-red` | code and tips; warnings; dangers |
| `--vs-slate`, `--vs-cat-1`, `--vs-cat-2`, `--vs-cat-3` | pill colours: slate is the default, the others are for a vault's own snippet |
| `--vs-red-box`, `--vs-on-red` | a vault's own alert box, such as a ticked "blocked" checkbox, and its tick |
| `--vs-fill` | how much of a pill's colour goes into its fill, mixed into the page |

**Why a full chart needs its own class.** The Mermaid rule shrinks every diagram to the note's width and 720px of height, which suits a chart inside the size band ([obsidian-syntax.md](obsidian-syntax.md#mermaid-style)). A full chart is over the band on purpose, and Obsidian cannot zoom a diagram inside a note, so shrunk it is unreadable: a 1204 by 2752 px chart showed 315 px wide. Natural size is no answer either: on a 14-inch laptop with both sidebars open the note is about 900 px wide, and 1204 px overflowed it. So each class fits the chart in one direction and scrolls the other: a tall chart fits the width (1204 by 2752 px showed 756 by 1728, box text 10 px, in an 868 px pane), and a wide chart fits the frame's height. The floor, `--full-chart-min-scale` (10 / 16: Mermaid draws its box text at 16 px), reads the SVG's own `width` and `height` attributes through `attr()`, which Obsidian 1.15.1 (Chromium 150) supports; an older app skips that line and fits without a floor. Every other diagram keeps the shrinking rule. The rule overrides the inline `max-width: 100%` Obsidian writes on the SVG, so it needs `!important` there. A reader who wants to zoom any diagram installs a zoom plugin ([modeling.md](modeling.md#hub-note), the hub's last line).

## A vault's own style

A vault that wants more, such as one colour per person or per value, adds its own snippet on top. That snippet names the vault's own properties and notes, so it never goes into `vault-style.css`.

- **Where:** `.obsidian/snippets/<name>.css`, beside `vault-style.css`.
- **Load order:** Obsidian loads the enabled snippets in file-name order, not in the order of `enabledCssSnippets`, so a vault's own file can load before `vault-style.css`. That never matters: the token blocks carry no weight (`:where`), and pills read `--vs-pill`, which `vault-style.css` never sets.
- **What it may override:** any token, on `body.theme-light` or `body.theme-dark`; mostly the accent (`--vs-accent`, `--vs-accent-fill`), the pill colours (`--vs-slate`, `--vs-cat-1` to `--vs-cat-3`) and the line colour (`--vs-line`). A changed colour gets its contrast checked again (below).
- **One property's pills:** set `--vs-pill` on that property, in a note's properties (`.metadata-property[data-property-key="<key>"]`) and in a Bases column (`.bases-td[data-property="note.<key>"]`). Every pill inside takes that colour, for its text and its fill.
- **One note's link pills:** match the link's target, `data-href` (the note's path without `.md`): `.multi-select-pill:has(> [data-href="<path>"])` for a pill in a list property, `.internal-link[data-href="<path>"]` for a single link. `^=` matches every note whose path starts that way.
- **Turn it on:** add its name to `enabledCssSnippets` in `.obsidian/appearance.json`, after `vault-style` (`["wide-notes", "vault-style", "<name>"]`), or switch it on in Settings → Appearance → CSS snippets.

**Example:** a vault whose notes have a `priority` list property makes its pills red, and makes every pill that links to the note `Projects/Garden plan` green. Its `.obsidian/snippets/my-vault.css`, turned on as above:

```css
/* Every pill of the priority property, in a note's properties and in a Bases column, is red. */
:is(.metadata-property[data-property-key="priority"], .bases-td[data-property="note.priority"]) {
  --vs-pill: var(--vs-red);
}

/* A pill that links to the note Garden plan is green, wherever it appears. */
.multi-select-pill:has(> [data-href="Projects/Garden plan"]) {
  --vs-pill: var(--vs-green);
}
```

## Why some themed tables have no lines

Inside a callout, Obsidian builds the table line colour with `color-mix()` from `--callout-color`. A snippet that sets `--callout-color` as an RGB triple (`126, 156, 216`, the old format) makes that mix invalid, and the lines disappear. Set full colours only (`var(--vs-accent)`, `#1a58ab`), and set the line colour inside `.callout` yourself.

## Contrast

Every text colour reaches at least 4.5:1 on its ground in both modes (WCAG 2.x): body text on the page and the panel, headings, links, code, each callout's title on its tint, each pill on its own fill, and the tick on a ticked box. The lowest pair is 4.80:1, the purple headings on the light panel. A vault that changes a colour checks it again before it ships.

## Check it

In the render check ([verify.md](verify.md#without-the-cli)), with the snippet on, in light and dark mode: a table in a note, one in a callout and one in a Bases view each show a line under every row and no column lines; a list property's pills keep their × on the pill's line; a ticked checkbox's tick reads plainly; links stand out from body text; every diagram sits centred with no scrollbar at the note's width; a folded callout shows its title only and opens to every line it holds.
