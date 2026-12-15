---
tags: ["eastside/concept"]
what: "how the shelving, the labels and the first books reach the Eastside shelves, and who escalates to the town council"
---
# Opening flow

*Figure: the path from the corner decision to stocked shelves. Numbers 1 to 9 are the main flow, `L` is the labels, `E` is an escalation to the council. Each box with a note opens it.*

```mermaid
flowchart LR
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef actor fill:#f9731633,stroke:#f97316
  classDef store fill:#22c55e33,stroke:#22c55e
  classDef person fill:#a855f733,stroke:#a855f7
  classDef external fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3

  VIS([visitors]):::person
  COUNCIL{{Town council}}:::external
  JOINERY{{Kettle and Plane Joinery}}:::external
  MAINSTOCK[(main branch stock)]:::store

  subgraph EAST["Eastside branch"]
    MIRA(Mira Thorne):::actor
    JOSS(Joss Alder):::actor
    TAMSIN(Tamsin Vale):::actor
    subgraph SHELVING["shelving"]
      D02["D-02 Where the children's corner goes"]:::step
      T04[T-04 Order the shelving]:::step
      T03[T-03 Fit the shelving in the reading room]:::step
    end
    subgraph STOCKING["stocking"]
      T06[T-06 Print the shelf labels]:::step
      T05[T-05 Move the first books from the main branch]:::step
    end
    SHELVES[(Eastside shelves)]:::store
  end

  MIRA -->|1 closes| D02
  D02 -->|2 unblocks| T04
  JOSS -->|3 owns| T04
  T04 -->|4 order| JOINERY
  JOINERY -.->|5 bays, four weeks| T03
  T03 -->|6 shelves stand| SHELVES
  MAINSTOCK -.->|7 4,000 books| T05
  T05 -->|8 stocked| SHELVES
  VIS -.->|9 browse and borrow| SHELVES

  D02 -->|L1 layout| T06
  TAMSIN -->|L2 prints| T06
  T06 -->|L3 labels| T05

  MIRA ==>|E1 asks approval| COUNCIL
  COUNCIL -.->|E2 answers| MIRA

  class MIRA,JOSS,TAMSIN,D02,T04,T03,T06,T05 internal-link
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]
