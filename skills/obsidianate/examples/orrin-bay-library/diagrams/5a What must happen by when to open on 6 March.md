---
tags: ["eastside/diagram"]
what: "the dates of the finished steps and the latest dates of the open steps that still allow the 2027-03-06 opening"
---
# What must happen by when to open on 6 March?

Working back from the opening, the shelving order must go by 15 January, so the corner's place is needed about a week earlier.

*Figure 5a: done steps show their real dates. Open steps show the latest dates that still open on 2027-03-06, worked back from it; they are not dates stored in the tasks. Bars that start `after` another follow its `waits_on`. The 8 January date is this figure's own assumption: one week before the order must go.*

```mermaid
gantt
  title Opening on 2027-03-06: finished steps and the latest dates for the rest
  dateFormat YYYY-MM-DD
  axisFormat %d %b

  section Done
  T-01 lease signed            :done, t01, 2026-11-20, 1d
  T-02 plan drawn              :done, t02, after t01, 2026-12-10

  section Open
  D-02 corner placed           :active, d02, after t02, 2027-01-08
  T-04 shelving ordered        :t04, after d02, 2027-01-15
  Joiner lead time, 4 weeks    :lead, after t04, 28d
  T-03 shelving fitted         :t03, after lead, 2d
  T-06 labels printed          :milestone, t06, 2027-02-26, 0d
  T-05 first 4,000 books moved :crit, t05, 2027-02-27, 2027-03-05

  section Fixed dates
  Opening hours published      :milestone, pub, 2027-02-20, 0d
  Opening day                  :milestone, crit, open, 2027-03-06, 0d
```

> [!info]- Legend: colours and arrows
> ![[Diagram legend]]

| Bar | Date | Where it comes from |
|---|---|---|
| [[T-01 Sign the lease for Mill Lane\|T-01]], [[T-02 Measure the unit and draw the floor plan\|T-02]] | 2026-11-20, 2026-12-10 | the closed tasks |
| [[D-02 Where the children's corner goes\|D-02]] | by 2027-01-08 | assumed: a week before the order must go |
| [[T-04 Order the shelving\|T-04]] | by 2027-01-15 | the quote expires then ([[Shelving quote]]) |
| lead time, [[T-03 Fit the shelving in the reading room\|T-03]] | 4 weeks, then 2 days | delivery is 4 weeks after the order ([[Shelving quote]]); fitting takes two days |
| [[T-06 Print the shelf labels\|T-06]], [[T-05 Move the first books from the main branch\|T-05]] | 2027-02-26, the week before opening | the books wait on the fitted shelves and the labels |
| Hours published | 2027-02-20 | 14 days before opening, per [[REQ-01 Opening hours of a new branch]] |
