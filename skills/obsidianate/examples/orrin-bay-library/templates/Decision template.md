---
tags: ["eastside/decision"]
id: ""
what: ""
owner: ""
send_to: ""
waits_on: []
blocks: []
done: false
outcome: ""
---
# D-nn Words that say what is decided

**Agent rule:** what a reader must do or never do until this decision is closed.

**Question for <person>:** the choice, in one sentence, with the options' letters.

## Options

1. **A, the first option: recommended.** Why, in one line.
2. **B, the second option: not yet taken.** Why not, in one line.

Copy this note into `decisions/` and fill every property; `outcome` stays empty until the decision closes. `tools/derive.py` writes `blocks`. Never edit the template in place.
