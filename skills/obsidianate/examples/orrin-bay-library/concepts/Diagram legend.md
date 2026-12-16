---
tags: ["eastside/concept"]
what: "what the colours, shapes, arrows and marks mean in every diagram of this vault, whatever its kind"
---
# Diagram legend

```mermaid
flowchart LR
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3
  classDef any fill:none,stroke:#94a3b8

  P([visitor]):::person ~~~ T(team member):::actor
  B[step or note]:::step ~~~ S[(store)]:::store
  X{{outside the library}}:::external
  A1[A]:::any -->|call or hand-over| B1[B]:::any
  A2[A]:::any -.->|B reads A| B2[B]:::any
  A3[A]:::any ==>|last resort| B3[B]:::any
```

A label says what moves, and a number on it is a step of the main flow; a sequence diagram puts the same colours on the boxes around its participants, `->>` is a call, `-->>` a read or a later reply, an arrow back to itself a check, `opt` a step that happens only sometimes and `alt` two cases.
In a state diagram a box is one value, coloured by where the thing is, and an arrow a move that is allowed; on an ER line a bar is one and a crow's foot many, a circle none; in a gantt chart a faded bar is done, a highlighted one under way, a red one cannot slip, and a diamond is a date.
