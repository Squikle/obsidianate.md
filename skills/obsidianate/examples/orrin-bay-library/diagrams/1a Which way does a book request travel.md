---
tags: ["eastside/diagram"]
what: "the way a request for a book that is not on the Eastside shelves travels to the stacks, the van and the hold shelf"
---
# Which way does a book request travel?

A request starts at the Eastside desk, is filled from the main branch stacks, and comes back on the courier van to the hold shelf. The order of the calls is in [[2a What happens when a visitor asks for a book that is not on the shelf]].

*Figure 1a: the path of one request. Numbers 1 to 8 are the main flow, `N` is the side flow when the main branch does not hold the book. Each rounded box with a note opens it.*

```mermaid
flowchart LR
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3

  VIS([visitor]):::person
  VAN{{courier van}}:::external
  LOAN{{regional loan network}}:::external

  subgraph EAST["Eastside branch"]
    DESK(Tamsin Vale):::actor
    SHELF[(Eastside shelves)]:::store
    SLIP[request slip]:::step
    HOLD[(hold shelf)]:::store
  end

  subgraph MAIN["main branch"]
    PICK[pick list]:::step
    STACKS[(closed stacks)]:::store
  end

  VIS -->|1 asks at the desk| DESK
  DESK -.->|2 looks on the shelves| SHELF
  DESK -->|3 writes| SLIP
  SLIP -->|4 joins tomorrow's list| PICK
  STACKS -.->|5 book pulled| PICK
  PICK -->|6 boxed for| VAN
  VAN -->|7 next morning| HOLD
  HOLD -.->|8 visitor collects| VIS

  PICK ==>|N1 not in the stacks| LOAN
  LOAN -.->|N2 ships, about ten days| VAN

  class DESK internal-link
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]
