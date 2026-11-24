# Canvas

A `.canvas` file is JSON in the [JSON Canvas 1.0](https://jsoncanvas.org/spec/1.0/) format: `{"nodes": [...], "edges": [...]}`. Add it to the spec as a `json` entry so it is serialised correctly; hand-written JSON strings break on quotes and newlines.

## Nodes

| Field | All nodes | Notes |
|---|---|---|
| `id` | Yes | Unique across nodes and edges; 16 lowercase hex characters by convention |
| `type` | Yes | `text`, `file`, `link`, `group` |
| `x`, `y`, `width`, `height` | Yes | Integers; `x` grows right, `y` grows down, from the top-left corner |
| `color` | No | `"1"` red, `"2"` orange, `"3"` yellow, `"4"` green, `"5"` cyan, `"6"` purple, or `"#RRGGBB"` |

| Type | Extra fields |
|---|---|
| `text` | `text`: Markdown, with wikilinks. Real newlines (`\n` in JSON), not a literal backslash-n |
| `file` | `file`: a vault-relative path such as `services/Billing.md`; optional `subpath` such as `#Heading` |
| `link` | `url` |
| `group` | `label`; child nodes are those placed inside its bounds |

Edges: `id`, `fromNode`, `toNode`, and optionally `fromSide`/`toSide` (`top`, `right`, `bottom`, `left`), `toEnd` (`arrow` by default, or `none`), `label`, `color`.

## Board layout

One group per enum value, file cards stacked inside, a text node above it as the legend:

```python
import json, uuid
nid = lambda: uuid.uuid4().hex[:16]
COLOR = {"OK": "4", "At risk": "3", "Blocked": "1"}
CARD_W, CARD_H, GAP, PAD = 360, 60, 16, 20
nodes, x = [], 0
nodes.append({"id": nid(), "type": "text", "x": 0, "y": -200, "width": 1200, "height": 160,
              "text": "## Services\nColumns: status. Card colour: green OK, yellow at risk, red blocked.\n\n[[Shop docs]]"})
for column, items in groups.items():          # groups: {"Blocked": [("services/Billing.md", "Blocked"), ...]}
    height = 2 * PAD + 20 + len(items) * (CARD_H + GAP)
    nodes.append({"id": nid(), "type": "group", "label": f"{column} ({len(items)})",
                  "x": x, "y": 0, "width": CARD_W + 2 * PAD, "height": height})
    for i, (path, state) in enumerate(items):
        nodes.append({"id": nid(), "type": "file", "file": path, "color": COLOR[state],
                      "x": x + PAD, "y": PAD + 20 + i * (CARD_H + GAP), "width": CARD_W, "height": CARD_H})
    x += CARD_W + 2 * PAD + 40
canvas = {"nodes": nodes, "edges": []}        # goes into spec["files"] as {"path": "...canvas", "json": canvas}
```

A file card shows the note's start (the H1 and the verdict callout), which makes the callout title the most visible line on a canvas. Order nodes so that groups come before their cards; array order is z-order.

## Credits

Adapted from [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`json-canvas`), MIT License, © 2026 Steph Ango.
