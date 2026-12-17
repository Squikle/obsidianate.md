# Verifying a vault

Two layers: a static check that runs anywhere, and a render check that needs the Obsidian desktop app.

## Static check

```bash
python3 <skill dir>/scripts/check_vault.py <vault>
```

| Check | Catches |
|---|---|
| Frontmatter | YAML errors, unquoted `[[links]]`, nested objects, bad tags, one key with mixed types across notes |
| Links and embeds | Missing notes, missing headings and block ids, missing base views, ambiguous bare names, `#anchor` links |
| Bases (files and inline blocks) | YAML errors, undefined `formula.x`, `properties` keys without a prefix, ignored sorts, kanban grouped by a formula, duplicate view names, `file.backlinks`, YAML anchors (`&id001`) |
| Tables | Rows whose cell count differs from the header: an unescaped `\|` in a cell, inline code or `[[note\|alias]]` included |
| Ids | Notes with an `id` property only: duplicate ids, a file name that does not start with its id, an id written as plain text instead of a link (`WARN`) |
| Canvas | JSON errors, duplicate ids, edges to missing nodes, file nodes to missing files, literal `\n` |
| Charts | Spacing below Mermaid's default (`nodeSpacing`, `rankSpacing` 50), an invisible link (`~~~`) outside the legend note, a part drawn twice in different frames of one flowchart, a step arrow that runs from one frame to another instead of part to part; in the overview `0a`, more than 12 labelled arrows, an arrow that points back up the numbered path other than the last step's return to the outside part it started at or reached, or a part drawn twice anywhere (`WARN`) |
| Templates | A note type (a note's first tag) in use with no template in `templates/` (or the folder `.obsidian/templates.json` names), a note missing one of its template's headings, a base that lists a type with a template and does not leave the templates folder out (`WARN`); only emitted notes and notes with an `id` count, so a plain doc is left alone |
| Waits (`waits_on`, `held_by`) | A ticked `blocked` that names nothing, a wait chain that comes back on itself, a view that shows what a row waits on but not the blockers' owners, an owner's note that embeds no view of what waits on it (`WARN`) |
| Plain names | A plain name in a property one of whose values is a wikilink: it names the link to write, or says no note has the name (`WARN`). One lowercase word such as `nobody` is a placeholder and passes |
| Cases (a note with an `owner` and a `## Log`) | More than 6 lines above the log; a `what` or first line that names its owner or starts with "ask"; a log line that is not `- YYYY-MM-DD: …`; a `wraps` that names no case or a case of the same owner; a done case outside an `Archive/` folder, an open one inside it. With `--log-base <rev>`, a log line that revision has which was changed, moved or removed (`WARN`) |

- Problems in files that the emitter wrote are `ERROR`s; problems in pre-existing docs are `WARN`s. Use `--all-errors` to treat everything as an error.
- YAML is parsed with PyYAML, then `ruby -ryaml`. If neither exists, the summary reads `yaml: NOT CHECKED`; say so in the hand-over, or install PyYAML (`python3 -m pip install pyyaml`) with the user's yes.
- The check cannot evaluate formulas or confirm rendering. Those need the app.

## Rebuild check

After a rebuild of existing docs ([SKILL.md](../SKILL.md#rebuild)):

```bash
python3 <skill dir>/scripts/rebuild.py check <vault>
```

It compares the notes with the backup in `.obsidianate/originals/`. Text is compared with links read as their words, emphasis and quotes dropped, and spaces and case folded, so a link rewritten from `[x](y.md)` to `[[y|x]]` still matches.

| Line | Means |
|---|---|
| `MISSING <file>:<line> text` | A line of prose, a list item or a code line that no note holds |
| `MISSING <file>:<line> row` | A table row whose cells no note's row holds; a row may gain columns |
| `MISSING <file>:<line> link` | A link target that no note links to and no file is named after |
| `MISSING <file>: no identical copy` | An attachment that is gone or changed |
| `LEFTOVER <file>` | An original left unchanged while the notes also hold its text |

Exit status is 1 while it lists anything; the rebuild is done at `missing: 0, leftover: 0`. Headings are structure and are not compared. A sentence split over two lines is reported as missing; join it or keep it whole.

After `rebuild.py restore <vault>`, the last line must read `restored: N of N identical`.

## Render check with the Obsidian CLI

The `obsidian` command ships with the desktop app and talks to the running instance.

1. **Available?** Run `obsidian help`. On macOS the binary may sit at `/Applications/Obsidian.app/Contents/MacOS/obsidian-cli` without being on `PATH`.
   - "Command line interface is not enabled": ask the user to turn on Settings → General → Advanced → Command line interface.
   - Cannot find Obsidian: ask the user to open the app with the vault.
   - A sandboxed shell may block the CLI's local socket; the message looks the same.
2. **Open the vault:** `open "obsidian://open?path=<url-encoded absolute path of the hub note>"` (macOS; `xdg-open` on Linux, `start ""` on Windows).
3. **Errors:** `obsidian dev:debug on` once, then open each base and the hub note and run `obsidian dev:errors`.
4. **Look:** `obsidian dev:screenshot` prints a PNG path; read the image. Check the hub note, every view of each base (switch views from the menu at the top of the base) and one note of each entity type.
   - **Measure each diagram in the app,** not only in a headless Mermaid: Obsidian draws with its own renderer, and sizes differ (one full chart measured 3745 by 1448 px headless and 5518 by 581 px in Obsidian 1.15.1). Open the note in reading view, scroll it so every block renders, then `obsidian eval code="[...document.querySelectorAll('.mod-active .markdown-preview-view .mermaid > svg')].map(s => s.getAttribute('viewBox')).join(' | ')"`; the last two numbers are the natural width and height. Measure a chart under the CSS of the note that shows it, because Obsidian's renderer packs a capped chart tighter (the overview `0a` lays out at 383 by 1084 in a hub that lifts the cap, 358 by 988 in its own note under the 720 px cap). Close the shell's stdin (`</dev/null`) when you call the CLI in a loop, or it reads the loop's input.
   - **Screenshot each new or changed diagram and look at its arrowheads:** a measure finds a size, not a missing head or one at the wrong end.
   - **Count the heads against the arrows:** every arrow in the block has its head on the screenshot, at the right end; for the overview `0a`, each numbered step's.
   - **Another session may drive the same window:** the app is one instance, so a screenshot can show another agent's note. Render a probe in a folder of its own (`_probe/`), open it in a tab of its own, screenshot, then close the tab and delete the folder; or measure without a note through the preview renderer, off screen.
   - **A full chart is readable, not only unclipped:** check it in a pane about 900 px wide (a 14-inch laptop with both sidebars open). The tall twin fills the pane's width and scrolls only down; the wide twin fills the frame's height and scrolls only sideways; box text is never under 10 px (the SVG's rendered width over its `viewBox` width, times 16). Smaller text, or a chart squeezed in both directions, means the note lacks `cssclasses: [full-chart-tall]` or `[full-chart-wide]`, or the snippet is off.
5. **DOM, when a view looks empty:** `obsidian dev:dom selector="<css selector>" text` prints the text of the matching elements.

The CLI exits with status 0 even when a command fails, so read its output. Run `obsidian help` for current commands; they change between releases. Docs: <https://help.obsidian.md/cli>.

## Without the CLI

Ask the user to open the hub note and report what they see, with a short checklist:

- Each Mermaid block draws a figure, not a red error block; a kind newer than the app's Mermaid fails here, so open every diagram note in reading view.
- Each embedded base shows rows, not "No results" or a YAML error.
- The kanban columns appear in `groupOrder` order, and dragging a card changes the note's property.
- The section embeds in entity notes show the source text, not an error.
- The width snippet is on: Settings → Appearance → CSS snippets → reload, then enable `wide-notes`. "Readable line length" must stay on for the width to apply.
- On a style `on`, `vault-style` is enabled too, and a table in a note, in a callout and in a Bases view each show a line under every row, in light and dark mode ([vault-style.md](vault-style.md#check-it)).

List every unchecked item as unverified in the hand-over.

## Navigation test

A vault is only efficient if a small model finds things in it. After the static and render checks:

1. Write five questions a real reader asks: a status, a decision and its reason, an owner's open work, a number with its source, "what changed lately".
2. Give each to a small model (Haiku-class) with only the vault and its `AGENTS.md`. When no small model is available, trace the path by hand.
3. Record the notes it opened. **Pass:** the answer came from the README router and at most two more notes, with the right note cited. **Fail:** it listed folders, grepped, or opened a long note to find out whether it was the right one.
4. Fix each failure at its cause: a router row, a missing `what` line, an index per folder, a glossary line for the reader's word, a note over its size budget. Rerun the failed question.

Report the test in the hand-over as passed, failed or not run. See [design.md](design.md).

## Cold-read test

A diagram can render, fit and still say the wrong thing. This test is a must for every diagram before the hand-over: the overview, the full chart, every zoom, and each chart in a question or a scenario note, changed or not. Read each one as someone who has not read the design, from its boxes, arrows and labels alone, without the table under it.

1. Write what that reader concludes, in 2 or 3 plain sentences: who writes what, who reads what, and what starts or wakes what.
2. Compare it with the notes that explain the design. Each difference is a fault at one arrow or box.
3. Check these faults on every chart:
   - a part most arrows touch, usually the store, pushed to the edge instead of the middle;
   - writes left out, so the chart shows only reads and nothing seems to fill the store;
   - a label that reads backwards: a read drawn from its reader to what it reads, or a read label without its reader;
   - a part shown doing another part's job, such as a self-call for a write or a hand-over;
   - a part drawn twice, so one flow reads as two or three charts;
   - a label that needs the table: an id or a group code (`C3`, `K2-K4`) instead of words;
   - reader text about how the chart was made: sizes, the band, what changed ([design.md](design.md#3-short-notes-one-fact-in-one-place)).
4. Redraw each chart that fails, by the layout rules ([obsidian-syntax.md](obsidian-syntax.md#mermaid-style)), then read it cold again, and check the legend still draws exactly the kinds the charts use.

Hand the test over as a table, one row per chart:

| Chart | What a cold reader concludes | Matches the design | Each mismatch, by arrow |
|---|---|---|---|
| `1a Which way does a book request travel` | a visitor asks the desk; the desk looks on the shelves; its slip joins the pick list, which the stacks fill, and the book goes boxed on the van to the hold shelf | yes | none |
| a chart of the catalogue and its scanners | the catalogue reads the scanners; nothing writes the catalogue | no | `new loans`: a read drawn from its reader, with no reader named; the scanners' write to the catalogue is missing |

A fresh reviewer repeats the test on the head commit, without the author's table, and compares the two.

## Common render failures

| Symptom | Cause |
|---|---|
| Base shows a YAML error | Quoting; see [bases.md](bases.md#yaml-traps) |
| Base shows no rows | Filter folder or tag differs from the notes; a property name typo; a view filter compares against a value spelled differently |
| Column header shows the raw key | `properties:` key without the `note.` prefix |
| Sort has no effect | Lowercase `asc`, or `sort` written as a string |
| A section embed shows an error | The embed heading differs from the source heading, or the source heading changed |
| A full chart is tiny and cannot be zoomed | The snippet shrinks every diagram to the note's width and 720px of height; give the tall twin `cssclasses: [full-chart-tall]` and the wide one `cssclasses: [full-chart-wide]` |
| An arrow has no head, or its head at the wrong end; or a red error block | The edge was written reversed (`A <-.- B`, `A <-- "x" --- B`); Obsidian's renderer draws no head or puts it at the wrong end, and `A <--\|x\| B` does not parse. Write every edge forward ([obsidian-syntax.md](obsidian-syntax.md#mermaid-style)) |
| Kanban cards don't move | Grouped by a formula or a `file.*` property |
| Counts go stale | `file.backlinks` in a formula |
| A link shows as plain text in properties | Unquoted `[[...]]` in YAML |
| Sort order changed after the user worked in the app | A column-header click wrote sort entries into the `.base` file; read `git diff` on `.base` files before committing |
| An edit to a `.base` or `.obsidian/*.json` file is gone | The app had it open and wrote its own copy back; close that view or the graph, then edit again |
| Graph settings the user changed are missing from `git status` | The app had not saved yet (it writes a few seconds later), or only `scale`/`close` changed and a clean filter drops them |
| Loose `.base` nodes beside the graph | "Existing files only" is off; exclude the bases folder in the graph filter or in Excluded files |
| A value is missing from a property's suggestions | Suggestions come from values already used for that key; use a checkbox for two states, or set the value once by hand |
| Quotes vanish from frontmatter after an edit in the app | The app rewrites YAML (`"open"` becomes `open`); harmless, but a generator that rewrites frontmatter flips it back. A Linter plugin does the same on every save and fights the generator |
| A kanban view's cards cannot be dragged | It groups by a formula, which makes it read-only; intended for a derived state, otherwise group by a note property |
| A table row spills into extra columns | An unescaped `\|` in a cell, often a `[[note\|alias]]` link or inline code |
| A lookup formula (`asFile().properties`) shows an old value | The linked note changed, not the row; reopen the base |
| A base shows `*id001` where a filter or column list should be | It was dumped with YAML anchors; see [bases.md](bases.md#yaml-traps) |
| A per-note view (`#This note`) shows no rows | The view's `contains(this)` compares a property the notes spell differently, or the base was opened on its own, where `this` is the base file |
