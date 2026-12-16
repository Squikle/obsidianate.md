---
tags: ["eastside/concept"]
what: "what the colours, shapes and arrows mean in every flowchart and sequence diagram of this vault"
---
# Diagram legend

One legend for every Mermaid diagram, embedded in a collapsed callout under each one. A flowchart colours its nodes; a sequence diagram puts the same colours on the boxes around its participants.

| Shape | Kind | Colour |
|---|---|---|
| Stadium `([ ])` | A person outside the team | purple |
| Rounded `( )` | A team member who acts | orange |
| Box `[ ]` | A task or decision; opens its note | blue |
| Cylinder `[( )]` | A store of things | green |
| Hexagon `{{ }}`, dashed edge | Someone outside the library | grey |

| Arrow | Meaning |
|---|---|
| Solid | A call or a hand-over |
| Dotted | A read, or something that arrives later |
| Thick | An escalation to someone with authority |

Sequence diagrams use the same five colours, one box per kind:

| Box | Participants |
|---|---|
| purple | a person outside the team |
| orange | the team |
| blue | notes and steps |
| green | stores |
| grey | outside the library |

| Sequence element | Meaning |
|---|---|
| `->>` solid | a call |
| `-->>` dashed | a read, a status that updates by itself, or a reply that comes later |
| an arrow back to the same participant | a self-call: the participant checks or decides |
| `opt` | a step that happens only sometimes |
| `alt` / `else` | two cases; one of them happens |

A step table under a sequence diagram is keyed by the automatic number. Diagram notes are numbered as a zoom series: `1a`, `1b` show the structure, `2a`, `2b` show a flow step by step. Each title is a question, with its one-line answer under it.

Labels: `1` to `9` are the main flow in order; a letter and a number (`L1`, `E1`) is a side flow, one letter per flow. A boxed or rounded node with a note opens that note.
