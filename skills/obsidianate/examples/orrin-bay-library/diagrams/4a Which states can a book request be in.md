---
tags: ["eastside/diagram"]
what: "the status values of a book request slip and the moves between them"
---
# Which states can a book request be in?

A slip moves forward only; a book that is not in the stacks takes a detour through the loan network; and exactly two states end it. The way it travels is in [[1a Which way does a book request travel]].

*Figure 4a: the status values a request slip can take. A state is a value, an arrow is a move that is allowed, and the colour is where the slip is. A move that is not drawn is not allowed.*

```mermaid
stateDiagram-v2
  direction LR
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

  [*] --> asked
  asked --> listed : slip joins the list
  listed --> pulled : in the stacks
  listed --> network : not in the stacks
  network --> van : ships, about ten days
  pulled --> van : boxed
  van --> held : next morning
  held --> collected : visitor collects
  held --> returned : not collected in seven days
  collected --> [*]
  returned --> [*]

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
| on tomorrow's list, pulled | main branch | the pick list |
| asked of the loan network, on the van | outside the library | the network, then the courier |
| on the hold shelf | Eastside hold shelf | the visitor, or the seven-day limit (an example value for this invented library) |
