# Bases

A `.base` file is YAML that defines a query over notes: which notes to include, computed columns, and views. It stores no data. Bases is a core plugin (Settings → Core plugins → Bases); the kanban view needs Obsidian 1.14 or later. Full docs: <https://help.obsidian.md/bases/syntax>.

## Schema

```yaml
filters:                      # applies to every view
  and:
    - file.inFolder("services")
    - file.hasTag("shop/service")
formulas:                     # computed, read-only columns
  icon: 'if(status == "Blocked", "⛔", if(status == "Ready", "✅", "⏳"))'
  rank: 'if(status == "Blocked", 1, if(status == "In progress", 2, 3))'
properties:                   # column labels; note properties need the note. prefix
  note.status:
    displayName: "Status"
  formula.icon:
    displayName: "State"
summaries:                    # optional custom summaries
  avg_tier: 'values.mean().round(1)'
views:
  - type: table               # table | cards | list | kanban | map
    name: "By status"         # embeds select views by this exact name
    groupBy:
      property: status
      direction: ASC
    groupOrder: [Blocked, In progress, Ready]
    sort:
      - property: formula.rank
        direction: ASC        # uppercase ASC or DESC, or the entry is ignored
    filters:                  # this view only
      and:
        - 'status != "Done"'
    order:                    # shown columns, in order
      - file.name
      - formula.icon
      - owners
    summaries:
      file.name: Filled       # count of rows per group
    limit: 50
```

- **Filters** are a string or a map with exactly one of `and`, `or`, `not`; they nest. Operators: `== != > < >= <= && || !`.
- **Property names:** `status` or `note.status` (frontmatter), `file.name`, `file.path`, `file.folder`, `file.mtime`, `file.tags`, `file.links` (file metadata), `formula.icon` (formulas). In the top-level `properties:` map, always write the `note.` prefix; a bare key is ignored.
- **Links stay links only as Link values.** A property value is a link only when it is one wikilink
  ([obsidian-syntax.md](obsidian-syntax.md#properties)). A formula that joins links into a string makes text of them too:
  `"🔧 " + list(owners).join(", ")` shows names, not links. Map each one to a link instead:
  `list(owners).map(value.asFile().asLink("🔧 " + value.asFile().basename))`, or `link(path, "label")` for one.
- **`this`:** in a `.base` file opened on its own, the base file. In an embed or an inline ```` ```base ```` block, the note that holds it. In the sidebar, the active note.

## Functions you will use

| Function | Use |
|---|---|
| `if(cond, a, b)` | Icons, labels, sort ranks |
| `file.inFolder("x")`, `file.hasTag("t")`, `file.hasProperty("p")` | Scope |
| `file.hasLink(this.file)` | "Notes that link to this note" in an embedded or inline base; links held only in properties count |
| `list(p).contains(x)`, `.length`, `.join(", ")`, `.map(...)`, `.filter(...)` | List properties (`value` and `index` inside `map` and `filter`) |
| `p.contains("x")`, `.lower()`, `.startsWith()`, `.isEmpty()` | Strings |
| `date(p)`, `today()`, `now()`, `(date(due) - today()).days` | Dates. Subtracting dates gives a Duration; read `.days` before rounding |
| `link(path, text)`, `file.asLink()`, `icon("lucide-name")` | Rendering |
| `number(x)`, `.round(n)`, `.toFixed(n)` | Numbers |

Guard optional properties: `if(due, (date(due) - today()).days, "")`. Complete list: <https://help.obsidian.md/bases/functions>.

## Patterns

**Icon column from an enum:**

```yaml
formulas:
  state: 'if(status == "Blocked", "⛔ Blocked", if(status == "At risk", "⚠️ At risk", "✅ OK"))'
```

**Custom sort order** (a text property sorts A→Z otherwise):

```yaml
formulas:
  rank: 'if(severity == "high", 1, if(severity == "medium", 2, 3))'
views:
  - type: table
    name: "By severity"
    sort:
      - property: formula.rank
        direction: ASC
```

Icon-prefixed text sorts by code point, not by meaning: ⚠️ `U+26A0` < ⛔ `U+26D4` < ✅ `U+2705`, so neither direction gives OK, warning, blocked. A rank formula fixes only the view's saved sort. A column-header click in the app sorts by the column's text and writes its sort entries to the top of the view's `sort` list, ahead of the rank. When readers sort by clicking headers, pick icons whose code points run in severity order, such as 🟩 `U+1F7E9`, 🟧 `U+1F7E7`, 🟥 `U+1F7E5`.

**Hide closed items, list them apart:**

```yaml
views:
  - type: table
    name: "Open risks"
    filters:
      and:
        - "!accepted"
  - type: table
    name: "Accepted risks"
    filters:
      and:
        - accepted
```

**Priority view across two folders:** numbers sort correctly, unlike icon text.

```yaml
filters:
  or:
    - file.inFolder("risks")
    - file.inFolder("decisions")
formulas:
  reach: 'list(services).length'
  holds: 'if(file.inFolder("decisions") && blocks_release && !taken, list(services).length, 0)'
views:
  - type: table
    name: "What to act on first"
    filters:
      or:
        - and: ['file.inFolder("risks")', '!accepted']
        - and: ['file.inFolder("decisions")', '!taken']
    order: [file.name, formula.holds, formula.reach, owners]
    sort:
      - property: formula.holds
        direction: DESC
      - property: formula.reach
        direction: DESC
```

**Unblocks N, and reaches N.** Two numbers rank what to close first, and they differ. *Reaches* counts every item that waits on this one; *unblocks* counts only those whose last open wait is this one, so closing it frees them. Name the columns in the reader's words, sort by unblocks, then reaches, descending, and say in the view note how each is counted. `unblocks` is the idea of `frees` below, counted over `blocks`; `reaches` is the plain length:

```yaml
formulas:
  reaches: 'if(!done, list(blocks).length, 0)'
  unblocks: 'if(!done, list(blocks).filter(list(value.asFile().properties.blocked_by).filter(!value.asFile().properties.done).length == 1).length, 0)'
properties:
  formula.unblocks:
    displayName: "Unblocked when done"
  formula.reaches:
    displayName: "Waiting on it"
```

`blocks` is the owner's list of blocked items; `blocked_by` is the generator-written reverse list on each blocked item (structure, not state).

**One note per person or team, one shared view.** `owner` holds one link. The view `This owner` filters `owner == this` and hides closed items; each person's or team's note embeds it, so their page is their open work and no one maintains it:

```yaml
views:
  - type: table
    name: "This owner"
    filters:
      and:
        - owner == this
        - "!done"
    order: [file.name, what, formula.status, formula.waiting_for, formula.blocker_owner, asked]
```

The owner notes share one shape (`owner_name`, `short`, the embed), so a new owner is a copy of one.

**Who waits on you.** A wait is lost when only the waiter sees it: the blocker's owner must see it on their own page. Every view that shows what a row waits on also shows who owns each blocker, and each owner's note embeds a second view, `Waiting on you`, of the open items whose open blockers they own:

```yaml
formulas:
  waiting_for: list(waits_on).filter(!value.asFile().properties.done)
  blocker_owner: list(waits_on).filter(!value.asFile().properties.done).map(value.asFile().properties.owner)
views:
  - type: table
    name: "Waiting on you"
    filters:
      and:
        - formula.blocker_owner.contains(this)
        - owner != this
        - "!done"
    order: [file.name, what, owner, formula.waiting_for, formula.blocker_owner]
```

The formulas read one link deep. When an item waits on an item that itself waits, the one to chase is the open item at the chain's end: let the generator follow the wait lists to it and write it on the waiting item (`blockers`, one link per end with its owner in the alias, and `blocker_owners`), then filter on `list(blocker_owners).contains(this)`. The generator warns on a ticked `blocked` with no wait list, a wait on a closed or missing note, a chain that comes back on itself and one that ends only on the item's own owner (it waits on nobody else).

**Counts that read other notes stay live.** `link.asFile().properties` returns the linked note's properties, typed the same way as the row's own (link strings become links, so `.asFile()` chains). Filters nest: the inner `value` shadows the outer one, and the receiver of the inner `filter` is evaluated with the outer `value`. Services that wait on this decision alone:

```yaml
frees: 'if(blocks_release && !accepted, list(services).filter(list(value.asFile().properties.decisions).filter(value.asFile().properties.blocks_release && !value.asFile().properties.accepted).length == 1).length, 0)'
```

Bases has `file.backlinks`, but it is slow and does not refresh. For counts over the notes that link here (open tasks waiting on this decision), let the generator write the reverse link list (`tasks: [[...]]`) on this note, which changes only when the structure does, and count it live: `list(tasks).filter(!value.asFile().properties.done).length`. Never let the generator write the count itself; it goes stale the moment someone ticks a checkbox.

Lookups cache the linked note's properties: after editing only the linked note, a base that is already open may need reopening (Formulas docs). Verified in the app source (Obsidian 1.15.1: `fromFrontMatter`, list `filter` scope), not yet seen rendered: the nested `or` of `and` view filter.

**Can this item start now?** A work item waits on its own prerequisites and on whatever blocks the things it delivers.
The generator writes one list per item, `held_by`, joining both (its `waits_on` links plus each delivered service's
`blocked_by`). That list changes only with the structure; the state stays live:

```yaml
formulas:
  waiting_for: list(held_by).filter(!value.asFile().properties.done)
  status: 'if(done, "✔️ done", if(formula.waiting_for.length > 0, "⏳ waits", "▶️ can start"))'
```

Ticking `done` on the last open prerequisite turns the item ▶️ with no build. Once the items move to an issue tracker,
its blocking links own the dependency, and `held_by` is the list of links to create. A prerequisite that is only a vault
note (an open question, a gap) has no issue to link to: give it one, or the tracker can't show the wait.

**This note's own row.** Embed a view filtered to the embedding note, so a note shows its live formulas (status, what it
waits on) at the top without copying them:

```yaml
views:
  - type: table
    name: "This task"
    filters:
      and:
        - file.path == this.file.path
    order: [formula.status, formula.waiting_for, formula.blocker_owner, owners]
```

**Whatever can be a link is a link.** A Base renders a property value as a link only when it is one wikilink, so a plain name in a list of links shows as a grey pill that opens nothing. Link every value that names a note, and give a party with no note one. A key that points outside the vault (a tracker issue, a merge request, a commit) stays bare in the frontmatter, so it stays easy to search and sync, and a formula column turns it into a link: `link()` returns a URL when its path is one.

**A key the note's reader must open too is a Markdown link.** A formula exists only in a Base, and the Properties panel shows a bare key as text. Write the property as `[KEY](url)`, one per list item: Obsidian 1.15.1 draws it as an external link labelled with the key in the Properties panel and in a Base cell, and opens the URL from both. A bare `https://` URL opens from both too, but shows the whole URL. Keep the bare key for a value scripts sync or search by; use the Markdown link where clicking from the note matters (an issue another team owns, which the note asks about).

```yaml
team_tickets: ["[ABC-12](https://tracker.example.com/browse/ABC-12)", "[XYZ-7](https://tracker.example.com/browse/XYZ-7)"]
```

```yaml
formulas:
  issue_link: if(issue, link("https://tracker.example.com/browse/" + issue, issue), "")
  issues_link: if(issues, issues.toString().split(", ").map(link("https://tracker.example.com/browse/" + value, value)), "")
  decided_by_v: list(decided_by).map(link(value))
```

The second form takes a value that holds more than one key; the third links names in a field another team owns, without editing its text.

**Count of linked items:** count forward links (`list(affects).length`) rather than backlinks. `file.backlinks` is slow and does not refresh when the vault changes.

**Owner note with its own items** (inline block inside `teams/Payments team.md`):

````markdown
```base
filters:
  and:
    - file.inFolder("services")
    - file.hasLink(this.file)
views:
  - type: table
    name: "Owned services"
    order: [file.name, status, tier]
```
````

**One shared view, per-note rows.** The owner notes (here `risks/`) hold `services:` links and per-pair `impact:` lines (`"Checkout: totals differ until fixed."`). Each service note embeds `![[Risks.base#This service]]`:

```yaml
filters:
  and:
    - file.inFolder("risks")
formulas:
  here: 'if(impact, list(impact).filter(value.startsWith(this.file.name + ": ")).map(value.replace(this.file.name + ": ", "")).join(" "), "")'
properties:
  formula.here:
    displayName: "For this service"
views:
  - type: table
    name: "This service"
    filters:
      and:
        - list(services).contains(this)
    order: [file.name, status, formula.here]
```

`this` is the embedding note, and a link list compares with `contains(this)`. Opened on its own, the view is empty, because `this` is then the base file. Not yet seen rendered: `this` inside a `filter()` or `map()` expression; check it in the app before rolling it out.

**Build board** (dragging a card writes `status` into the note):

```yaml
views:
  - type: kanban
    name: "Board"
    groupBy:
      property: note.status
      direction: ASC
    groupOrder: [Blocked, Ready, In progress, Done]
    order: [file.name, formula.state, jira]
```

Grouping by a formula, or by a `file.*` property other than `file.folder`, makes the cards fixed.

## Editing in a base

| Cell | Editable |
|---|---|
| A note property (`status`, `jira`) | Yes. The value is written to that note's frontmatter |
| A formula column | No. Change the inputs or the formula |
| A `file.*` column | No |
| A kanban card | Drag it to change the `groupBy` property |

If nothing edits at all, check that the column really is a note property and not a formula, then look for errors with the CLI (see [verify.md](verify.md)).

## YAML traps

- Wrap a formula that contains double quotes in single quotes: `'if(done, "Yes", "No")'`.
- Quote view names and display names that contain `: # , [ ] { }`.
- Each `formula.x` in `order`, `sort`, `groupBy` or `properties` needs a matching `formulas.x`; a missing one fails silently.
- `displayName: ""` falls back to the raw name; it does not hide the header.
- View names must be unique within a base, because embeds pick a view by name.
- No anchors: PyYAML's `dump` writes a filter or `order` list shared by several views once as `&id001` and then `*id001`. It parses, but a reader editing the base sees `*id001` instead of the filter. Dump with a `SafeDumper` subclass whose `ignore_aliases` returns `True`, or write the text by hand.

## Credits

Schema and function tables adapted from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-bases`), MIT License, © 2026 Steph Ango.
