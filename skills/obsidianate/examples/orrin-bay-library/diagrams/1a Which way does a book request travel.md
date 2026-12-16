---
tags: ["eastside/diagram"]
what: "the way a request for a book that is not on the Eastside shelves travels to the stacks, the van and the hold shelf"
---
# Which way does a book request travel?

A request starts at the Eastside desk, is filled from the main branch stacks, and comes back on the courier van to the hold shelf. A book the main branch does not hold first comes from the regional loan network: step 4 in [[2a What happens when a visitor asks for a book that is not on the shelf]], which also has the order of the calls.

*Figure 1a: the path of one request, a row at a time from the top. Numbers 1 to 6 are the steps in the table below. Each rounded box with a note opens it.*

```mermaid
flowchart TB
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3

  subgraph S1[" "]
    direction LR
    VIS([visitor]):::person -->|1 asks| DESK(Tamsin Vale):::actor
    DESK -.->|2 looks| SHELF[(Eastside shelves)]:::store
  end
  subgraph S2[" "]
    direction LR
    STACKS[(closed stacks)]:::store -.->|4 pulled| PICK[pick list]:::step
  end
  subgraph S3[" "]
    direction LR
    VAN{{courier van}}:::external -->|6 next morning| HOLD[(hold shelf)]:::store
  end
  S1 -->|3 slip for tomorrow's list| S2
  S2 -->|5 boxed for the van| S3
  style S1 fill:none,stroke:none
  style S2 fill:none,stroke:none
  style S3 fill:none,stroke:none

  class DESK internal-link
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| # | Step | Detail |
|---|---|---|
| 1-2 | the desk | [[Tamsin Vale]] takes the request and looks on the Eastside shelves first; a book on the shelf ends the request here |
| 3 | the slip | it joins the pick list the main branch builds each evening |
| 4 | the stacks | a clerk pulls the book; one the main branch does not hold comes from the loan network first |
| 5-6 | the van | boxed for the courier van, on the hold shelf the next morning |

**Redrawn on 2026-12-16:** three rows instead of one wide line, so it fits a note; the loan network's detour moved to the table and to [[2a What happens when a visitor asks for a book that is not on the shelf|2a]]; the slip is step 3's label, not a box.
