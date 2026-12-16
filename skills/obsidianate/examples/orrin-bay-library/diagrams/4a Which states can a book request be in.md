---
tags: ["eastside/diagram"]
what: "the status values of a book request slip and the moves between them"
---
# Which states can a book request be in?

A slip moves forward only; a book that is not in the stacks takes a detour through the loan network; and exactly two states end it. The way it travels is in [[1a Which way does a book request travel]].

*Figure 4a: the status values a request slip can take. A state is a value, an arrow is a move that is allowed, and the colour is where the slip is. A move that is not drawn is not allowed. The two boxes are the two halves of a request: when the first reaches its end, the second starts. The words on the moves are in the table.*

```mermaid
stateDiagram-v2
  classDef desk fill:#f9731633,stroke:#f97316
  classDef main fill:#3b82f633,stroke:#3b82f6
  classDef shelf fill:#22c55e33,stroke:#22c55e
  classDef outside fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3

  state "asked at the desk" as asked
  state "on tomorrow's list" as listed
  state "pulled from the stacks" as pulled
  state "asked of the loan network" as network
  state "on the van" as van
  state "on the hold shelf" as held
  state "collected" as collected
  state "sent back unclaimed" as returned

  state "the slip is filled" as FILL {
    direction LR
    [*] --> asked
    asked --> listed
    listed --> pulled
    listed --> network
    pulled --> [*]
    network --> [*]
  }
  state "the book comes back" as BACK {
    direction LR
    [*] --> van
    van --> held
    held --> collected
    held --> returned
    collected --> [*]
    returned --> [*]
  }
  [*] --> FILL
  FILL --> BACK
  BACK --> [*]

  class asked desk
  class listed,pulled main
  class held shelf
  class network,van outside
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| State | Where the slip is | Moved on by |
|---|---|---|
| asked at the desk | Eastside desk | [[Tamsin Vale]] writes the slip |
| on tomorrow's list, pulled | main branch | the pick list; a book not in the stacks is asked of the loan network |
| asked of the loan network, on the van | outside the library | the network, then the courier |
| on the hold shelf | Eastside hold shelf | the visitor, or the seven-day limit (an example value for this invented library) |

**Redrawn on 2026-12-16:** two rows, one per half of a request, instead of one wide line, so it fits a note; the words on the moves moved to the table.
