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
  end
  box rgba(59,130,246,0.2) paper
    participant S as request slip
    participant P as pick list
  end
  box rgba(34,197,94,0.2) stores
    participant H as Eastside shelves
    participant K as closed stacks
    participant B as hold shelf
  end
  box rgba(100,116,139,0.2) outside
    participant C as courier van
    participant N as regional loan network
  end
  V->>D: asks for a title
  D->>D: checks the catalogue
  D-->>H: looks on the shelves
  alt the book is on the shelf
    D->>V: hands it over
  else it is not
    D->>S: writes the slip
    S->>P: joins tomorrow's list
    P-->>K: book pulled
    opt not in the closed stacks
      P->>N: asks for a loan
      N-->>C: ships to the main branch
    end
    P->>C: box for the van
    C->>B: delivers next morning
    D-->>V: rings or texts
    V->>B: collects with a card
  end
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| # | Step | Detail |
|---|---|---|
| 1-3 | the desk checks | catalogue first, then the shelves; most requests end here |
| 4 | on the shelf | handed over at once; no slip |
| 5-6 | a slip is written | one title, the visitor's card number and a phone number, kept by [[Tamsin Vale]]; the main branch builds the pick list each evening from all slips |
| 7 | the stacks | a clerk pulls the book; the shelf mark is on the slip |
| 8-9 | not held at the main branch | the loan network ships it to the main branch, about ten days |
| 10-11 | the van | the same run that carries the first books in [[T-05 Move the first books from the main branch]]; it delivers to the hold shelf, kept for seven days |
| 12-13 | the visitor is told and collects | a call or a text, then the card at the desk |
