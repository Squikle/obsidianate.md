---
tags: ["eastside/concept"]
what: "what the colours, shapes, arrows and marks mean in every diagram of this vault, whatever its kind"
---
# Diagram legend

One legend for every Mermaid diagram, whatever its kind, embedded in a collapsed callout under each one. A flowchart colours its nodes; a sequence diagram puts the same colours on the boxes around its participants; the other kinds follow below.

| Shape | Kind | Colour |
|---|---|---|
| Stadium `([ ])` | A person outside the team | purple |
| Rounded `( )` | A team member who acts | orange |
| Box `[ ]` | A step or a note | blue |
| Cylinder `[( )]` | A store of things | green |
| Hexagon `{{ }}`, dashed edge | Someone outside the library | grey |

| Arrow | Meaning |
|---|---|
| Solid | A call or a hand-over |
| Dotted | A read, or something that arrives later |
| Thick | A last resort, when the usual path has failed |

Sequence diagrams use the same five colours, one box per kind:

| Box | Participants |
|---|---|
| purple | a person outside the team |
| orange | the team |
| blue | notes, slips and other steps |
| green | stores |
| grey | outside the library |

| Sequence element | Meaning |
|---|---|
| `->>` solid | a call |
| `-->>` dashed | a read, a status that updates by itself, or a reply that comes later |
| an arrow back to the same participant | a self-call: the participant checks or decides |
| `opt` | a step that happens only sometimes |
| `alt` / `else` | two cases; one of them happens |

A step table under a sequence diagram is keyed by the automatic number. Diagram notes are numbered as a zoom series: `1a`, `1b` show the structure, `2a`, `2b` show a flow step by step, `3a` the relations, `4a` the states and `5a` the time. Each title is a question, with its one-line answer under it.

## Other kinds

| Kind | What the marks mean |
|---|---|
| Relations (ER) | Each box is a kind of note, its rows are plain values. A line is one relation, labelled with the property that holds it. At each end of a line: a double bar is exactly one, a circle with a bar is zero or one, a circle with a crow's foot is zero or many, a bar with a crow's foot is one or many. The boxes keep the app's theme colours |
| States | Each box is a value of one property; an arrow is a move that is allowed; the black dot starts it and the ringed dot ends it. The colour is where the thing is, from the same five colours: orange the desk, blue the main branch, green a store, grey and dashed outside the library |
| Time (gantt) | A bar is a step with a start and an end; a diamond is a date with no length. Faded is done, highlighted is under way, red is a fixed date or a step that cannot slip, and a bar that starts `after` another follows its `waits_on` |

Labels: `1` to `9` are the main flow in order; a letter and a number (`N1`) is a side flow, one letter per flow. A node whose text is a note's name opens that note.
