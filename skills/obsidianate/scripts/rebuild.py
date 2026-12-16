#!/usr/bin/env python3
"""Ask once, back up, check and restore when a folder's existing docs are rebuilt as notes; offer the style once.

Usage:
  python3 rebuild.py status  VAULT                 whether to ask "keep or rebuild" and to offer the style, from the marker
  python3 rebuild.py mark    VAULT keep|built      record the answer (rebuild is recorded by backup)
  python3 rebuild.py mark    VAULT style-on|style-off   record the answer to the style offer
  python3 rebuild.py backup  VAULT                 copy every original file, byte for byte, before any write
  python3 rebuild.py check   VAULT                 list what the rebuilt notes lost; exit 1 while anything is listed
  python3 rebuild.py restore VAULT                 put the originals back exactly, then prove it

Stdlib only. The marker is VAULT/.obsidianate/vault.json; the backup is VAULT/.obsidianate/originals/<date>/,
a dot-folder that Obsidian does not index, with its own .gitignore so git leaves it out.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

STATE = ".obsidianate"
MARKER = os.path.join(STATE, "vault.json")
MANIFEST = os.path.join(STATE, "manifest.json")
ORIGINALS = os.path.join(STATE, "originals")
LISTING = "originals.json"
SKIP_DIRS = {".git", STATE, ".trash", "node_modules"}
DOC_EXT = (".md", ".mdx", ".markdown")
WIKILINK = re.compile(r"!?\[\[([^\]|#]*)(?:#[^\]|]*)?(?:\\?\|([^\]]*))?\]\]")
MDLINK = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
LIST_MARK = re.compile(r"^(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|>\s*(?:\[![^\]]*\][+-]?\s*)?)+")


def sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def walk(vault, with_config=True):
    """Every file of the vault, relative, without the skill's state, git, the trash and (optionally) .obsidian."""
    for root, dirs, files in os.walk(vault):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and (with_config or not d.startswith(".")))
        for f in sorted(files):
            yield os.path.relpath(os.path.join(root, f), vault).replace(os.sep, "/")


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)
        fh.write("\n")


def today():
    return datetime.date.today().isoformat()


def link_key(target):
    target = target.replace("%20", " ").split("#")[0].rstrip("/")
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
        return target
    name = target.rsplit("/", 1)[-1]
    for ext in DOC_EXT:
        if name.lower().endswith(ext):
            name = name[: -len(ext)]
    return name.casefold()


def normalize(text):
    """Text as the check compares it: links read as their words, no emphasis or quotes, one space, one case."""
    text = text.replace("\\|", "|")
    text = WIKILINK.sub(lambda m: m.group(2) or m.group(1).rsplit("/", 1)[-1], text)
    text = MDLINK.sub(lambda m: m.group(1), text)
    text = re.sub(r"[*_`~=\"]", "", text)
    return re.sub(r"\s+", " ", text).strip().casefold()


def cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return frozenset(c for c in (normalize(p) for p in parts) if c)


def units(text):
    """What a doc holds: its prose and list lines, frontmatter lines, code lines, table rows and links. Headings are structure."""
    found, fence, lines = [], False, text.split("\n")
    in_front = bool(lines) and lines[0].strip() == "---"
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if in_front and number > 1 and line == "---":
            in_front = False
            continue
        for m in WIKILINK.finditer(line):
            if m.group(1):
                found.append((number, "link", link_key(m.group(1))))
        for m in MDLINK.finditer(line):
            if not m.group(2).startswith("#"):
                found.append((number, "link", link_key(m.group(2))))
        if line.startswith("```") or line.startswith("~~~"):
            fence = not fence
            continue
        if not line or (number == 1 and in_front) or (line.startswith("#") and not fence):
            continue
        if line.startswith("|") and not fence:
            if not re.fullmatch(r"\|?[\s:|-]+\|?", line):
                found.append((number, "row", cells(line)))
            continue
        words = normalize(line if fence else LIST_MARK.sub("", line))
        if re.search(r"\w", words):
            found.append((number, "text", words))
    return found


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def docs_status(vault, marker):
    if marker.get("docs"):
        return f"ANSWERED {marker['docs']} on {marker.get('decided')}: do not ask; go on"
    if os.path.exists(os.path.join(vault, MANIFEST)):
        return "BUILT by an earlier run: do not ask; record it with `rebuild.py mark VAULT built`"
    docs = [p for p in walk(vault, with_config=False) if p.lower().endswith(DOC_EXT)]
    if not docs:
        return "NEW: no docs yet, nothing to ask; record it with `rebuild.py mark VAULT built` after the first emit"
    return f"ASK: {len(docs)} docs in {vault} that this skill did not make: keep them, or rebuild them as notes"


def style_status(marker):
    if marker.get("style"):
        return f"STYLE answered {marker['style']} on {marker.get('style_decided')}: do not offer it again"
    return "OFFER STYLE: offer the vault style (references/vault-style.md) once; record `rebuild.py mark VAULT style-on` or `style-off`"


def cmd_status(vault):
    marker = load(os.path.join(vault, MARKER), {})
    print(docs_status(vault, marker))
    print(style_status(marker))
    return 0


def cmd_mark(vault, answer):
    path = os.path.join(vault, MARKER)
    marker = load(path, {})
    if answer.startswith("style-"):
        marker.update({"style": answer[len("style-"):], "style_decided": today()})
    else:
        marker.update({"docs": answer, "decided": today()})
    save(path, marker)
    print(f"MARKED {answer} in {MARKER}")
    return 0


def cmd_backup(vault):
    base = os.path.join(vault, ORIGINALS, today())
    target, n = base, 1
    while os.path.exists(target):
        n += 1
        target = f"{base}-{n}"
    files = {}
    for rel in walk(vault):
        dest = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(vault, rel), dest)
        shutil.copystat(os.path.join(vault, rel), dest)
        files[rel] = sha_file(os.path.join(vault, rel))
        if sha_file(dest) != files[rel]:
            print(f"ERROR     {rel}: the copy differs from the original; nothing else is written")
            return 1
    with open(os.path.join(target, ".gitignore"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# The originals stay out of git, which already holds them.\n*\n")
    dirs = sorted({os.path.dirname(rel) for rel in files} - {""})
    for root, subdirs, _ in os.walk(vault):
        subdirs[:] = [d for d in subdirs if d not in SKIP_DIRS]
        dirs.extend(os.path.relpath(os.path.join(root, d), vault).replace(os.sep, "/") for d in subdirs)
    save(os.path.join(target, LISTING), {"made": today(), "files": files, "dirs": sorted(set(dirs))})
    rel_target = os.path.relpath(target, vault).replace(os.sep, "/")
    marker = load(os.path.join(vault, MARKER), {})
    marker.update({"docs": "rebuild", "decided": today(), "originals": rel_target})
    save(os.path.join(vault, MARKER), marker)
    print(f"backed up: {len(files)} files to {rel_target}, every copy identical")
    return 0


def backup_dir(vault):
    marker = load(os.path.join(vault, MARKER), {})
    rel = marker.get("originals")
    if not rel or not os.path.exists(os.path.join(vault, rel, LISTING)):
        print("ERROR     no backup recorded in .obsidianate/vault.json")
        return None
    return os.path.join(vault, rel)


def cmd_check(vault):
    backup = backup_dir(vault)
    if not backup:
        return 1
    listed = load(os.path.join(backup, LISTING), {})["files"]
    manifest = load(os.path.join(vault, MANIFEST), {})
    now = [p for p in walk(vault, with_config=False)]
    notes = [p for p in now if p.lower().endswith(DOC_EXT)]
    texts = {p: normalize(read(os.path.join(vault, p))) for p in notes}
    raw = {p: read(os.path.join(vault, p)) for p in notes}
    haystack = " \u00b6 ".join(texts.values())
    rows = [cells(line) for t in raw.values() for line in t.split("\n") if line.strip().startswith("|")]
    links = {k for t in raw.values() for _, kind, k in units(t) if kind == "link"}
    links.update(link_key(p) for p in now)
    hashes = {sha_file(os.path.join(vault, p)) for p in now}
    missing = leftover = total = 0
    for rel, digest in listed.items():
        if rel.startswith("."):
            continue
        if not rel.lower().endswith(DOC_EXT):
            total += 1
            if digest not in hashes:
                missing += 1
                print(f"MISSING   {rel}: no identical copy of this file is in the vault")
            continue
        found = units(read(os.path.join(backup, rel)))
        here = os.path.join(vault, rel)
        if os.path.exists(here) and sha_file(here) == digest:
            others = " \u00b6 ".join(t for p, t in texts.items() if p != rel)
            words = [unit for _, kind, unit in found if kind == "text"]
            if words and all(unit in others for unit in words):
                leftover += 1
                print(f"LEFTOVER  {rel}: unchanged, and its text is also in the rebuilt notes; take this copy out")
        for number, kind, unit in found:
            total += 1
            present = (unit in haystack if kind == "text" else
                       any(unit <= row for row in rows) if kind == "row" else unit in links)
            if not present:
                missing += 1
                shown = " | ".join(sorted(unit)) if kind == "row" else unit
                print(f"MISSING   {rel}:{number} {kind} \"{shown[:120]}\"")
    print(f"originals: {len(listed)} files, {total} items; missing: {missing}, leftover: {leftover}")
    return 1 if missing or leftover else 0


def cmd_restore(vault):
    backup = backup_dir(vault)
    if not backup:
        return 1
    listed = load(os.path.join(backup, LISTING), {})["files"]
    manifest = load(os.path.join(vault, MANIFEST), {})
    for rel in walk(vault):
        if rel in listed:
            continue
        if rel in manifest and manifest[rel] == sha_file(os.path.join(vault, rel)):
            os.remove(os.path.join(vault, rel))
            manifest.pop(rel)
            print(f"REMOVED   {rel}: written by the rebuild, not edited since")
        else:
            print(f"KEPT      {rel}: not in the backup and changed by hand or made outside the skill; left in place")
    for rel in listed:
        os.makedirs(os.path.dirname(os.path.join(vault, rel)) or vault, exist_ok=True)
        shutil.copyfile(os.path.join(backup, rel), os.path.join(vault, rel))
        shutil.copystat(os.path.join(backup, rel), os.path.join(vault, rel))
        manifest.pop(rel, None)
    kept_dirs = set(load(os.path.join(backup, LISTING), {}).get("dirs", []))
    for root, dirs, files in os.walk(vault, topdown=False):
        rel_root = os.path.relpath(root, vault).replace(os.sep, "/")
        if root == vault or rel_root.split("/")[0] in SKIP_DIRS or rel_root in kept_dirs:
            continue
        if not os.listdir(root):
            os.rmdir(root)
    if manifest:
        save(os.path.join(vault, MANIFEST), manifest)
    elif os.path.exists(os.path.join(vault, MANIFEST)):
        os.remove(os.path.join(vault, MANIFEST))
    same = sum(sha_file(os.path.join(vault, rel)) == digest for rel, digest in listed.items())
    marker = load(os.path.join(vault, MARKER), {})
    marker.update({"docs": "keep", "restored": today()})
    save(os.path.join(vault, MARKER), marker)
    print(f"restored: {same} of {len(listed)} identical")
    return 0 if same == len(listed) else 1


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["status", "mark", "backup", "check", "restore"])
    ap.add_argument("vault")
    ap.add_argument("answer", nargs="?", choices=["keep", "built", "style-on", "style-off"])
    args = ap.parse_args()
    vault = os.path.abspath(args.vault)
    if args.command == "mark":
        if not args.answer:
            ap.error("mark needs keep, built, style-on or style-off")
        return cmd_mark(vault, args.answer)
    if args.answer:
        ap.error(f"{args.command} takes no answer")
    return {"status": cmd_status, "backup": cmd_backup, "check": cmd_check, "restore": cmd_restore}[args.command](vault)


if __name__ == "__main__":
    sys.exit(main())
