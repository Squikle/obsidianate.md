---
tags: ["eastside/diagram"]
what: ""
twin: ""
cssclasses: [full-chart-tall]
---
# Every part and arrow, top to bottom

**Every box and every arrow on one chart.** Scroll down to follow an arrow. For a quick look, read the overview, `0a`.

*Figure 0b: one line saying what the chart shows.*

```mermaid
flowchart TB
  classDef step fill:#3b82f633,stroke:#3b82f6
  classDef store fill:#22c55e33,stroke:#22c55e

  A[a part]:::step --> S[(a store)]:::store
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

Copy this note as `0b <subject> top to bottom`, the source, and fill `twin` with a link to `0c <subject> left to right`. The vault's build writes `0c` from it with `flowchart LR`. Give `0c` `cssclasses: [full-chart-wide]` and the first line "Scroll sideways to follow an arrow.": the tall twin fits the pane's width and scrolls down, the wide one fits its frame's height and scrolls sideways (the full-chart rules in `vault-style.css`). Never edit the template in place.
