---
tags: ["eastside/diagram"]
what: ""
---
# A question that the diagram answers

One line: the answer. Zoom out to the wider diagram with a link.

*Figure 2x: who calls whom, in order. Numbers are the steps in the table below.*

```mermaid
sequenceDiagram
  autonumber
  box rgba(168,85,247,0.2) person
    participant P as a person
  end
  box rgba(249,115,22,0.2) actor
    participant A as an actor
  end
  box rgba(59,130,246,0.2) step
    participant B as a note or step
  end
  box rgba(34,197,94,0.2) store
    participant S as a store
  end
  box rgba(100,116,139,0.2) outside
    participant X as someone outside
  end
  P->>A: a call
  A->>B: a call
  B-->>S: a read, or a reply that comes later
  opt only sometimes
    A->>X: an extra call
  end
  alt this case
    A->>A: a self-call
  else the other case
    A->>S: another call
  end
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| # | Step | Detail |
|---|---|---|
| 1 | the first call | what it carries; a link to the note it names |

Copy this note into `diagrams/`. Name it by its zoom number and its question without the question mark (`2b How a …`). Use the same five box colours as the flowchart. Never edit the template in place.
