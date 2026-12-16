---
tags: ["eastside/diagram"]
what: "the calls from a visitor's question at the desk to the book on the hold shelf"
---
# What happens when a visitor asks for a book that is not on the shelf?

Tamsin checks the shelves first; only a missing book becomes a slip for the main branch, which is filled the next morning. The wider picture is [[1a Which way does a book request travel]].

*Figure 2a: who calls whom, in order. Numbers are the steps in the table below; dashed arrows are a look-up or a reply that comes later.*

```mermaid
sequenceDiagram
  autonumber
  box rgba(168,85,247,0.2) visitor
    participant V as visitor
  end
  box rgba(249,115,22,0.2) team
    participant D as Tamsin Vale
    participant M as main branch
  end
  V->>D: asks for a title
  D->>D: not on the shelves
  D->>M: slip for tomorrow's list
  opt not in the stacks
    M->>M: asks the loan network
  end
  M-->>D: van to the hold shelf
  D-->>V: rings or texts
  V->>D: collects with a card
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| # | Step | Detail |
|---|---|---|
| 1-2 | the desk checks | catalogue first, then the shelves; most requests end here, the book handed over at once with no slip |
| 3 | a slip is written | one title, the visitor's card number and a phone number, kept by [[Tamsin Vale]]; the main branch builds the pick list each evening from all slips, and a clerk pulls the book by the shelf mark on the slip |
| 4 | not held at the main branch | the loan network ships it to the main branch, about ten days |
| 5 | the van | the same run that carries the first books in [[T-05 Move the first books from the main branch]]; it delivers to the hold shelf, kept for seven days |
| 6-7 | the visitor is told and collects | a call or a text, then the card at the desk |

**Redrawn on 2026-12-16:** three participants instead of ten, so it fits a note: the slip, the stores and the van are in the steps' words; the book that is on the shelf is a row in the table, not a branch.
