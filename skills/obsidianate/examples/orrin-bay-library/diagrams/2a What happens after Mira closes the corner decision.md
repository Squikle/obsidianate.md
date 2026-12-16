---
tags: ["eastside/diagram"]
what: "the calls between people, notes and the joiner from the corner decision to a signed order"
---
# What happens after Mira closes the corner decision?

The decision frees two tasks at once. The shelving order goes to Mira to sign before it goes to the joiner. The wider picture is [[1a Which steps get the books onto the shelves]].

*Figure 2a: who calls whom, in order. Numbers are the steps in the table below; dashed arrows are status that updates by itself or a reply that comes later.*

```mermaid
sequenceDiagram
  autonumber
  box rgba(249,115,22,0.2) team
    participant M as Mira Thorne
    participant J as Joss Alder
    participant T as Tamsin Vale
  end
  box rgba(59,130,246,0.2) notes
    participant D as D-02 corner decision
    participant O as T-04 shelving order
    participant L as T-06 shelf labels
  end
  box rgba(100,116,139,0.2) outside
    participant Q as Kettle and Plane Joinery
  end
  M->>D: close with the outcome
  D-->>O: can start
  D-->>L: can start
  J->>O: prepare the order from the quote
  opt quote older than its valid-until date
    J->>Q: ask for a new quote
  end
  J->>M: order to sign
  M->>M: check the total against the quote
  alt Mira signs
    J->>Q: send the order
    Q-->>J: bays in four weeks
  else Mira holds it
    M->>D: reopen the question
  end
  T->>L: print the labels
  L-->>J: sheets for the fitting
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| # | Step | Detail |
|---|---|---|
| 1 | Mira closes [[D-02 Where the children's corner goes]] | she sets `done` and the outcome; no one edits the tasks |
| 2-3 | the tasks can start | [[T-04 Order the shelving]] and [[T-06 Print the shelf labels]] showed "waits" and now "can start", live |
| 5 | a new quote | only if the old one has passed its date; the current one is the [[Shelving quote]], valid until 2027-01-15 |
| 7 | Mira checks the total | £6,840 in the quote, against the budget she holds |
| 8-9 | the order goes out | the joiner's lead time is four weeks, which sets the date of [[T-03 Fit the shelving in the reading room]] |
| 10 | she holds it | the decision reopens; nothing is ordered |
| 11-12 | the labels | Tamsin prints; Joss fixes them when he fits the shelving |
