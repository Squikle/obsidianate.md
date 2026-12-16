---
name: obsidianate
description: Turns a project's Markdown docs into an Obsidian-native vault (notes with properties, wikilinks, section embeds, callouts, Bases table/kanban/cards views, Canvas), or extends or fixes one. Use to make docs Obsidian-native, build an Obsidian database or Base from docs, or repair a vault's views, links or embeds. Also designs vaults that are cheap for AI to read (short named notes, a router, live views).
license: MIT
---

# Obsidianate

Build an Obsidian layer over a project's existing docs. Three parts, each with one job:

- **Docs** stay the source of truth for prose. Notes **embed** their sections (`![[doc#Heading]]`) instead of copying them.
- **Entity notes** hold the data as **properties** (YAML frontmatter), one note per recurring thing in the docs.
- **Bases** are saved **queries** over those properties. They store no data; editing a property updates every view.

**The design goal is efficiency for AI readers:** a small model (Haiku-class) finds the right note in 1–2 hops and reads a few hundred lines, not the vault. The rules are in [references/design.md](references/design.md); read it before you model, and apply it to every vault you build or grow.

## Branch on the request

- **No request** (bare `/obsidianate`, or "convert this project's docs"): run the workflow below.
- **A request**: do exactly what it asks. Use the references for syntax and the scripts for checks. Write conversion output only when the request asks for conversion; a question gets an answer, a fix gets that fix.

## Workflow

1. **Survey, read-only.** List the docs: `git ls-files '*.md' '*.mdx' '*.markdown'`, or `find` without `node_modules`, `vendor`, build output and dot-directories. Read each doc's headings and tables, not only its name. Record: an existing `.obsidian/` (that folder's parent is the vault root), existing frontmatter, the link style (wikilinks, relative `[x](y.md)`, `#anchor`), and files that share a name. **Done when** every doc has a role: hub (where a reader starts), reference, decision record, how-to, log or raw evidence. Plain Markdown that stays plain is a valid result: leave it alone and say nothing about it.
   - **Ask once per folder.** Run `python3 <skill dir>/scripts/rebuild.py status <vault>`. Only when it prints `ASK` (the folder holds docs this skill did not make, and nobody has answered), ask one question that names the folder, its number of docs and what each answer changes: **Keep** (the default) leaves the docs as they are and adds only the layer; **Rebuild** turns them into notes by the references and the example's `templates/`, after a backup, with one command to restore them. Record Keep with `rebuild.py mark <vault> keep`; Rebuild is recorded by its backup ([Rebuild](#rebuild)). On any other status, don't ask: the folder is already a vault or already answered.
   - **Offer the style once.** The same command's second line says `OFFER STYLE` until the user has answered. Then the optional style is one row of the plan gate (step 3), with its own yes or no; record it with `rebuild.py mark <vault> style-on` or `style-off`, and on `on` collect its snippet in step 4. On `STYLE answered …`, don't offer it again. Details: [references/vault-style.md](references/vault-style.md).

2. **Model.** Read [references/modeling.md](references/modeling.md). Size it to the docs first ([How much structure](references/modeling.md#how-much-structure)): a hub, links and embeds may be the whole vault, and a thing gets its own note only when it is linked from several places, listed by a view, or worth opening alone. Find the **entities**: things that recur at least 3 times with the same attributes. For each entity type, pick a folder, a tag, the properties with their allowed values (a yes/no state is a checkbox), the relations with the side that owns each, and the source section each note embeds. Derive the views from the questions a reader asks. Give each entity kind you do create an id prefix, a `what` line and a size budget, and each folder with several notes an index ([references/design.md](references/design.md)). **Done when** every property feeds a view (group, filter, sort, kanban column or shown column) or a relation, and every view answers a named question.

3. **Plan gate.** Show the plan as one table: vault root, entity types with counts, properties and their allowed values, views per base, the hub note and README router, the vault's `AGENTS.md`, extras (canvas, width snippet), and every file to create or touch. Ask the user to approve it, with the question tool if there is one. Skip the gate only when the request says to proceed without asking.

4. **Collect.** Write all output into `<vault>/.obsidianate/spec.json` (format: [references/spec-format.md](references/spec-format.md)): entity notes, `.base` files, the hub note, `.obsidian/types.json`, the snippet. Copy values verbatim from the docs, and give each entity its `source` (`path#Heading`). Leave a property empty when the docs don't state it. Syntax: [references/obsidian-syntax.md](references/obsidian-syntax.md), [references/bases.md](references/bases.md), [references/canvas.md](references/canvas.md). Width snippet: [assets/wide-notes.css](assets/wide-notes.css).

5. **Emit.** Run `python3 <skill dir>/scripts/emit_notes.py <vault> <vault>/.obsidianate/spec.json`. It quotes YAML safely, merges JSON config into existing files and records what it wrote. It skips files it did not write and files edited since its last run. Show every `SKIP` line to the user; pass `--force` only with their yes. On a folder's first build, record it with `rebuild.py mark <vault> built`, so no later run asks.

6. **Verify.** Run `python3 <skill dir>/scripts/check_vault.py <vault>`; fix and re-emit until it reports `errors: 0`. After a rebuild, `rebuild.py check <vault>` must also report `missing: 0, leftover: 0`. Then check the rendering as described in [references/verify.md](references/verify.md). Run the navigation test ([references/verify.md](references/verify.md#navigation-test)). **Done when** the checker reports 0 errors, every base view and embed is either seen rendered or named as unverified, and the navigation test is passed, failed or named as not run.

7. **Hand over.** Tell the user:
   - **Start:** the hub note, and `AGENTS.md` for agents.
   - **Edit data:** in note properties, and each relation in the note that owns it. Formula columns are read-only, and dragging a kanban card changes its note's property.
   - **Regenerate:** edit `spec.json`, then rerun step 5.
   - **Unverified:** the features nobody has seen render yet.
   - **Doc issues found:** the checker's `WARN` lines for the pre-existing docs, left unfixed.
   - **After a rebuild:** where the originals are, and the restore command.

## Rebuild

Only on the answer Rebuild. The script is `scripts/rebuild.py`; it keeps its state in `<vault>/.obsidianate/`.

1. **Back up before any write:** `rebuild.py backup <vault>` copies every file byte for byte to `.obsidianate/originals/<date>/` and checks each copy. Obsidian indexes no dot-folder, so the backup stays out of search, the graph, link suggestions and Bases; it sits inside the vault, so it moves with the folder; its own `.gitignore` keeps it out of git, which already holds the originals.
2. **Rebuild** by steps 2–5. Every fact, table row, link and line of official text moves into a note, verbatim where the rules say so. A note that replaces a doc at the same path shows as `SKIP`; the Rebuild answer is the yes for `--force` once every `SKIP` line is such a doc. Take out each original whose text now lives in a note.
3. **Prove nothing is lost:** `rebuild.py check <vault>` lists each line, table row, link and attachment of the originals that no note holds (`MISSING`), and each original left unchanged beside a note that holds its text (`LEFTOVER`). The rebuild is not done while it lists anything. Two cases need a home of their own: a renamed note keeps its old links through a rename table in the rebuild's changelog note (`` | `[[old name]]` | [[new name]] | ``); a `.base` or other non-note file that the rebuild changes is compared by its bytes, so keep the original as `archive/<name> before <date>.<ext>`, beside an archive note that holds every replaced drawing and line word for word.
4. **Restore** in one step: `rebuild.py restore <vault>` takes out what the rebuild wrote and nobody edited, puts every original back, and proves it with `restored: N of N identical`. A file edited by hand or made outside the skill stays and is listed as `KEPT`, for the user to decide. The folder is then recorded as Keep.

## Rules

- **Additive.** Create new folders, `.obsidian/` config and `.obsidianate/` only. Edit an existing doc only when the user asks; then warn that wikilinks, embeds and callouts do not render on GitHub or GitLab.
- **One place per fact.** Prose lives in the docs and is embedded. Data lives in properties. A note body adds only what the docs lack: a verdict callout, relation links and a list of sources. A link stays correct when its target changes; a copy of the target's status or effect beside the link goes stale. Link, and add only what is local to this note.
- **One owner per relation.** The note that holds the per-pair context (why this item matters to that one) owns the link. The other side shows it through a shared base view. Details: [references/modeling.md](references/modeling.md#relations).
- **Generated content is output.** A block or property that a script writes is edited through its inputs, then the script reruns. The hub note says which properties are derived.
- **Official text stays verbatim.** A requirement, a decision's wording, a policy or anything quoted from a source keeps its original words with its source; a summary or diagram sits beside it, never replaces it.
- **Evidence over memory.** Each property value traces to a line in the docs. When a value is an inference, say so in the plan.
- **Worked example:** `examples/orrin-bay-library/`; open its README. Copy its shape, not its words.
- **Cheap to read.** Every note is named by an id plus words, kept short, and reached from the README router in at most two hops. State lives in properties, lists and counts in live views, evidence in `raw/`, and one fact in one note. Details and the reasons: [references/design.md](references/design.md).
- **Plain docs are valid.** A folder may mix vault notes and plain Markdown. Never flag, convert or add frontmatter to a plain doc unasked (the one question of step 1 is the ask); the checker reports only what an emitted note or a note with an `id` breaks.
- **Readers first.** The hub note and READMEs are for people new to Obsidian: plain words, a short "Start here", no property names or syntax. Rules for editors go in a separate note that the hub links to. Details: [references/modeling.md](references/modeling.md#hub-note).
- **Leave the user's app state alone.** Run `git status` before writing; a file the user changed and has not committed is theirs, so merge into it or stop and ask. Obsidian writes `.obsidian/*.json` and open `.base` files from memory, so an edit made while the app has them open is overwritten. Never ask the user to `git checkout` a config file to get your version; that discards their settings.
- **Closed vocabularies.** Enum properties use a small closed set of values, written identically in every note, because Bases groups and filters by exact text. The generator warns on a value outside the set and on a property missing its partner (a `gates` list without `gate_kind`).
- **A property is a link only when it is one wikilink.** `"🔧 [[Fix login]]"` shows as text in a Base; write `"[[Fix login|🔧 Fix login]]"`, one link per list item, the icon or label in the alias. A formula that joins links makes text of them too. Details: [references/obsidian-syntax.md](references/obsidian-syntax.md#properties); the checker warns on a label beside a link.
- **Whatever can be a link is a link.** A value that names a note is a wikilink, never its plain name, which shows as a grey pill that opens nothing; a party with no note gets one. A tracker key, a merge request or a commit stays bare in the frontmatter and shows through a formula that links it (`link(url, key)`). Details: [references/bases.md](references/bases.md#patterns); the checker warns on a plain name in a property that holds links.
- **Nobody waits on nothing.** Every waiting item names what it waits on (`waits_on`), its view shows the blocker and the blocker's owner, and the blocker's owner sees the wait on their own page (a `Waiting on you` view). A wait that runs through other waiting items ends on the open item at the chain's end; the generator writes that end when the chain is longer than one link. Details: [references/bases.md](references/bases.md#patterns); the checker warns on a wait that names nothing, a cycle, a view without the blockers' owners and an owner's page that hides what waits on it.
- **One person, one case.** Work that passes between people is one case per person: one action or question for them, a top of at most 6 lines in their words (never their name, never "ask <them>"), then an append-only `## Log` of dated one-liners, then the details. A case that asks whether someone may ask another party is a wrapper: it links that party's case (`wraps`) and never copies its details. A case changes hands whole: when its next actor changes, its owner moves with a log line saying why, so every link to it keeps working; it never splits into copies, and it comes back the same way when the work returns. A done case moves to an `Archive/` folder, never deleted. Details: [references/modeling.md](references/modeling.md#cases-one-person-each); the checker warns on each rule.
- **No blank cell.** A table column never shows an empty cell that means "unknown" or "not computed": the generator writes a value for every row a view lists, and a row with nothing to show says so in words ("nothing open", "built by another team"). The generator warns on a shown property it left empty.
- **Say what is new.** An item listed beside older ones says whether it is new or a variant of an older one, and whose, in a short value right after the name, with the details on the item. Views keep the older items apart from the new ones (group or sort by that value), and the name, that value and the state fit one laptop screen: narrow the name column (`columnSize`), and wide or rarely read columns go after the state.
- **Tables survive their content.** A `|` inside a table cell splits the row, in inline code too; write `\|`, and `[[note\|alias]]` for an aliased link. Generators escape every cell; the checker flags rows whose cell count differs from the header.
