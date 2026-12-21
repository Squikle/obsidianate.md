---
tags: ["eastside/diagram"]
what: "which kinds of note point at which, how many on each side, and in which property each link is written"
---
# Which notes point at which?

A person owns many tasks and decisions; an item waits on any number of other items; and each link is written in one note only. The properties are listed in [[How to edit this vault#Properties]].

*Figure 3a: the kinds of note in this vault. A line is one relation and its label is the property that holds it; the crow's foot is "many", the double bar "exactly one", the circle "or none". The table says which note writes each link.*

```mermaid
erDiagram
  direction TB

  PERSON ||--o{ TASK : owner
  PERSON ||--o{ DECISION : owner
  TASK }o--o{ TASK : waits_on
  TASK }o--o{ DECISION : waits_on
  DECISION }o--o{ TASK : waits_on
  MEASUREMENT ||--|| RAW_FILE : raw
  CHANGE }o--o{ TASK : notes
  CHANGE }o--o{ DECISION : notes
  CHANGE }o--o{ MEASUREMENT : notes

  PERSON {
    text what
    text role
  }
  TASK {
    text id PK
    text what
    checkbox done
  }
  DECISION {
    text id PK
    text what
    checkbox done
    text outcome
  }
  MEASUREMENT {
    text id PK
    text what
  }
  CHANGE {
    date date
    text kind
    text why
  }
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| Line | Written in | Why there |
|---|---|---|
| `owner` | the task or decision | each item has exactly one [[Glossary\|owner]], so the single link sits on the "many" side |
| `waits_on` | the item that waits | it holds the reason for this pair; the reverse list `blocks` is written by `tools/derive.py` and never by hand |
| `raw` | the measurement | the summary points at its raw file; the raw file never changes |
| `notes` | the change note | an old entry is never edited, so the entry names what it touched |
