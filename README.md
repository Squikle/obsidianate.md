# obsidianate

An agent skill and a `/obsidianate` command that turn a project's Markdown docs into an Obsidian-native vault:

- **Entity notes** with properties, one for each thing the docs describe repeatedly (services, decisions, risks, teams).
- **Section embeds**, so the prose stays in the original docs and is never copied.
- **Bases** views over the properties: grouped tables, filtered tables, a kanban board, cards.
- **Relation views**: each relation is stored on one note, and the other side shows it through a shared base view, so one edit updates both.
- **A hub note** written for people new to Obsidian: a short start-here, view notes named by their question, a graph colour key. Editor rules live in a separate note.
- **Checkbox states** for anything yes/no, so closed items drop out of views, totals and the graph by themselves.
- **Cheap for AI to read:** notes named by an id plus words, short, reached from a README router in two hops; state in properties, counts and "unblocks N" in live views, evidence in `raw/`, owner pages per person, a changelog, and an `AGENTS.md` for the vault. A small model finds a note without reading the vault. Plain Markdown that is not a vault note is left alone.
- A **worked example vault** (`skills/obsidianate/examples/orrin-bay-library/`, a library opening a branch): every strength once, with a test an agent can run. Open its README.
- An optional **Canvas** board and a CSS snippet that widens notes and tables.

The structure is sized to the docs: a thing gets its own note, property, tag or base only when a reader's question needs it, and the graph hides views, logs and hubs so it shows how the content connects.

The original docs are left untouched. The agent shows a plan and waits for approval before writing anything.

## Install

### One line

```bash
curl -fsSL https://raw.githubusercontent.com/Squikle/obsidianate.md/main/install.sh | sh
```

This clones the repo to `~/.local/share/obsidianate` and copies the skill and the command into OpenCode's global folders (`~/.config/opencode/skills/` and `~/.config/opencode/commands/`). Run it again to update.

### From a clone

```bash
git clone https://github.com/Squikle/obsidianate.md.git
cd obsidianate.md
./install.sh            # OpenCode (default)
./install.sh claude     # Claude Code: ~/.claude/skills and ~/.claude/commands
./install.sh agents     # ~/.agents/skills (skill only)
./install.sh all        # OpenCode and Claude Code
./install.sh --link     # symlink instead of copy, for editing the skill
```

Rerunning replaces an earlier install. A file or folder of the same name that did not come from obsidianate is left alone unless you pass `--force`.

### OpenCode without cloning

OpenCode can load the skill straight from this repo as an HTTP skill catalog. Add this to `~/.config/opencode/opencode.json`; the `commands` entry adds `/obsidianate`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://raw.githubusercontent.com/Squikle/obsidianate.md/main/skills/"],
  "commands": {
    "obsidianate": {
      "description": "Turn this project's docs into an Obsidian vault with properties, Bases and embeds, or follow the given request",
      "template": "Load the `obsidianate` skill and follow it.\n\nRequest: $ARGUMENTS\n\nIf the request above is empty, run the skill's full workflow on the current project. If it is not empty, do only what it asks, and write conversion output only when it asks for conversion."
    }
  }
}
```

### Manual

Copy `skills/obsidianate/` into any skills folder your agent reads (`.opencode/skills/`, `.claude/skills/` or `.agents/skills/`, globally or in one project), and `commands/obsidianate.md` into its commands folder.

### Requirements

- Python 3 (stdlib only).
- For YAML checks: PyYAML or Ruby. Without either, the checker skips YAML syntax and says so.
- Obsidian desktop with the Bases core plugin. The kanban view needs Obsidian 1.14 or later.
- Optional: the Obsidian CLI (Settings → General → Advanced → Command line interface), so the agent can check rendering itself.

## Use

| Command | What happens |
|---|---|
| `/obsidianate` | Surveys the project's docs, proposes a vault model, waits for approval, then builds and checks it |
| `/obsidianate only docs/adr, as a decision log` | Builds only that part |
| `/obsidianate add a kanban by status to Services.base` | Makes that one change |
| `/obsidianate why can't I edit cells in this base?` | Answers; writes nothing |

The skill also loads by itself when you ask an agent to "make these docs Obsidian-native" or "build an Obsidian base from the docs".

## Layout

```text
install.sh                           installer for OpenCode, Claude Code and ~/.agents
commands/obsidianate.md              the slash command
skills/index.json                    HTTP skill catalog for OpenCode
skills/obsidianate/
  SKILL.md                           workflow and rules
  references/                        modeling, AI-reader design, Obsidian syntax, Bases, Canvas, spec format, verification
  scripts/emit_notes.py              writes notes from a JSON spec; never overwrites files it didn't write
  scripts/check_vault.py             static checks for properties, links, embeds, Bases, Canvas, ids and terms; --fix-links links terms
  scripts/terms.py                   the term index and first-mention linking that check_vault.py runs
  scripts/rebuild.py                 asks once per folder; backs up, checks and restores the docs it rebuilds
  assets/wide-notes.css              width snippet
```

## Rerunning

The collected data lives in `<vault>/.obsidianate/spec.json`. Edit it and rerun `emit_notes.py` to regenerate. A note that changed in Obsidian since the last run (for example by a kanban drag) is skipped and reported, not overwritten.

## Credits

The Obsidian syntax references build on [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) by Steph Ango (MIT).

## License

MIT
