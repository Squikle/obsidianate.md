#!/usr/bin/env python3
"""Write Obsidian notes and support files from a spec JSON file.

Usage:
  python3 emit_notes.py VAULT SPEC.json [--dry-run] [--force]

Stdlib only. The spec format is in references/spec-format.md.

Safety rules:
- A path that exists and was not written by an earlier run is skipped.
- A path written by an earlier run, and changed since (for example, a kanban
  drag in Obsidian), is skipped.
- --force overwrites in both cases.
- JSON entries with "merge": true are merged into the existing file.
The manifest of written files is VAULT/.obsidianate/manifest.json.
"""
import argparse
import hashlib
import json
import os
import re
import sys

MANIFEST = os.path.join(".obsidianate", "manifest.json")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?)?$")
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
BAD_NAME_CHARS = set('\\:*?"<>|#^[]')


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def scalar(value, where):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        if DATE_RE.match(value):
            return value
        # A JSON string is a valid YAML double-quoted scalar.
        return json.dumps(value, ensure_ascii=False)
    raise ValueError(f"{where}: unsupported value type {type(value).__name__}")


def frontmatter(props, where):
    lines = []
    for key, value in props.items():
        if not KEY_RE.match(key):
            raise ValueError(f"{where}: property key {key!r} must match {KEY_RE.pattern}")
        if isinstance(value, dict):
            raise ValueError(f"{where}: property {key!r} is an object; Obsidian properties must be flat")
        if isinstance(value, list):
            if not value:
                lines.append(f"{key}: []")
                continue
            lines.append(f"{key}:")
            for item in value:
                if isinstance(item, (list, dict)):
                    raise ValueError(f"{where}: property {key!r} has a nested list or object")
                lines.append(f"  - {scalar(item, where)}")
        else:
            text = scalar(value, where)
            lines.append(f"{key}: {text}" if text else f"{key}:")
    return "---\n" + "\n".join(lines) + "\n---\n"


def deep_merge(old, new):
    if isinstance(old, dict) and isinstance(new, dict):
        out = dict(old)
        for k, v in new.items():
            out[k] = deep_merge(old[k], v) if k in old else v
        return out
    if isinstance(old, list) and isinstance(new, list):
        return old + [v for v in new if v not in old]
    return new


def safe_rel(path, where):
    norm = os.path.normpath(path)
    if os.path.isabs(path) or norm.startswith("..") or norm == ".":
        raise ValueError(f"{where}: path {path!r} must be relative and inside the vault")
    base = os.path.basename(norm)
    stem = base.rsplit(".", 1)[0] if "." in base else base
    bad = sorted(BAD_NAME_CHARS & set(stem))
    if bad and not norm.startswith(".obsidian"):
        raise ValueError(f"{where}: file name {base!r} has characters that break links: {' '.join(bad)}")
    return norm.replace(os.sep, "/")


def build(spec, vault):
    """Return a list of (relpath, content, is_merge)."""
    out = []
    for i, note in enumerate(spec.get("notes", [])):
        where = f"notes[{i}]"
        rel = safe_rel(note["path"], where)
        if not rel.endswith(".md"):
            raise ValueError(f"{where}: note path must end with .md")
        body = note.get("body", "")
        if not body.endswith("\n"):
            body += "\n"
        props = note.get("properties") or {}
        content = (frontmatter(props, where) if props else "") + body
        out.append((rel, content, False))
    for i, f in enumerate(spec.get("files", [])):
        where = f"files[{i}]"
        rel = safe_rel(f["path"], where)
        if "json" in f:
            data = f["json"]
            merge = bool(f.get("merge"))
            if merge and os.path.exists(os.path.join(vault, rel)):
                with open(os.path.join(vault, rel), encoding="utf-8") as fh:
                    data = deep_merge(json.load(fh), data)
            content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
            out.append((rel, content, merge))
        elif "content" in f:
            content = f["content"] if f["content"].endswith("\n") else f["content"] + "\n"
            out.append((rel, content, False))
        else:
            raise ValueError(f"{where}: needs 'content' or 'json'")
    seen = set()
    for rel, _, _ in out:
        if rel in seen:
            raise ValueError(f"duplicate path in spec: {rel}")
        seen.add(rel)
    return out


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vault")
    ap.add_argument("spec")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    vault = os.path.abspath(args.vault)
    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    try:
        items = build(spec, vault)
    except (ValueError, KeyError) as e:
        print(f"SPEC ERROR {e}")
        return 1

    mpath = os.path.join(vault, MANIFEST)
    manifest = {}
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as fh:
            manifest = {k.replace("\\", "/"): v for k, v in json.load(fh).items()}

    counts = {"create": 0, "update": 0, "unchanged": 0, "skip": 0}
    for rel, content, is_merge in items:
        full = os.path.join(vault, rel)
        action, reason = "create", ""
        if os.path.exists(full):
            with open(full, encoding="utf-8") as fh:
                current = fh.read()
            if current == content:
                action = "unchanged"
            elif is_merge or args.force:
                action = "update"
            elif rel not in manifest:
                action, reason = "skip", "exists and was not written by this tool (use --force)"
            elif manifest[rel] != sha(current):
                action, reason = "skip", "edited since the last run (merge by hand or use --force)"
            else:
                action = "update"
        counts[action] += 1
        if action != "unchanged":
            print(f"{action.upper():9} {rel}" + (f"  -- {reason}" if reason else ""))
        if action in ("create", "update") and not args.dry_run:
            os.makedirs(os.path.dirname(full) or vault, exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)
        if action in ("create", "update", "unchanged"):
            manifest[rel] = sha(content)

    # Warn about bare-name link ambiguity: two .md files with the same name.
    names = {}
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for f in files:
            if f.endswith(".md"):
                names.setdefault(f.lower(), []).append(os.path.relpath(os.path.join(root, f), vault).replace(os.sep, "/"))
    for rel, _, _ in items:
        same = names.get(os.path.basename(rel).lower(), [])
        if len(same) > 1:
            print(f"WARN      {rel}: same file name as {', '.join(p for p in same if p != rel)}; "
                  "bare [[links]] are ambiguous, use [[folder/name]]")

    if not args.dry_run:
        os.makedirs(os.path.dirname(mpath), exist_ok=True)
        with open(mpath, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(manifest, fh, indent=2, sort_keys=True)
            fh.write("\n")
    print(("DRY RUN " if args.dry_run else "") + ", ".join(f"{k}: {v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
