# Spec format for `emit_notes.py`

The spec is the collected data for the whole vault, in one JSON file. Keep it at `<vault>/.obsidianate/spec.json`; Obsidian hides dot-folders, and rerunning the emitter after a docs change regenerates every note.

```json
{
  "notes": [
    {
      "path": "services/Billing.md",
      "properties": {
        "tags": ["shop/service"],
        "status": "Blocked",
        "tier": 1,
        "owners": ["[[Payments team]]"],
        "due": "2026-12-01",
        "source": "[[architecture#Billing]]",
        "jira": null
      },
      "body": "# Billing\n\n> [!danger] Blocked · tier 1\n> **Owners:** [[Payments team]]\n\n## Details\n\n![[architecture#Billing]]\n"
    }
  ],
  "files": [
    { "path": "bases/Services.base", "content": "filters:\n  and:\n    - file.inFolder(\"services\")\nviews:\n  - type: table\n    name: \"By status\"\n" },
    { "path": "Shop map.canvas", "json": { "nodes": [], "edges": [] } },
    { "path": ".obsidian/types.json", "json": { "types": { "owners": "multitext", "due": "date" } }, "merge": true },
    { "path": ".obsidian/appearance.json", "json": { "enabledCssSnippets": ["wide-notes"] }, "merge": true },
    { "path": ".obsidian/snippets/wide-notes.css", "content": "body { --file-line-width: 960px; }\n" }
  ]
}
```

## `notes`

| Field | Meaning |
|---|---|
| `path` | Vault-relative path ending in `.md`. The file name becomes the link name, so it must not contain `\ : * ? " < > \| # ^ [ ]` |
| `properties` | Flat map. Values: string, number, boolean, `null` (empty) or a list of those. Nested objects are rejected |
| `body` | Markdown after the frontmatter. Start with `# <file name>` |

How values are written:

| JSON value | YAML written | Obsidian type |
|---|---|---|
| `"Blocked"` | `status: "Blocked"` | Text |
| `"[[Team A]]"` | `owner: "[[Team A]]"` (quoted, so it stays a link) | Text, shown as a link |
| `"2026-12-01"`, `"2026-12-01T14:30"` | unquoted | Date, Date & time |
| `3`, `true` | `3`, `true` | Number, Checkbox |
| `null` | `jira:` | Empty |
| `[]` | `owners: []` | Empty list |
| `["a", "b"]` | block list | List |

## `files`

| Field | Meaning |
|---|---|
| `path` | Vault-relative path; `.obsidian/...` is allowed |
| `content` | Text written as is (`.base`, `.css`, Markdown with hand-written frontmatter) |
| `json` | An object serialised with `indent=2`. Use it for `.canvas` and `.obsidian/*.json`, never hand-built JSON strings |
| `merge` | With `json`: deep-merge into the existing file (maps merge, lists gain the missing items). Use it for every `.obsidian/*.json` that may already exist |

A `.obsidian/` folder that does not exist yet gets only `types.json`, `appearance.json` and `snippets/`. Obsidian creates its other settings (including `core-plugins.json`) when the vault first opens; a partial `core-plugins.json` written before that may turn off the core plugins it leaves out.

## Rerun behaviour

| File state | Result |
|---|---|
| Missing | Created |
| Same content as the spec | Unchanged |
| Written by an earlier run, not edited since | Updated |
| Written by an earlier run, edited since (in Obsidian, by kanban drag, by hand) | `SKIP`. Copy the edit into the spec, or rerun with `--force` |
| Not written by this tool (an existing doc) | `SKIP`, unless `--force` |
| `json` with `merge: true` | Merged |

The emitter never deletes. A note dropped from the spec, or moved to a new path, stays on disk with the links to it; delete it only after checking it holds no text the user wrote. A title changes only by a deliberate rename with its links fixed, never through `aliases`, which belong on concept notes ([modeling.md](modeling.md#note-anatomy)).

Use `--dry-run` to preview. The manifest of written files and their hashes is `.obsidianate/manifest.json`; `check_vault.py` treats those files as owned and reports problems in them as errors.
