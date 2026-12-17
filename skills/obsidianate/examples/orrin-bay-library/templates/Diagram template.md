---
tags: ["eastside/diagram"]
what: ""
---
# A question that the diagram answers

One line: the answer. Zoom in or out with a link to the next diagram.

*Figure 1x: one line saying what the diagram shows. Each label says what moves in plain words; a number is a step of the main flow.*

```mermaid
flowchart TB
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3

  P([a person]):::person
  X{{someone outside}}:::external
  S[(a store)]:::store

  subgraph BOUNDARY["a boundary"]
    A(an actor):::actor
    B[a step]:::step
  end

  P -->|1. call| B
  S -.->|2. actor reads| A
  B ==>|last resort| X

  class A,B internal-link
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

Copy this note into `diagrams/`. Name it by its zoom number and its question without the question mark (`1b Which …`). A node's text must equal its note's name for `internal-link` to open it; list only nodes that have a note. Never edit the template in place.
