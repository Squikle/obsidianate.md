# Rules for agents working in the Eastside library vault

Read this file first, then [[README]]. The vault holds what the Eastside opening needs: tasks, decisions with their reasons, measurements and who acts next.

## 1. Answer a question
1. Start at the router in [[README]]; open the one note it names.
2. State is in properties and the views of `bases/Work.base`, never in prose. A note's own words about "waiting" are not a source.
3. For a decision, read its **Agent rule** first. Never re-propose an option marked "not taken".
4. Official wording lives in `requirements/`. Quote it verbatim with its source; never paraphrase it in another note, and never replace it with a summary or a diagram.
5. Numbers come from `M-nn` notes, which link their raw file. Cite notes as `[[links]]`. Say "not in the vault" rather than guess.

## 2. Change the vault
1. Load the obsidianate skill first (`skills/obsidianate/SKILL.md` in the skill's repo) and do the whole change by it.
2. A new note starts from its type's template in `templates/`: copy it, keep its properties and headings, then fill them in. A new type gets its template in the same change.
3. Edit in place: change the lines that changed, and keep each fact in one note.
4. Never edit what `tools/derive.py` writes: `blocks` lists and `reports/Status.md`.
5. Run `python3 tools/derive.py`, then the skill's `scripts/check_vault.py` on this folder. Both must be clean.
6. Add one note to `changelog/`, named `YYYY-MM-DD <title>`. Never edit an old entry; a correction is a new entry.
7. This folder is already a vault (`.obsidianate/vault.json`); never ask whether to rebuild it, and never offer the style again.

## 3. Close an item
Set `done: true`. For a decision also fill `outcome` with the answer and its source. Then run `tools/derive.py`. Status, "waits on" and "unblocks N" update by themselves.

## 4. What the vault holds
- **Holds:** stable facts with a source, decisions with options, measurements with raw files, and each open item's owner and next hand-off.
- **Does not hold:** chat drafts, today's gossip, who is late. Link the source instead.
- **Never write** a visitor's name or card number. Use counts.

## 5. Who to ask
Mira Thorne decides anything the notes do not settle. Put the question in the change note, not in a guess.
