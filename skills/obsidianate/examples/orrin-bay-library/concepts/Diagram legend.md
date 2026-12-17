---
tags: ["eastside/concept"]
what: "what the colours, shapes, arrows and marks mean in every diagram of this vault, whatever its kind"
---
# Diagram legend

*Figure: every shape and arrow kind as it renders; a box whose text is a note's name opens that note.*

```mermaid
flowchart LR
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3
  classDef any fill:none,stroke:#94a3b8

  P([person outside]):::person ~~~ T(acting team member):::actor
  B[step or note]:::step ~~~ S[(store of things)]:::store
  X{{outside the library}}:::external
  A1[A]:::any -->|call or hand-over| B1[B]:::any
  A2[A]:::any -.->|read, or later| B2[B]:::any
  A3[A]:::any ==>|last resort| B3[B]:::any
```

A label says what moves, and a number on it is a step of the main flow; a dotted arrow runs from what is read to its reader, or carries what arrives later, and a thick one is the last resort when the usual path has failed. A sequence diagram puts the same colours on the boxes around its participants: `->>` is a call, `-->>` a read, a status that updates by itself or a later reply, an arrow back to itself a check or a decision, `opt` a step that happens only sometimes and `alt` two cases.
In a state diagram the black dot starts it and the ringed dot ends it, a box is one value, coloured by where the thing is (orange the desk, blue the main branch, green a store, grey and dashed outside the library), and an arrow a move that is allowed; an ER diagram keeps the app's theme colours, and on its line a bar is one and a crow's foot many, a circle none; in a gantt chart a faded bar is done, a highlighted one under way, a red one a fixed date or a step that cannot slip, and a diamond is a date.
