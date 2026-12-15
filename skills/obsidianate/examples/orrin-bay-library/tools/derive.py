#!/usr/bin/env python3
"""Write what nobody should type by hand, and check the rules a view cannot.

Run from the vault root:  python3 tools/derive.py

1. `blocks` on every task and decision: the items that wait on it (the reverse of `waits_on`).
2. reports/Status.md: the open work as one plain-Markdown table, for readers without Obsidian.

Prints one WARN line per broken rule and exits 1 if there is any. Stdlib only.
State (done, status, counts) is never written here: the bases compute it live.
"""
import json
import os
import re
import sys
from urllib.parse import quote

FOLDERS = ("tasks", "decisions")
LINK = re.compile(r"^\[\[([^\]|#]+)(?:\|[^\]]*)?\]\]$")
WARN = []


def parse(path):
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---\n"):
        return None, text
    end = text.index("\n---", 4)
    props = {}
    for line in text[4:end].split("\n"):
        m = re.match(r"^([\w-]+):\s*(.*)$", line)
        if m:
            try:
                props[m.group(1)] = json.loads(m.group(2)) if m.group(2) else ""
            except ValueError:
                props[m.group(1)] = m.group(2)
    return props, text


def name_of(link):
    m = LINK.match(str(link))
    return m.group(1) if m else None


def short(link):
    return name_of(link) or str(link)


def load():
    items = {}
    for folder in FOLDERS:
        for fn in sorted(os.listdir(folder)):
            if fn.endswith(".md") and not fn.startswith("All "):
                props, text = parse(os.path.join(folder, fn))
                items[fn[:-3]] = dict(folder=folder, props=props or {}, text=text)
    return items


def write_blocks(items):
    blocks = {n: [] for n in items}
    for n, it in items.items():
        for w in it["props"].get("waits_on") or []:
            if name_of(w) not in items:
                WARN.append(f"{n}: waits_on {w} is not a task or decision")
            else:
                blocks[name_of(w)].append(f"[[{n}]]")
    for n, it in items.items():
        line = "blocks: " + json.dumps(sorted(blocks[n]), ensure_ascii=False)
        text = it["text"]
        if re.search(r"^blocks:.*$", text, re.M):
            new = re.sub(r"^blocks:.*$", lambda m: line, text, count=1, flags=re.M)
        else:
            new = re.sub(r"^(waits_on:.*)$", lambda m: m.group(1) + "\n" + line, text, count=1, flags=re.M)
        if new != text:
            with open(os.path.join(it["folder"], n + ".md"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new)
            it["text"] = new
        it["props"]["blocks"] = sorted(blocks[n])


def check(items):
    people = {fn[:-3] for fn in os.listdir("people")}
    for n, it in items.items():
        p = it["props"]
        if name_of(p.get("owner", "")) not in people:
            WARN.append(f"{n}: owner is not a note in people/")
        if not p.get("done") and not p.get("send_to"):
            WARN.append(f"{n}: an open item needs send_to (a person's note, plain text, or nobody)")
        if p.get("send_to") and name_of(p["send_to"]) and name_of(p["send_to"]) not in people:
            WARN.append(f"{n}: send_to {p['send_to']} is not a note in people/")
        if p.get("done") and it["folder"] == "decisions" and not p.get("outcome"):
            WARN.append(f"{n}: a closed decision needs an outcome")


def status(items):
    open_items = {n: it for n, it in items.items() if not it["props"].get("done")}

    def open_waits(it):
        return [name_of(w) for w in it["props"].get("waits_on") or [] if name_of(w) in open_items]

    def counts(n):
        reached = [b for b in open_items if n in open_waits(open_items[b])]
        return len([b for b in reached if open_waits(open_items[b]) == [n]]), len(reached)

    rows = []
    for n, it in open_items.items():
        unblocks, reaches = counts(n)
        rows.append((-unblocks, -reaches, n, it, unblocks))
    out = ["# Status", "",
           "The open work, most useful to close first. Written by `tools/derive.py`; edit the notes, not this file.", "",
           "| Item | Kind | Owner | Send to | Waits on (open) | Blocker's owner | Unblocks |",
           "|---|---|---|---|---|---|---:|"]
    for _, _, n, it, unblocks in sorted(rows, key=lambda r: r[:3]):
        p = it["props"]
        link = lambda t: f"[{t}](../{open_items[t]['folder']}/{quote(t)}.md)"
        waits = ", ".join(link(w) for w in open_waits(it)) or "none"
        owners = ", ".join(short(open_items[w]["props"]["owner"]) for w in open_waits(it)) or "none"
        out.append(f"| {link(n)} | {it['folder'][:-1]} | {short(p['owner'])} | {short(p['send_to'])} | {waits} | {owners} | {unblocks} |")
    closed = [(n, it) for n, it in sorted(items.items()) if it["folder"] == "decisions" and it["props"].get("done")]
    out += ["", "## Closed decisions", "", "| Decision | Outcome |", "|---|---|"]
    out += [f"| [{n}](../decisions/{quote(n)}.md) | {it['props'].get('outcome', '')} |" for n, it in closed]
    with open("reports/Status.md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    items = load()
    write_blocks(items)
    check(items)
    status(items)
    for w in WARN:
        print("WARN " + w)
    print(f"derived: {len(items)} items, {len(WARN)} warnings")
    sys.exit(1 if WARN else 0)
