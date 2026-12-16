#!/usr/bin/env python3
"""Static checks for an Obsidian vault: properties, links, embeds, Bases, Canvas, ids.

Usage:
  python3 check_vault.py VAULT [--all-errors]

Stdlib only. YAML is parsed with PyYAML when installed, else with `ruby -ryaml`.
When neither exists, YAML syntax is not checked and the summary says so.

Problems in files listed in VAULT/.obsidianate/manifest.json are ERRORs.
Problems in other files (pre-existing docs) are WARNs, unless --all-errors is set
or no manifest exists. Exit status is 1 when there is at least one ERROR.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

VIEW_TYPES = {"table", "cards", "list", "map", "kanban"}
SUMMARIES = {"Average", "Min", "Max", "Sum", "Range", "Median", "Stddev", "Earliest", "Latest",
             "Checked", "Unchecked", "Empty", "Filled", "Unique"}
NODE_TYPES = {"text", "file", "link", "group"}
SIDES = {"top", "right", "bottom", "left"}
WIKILINK_RE = re.compile(r"(!?)\[\[([^\[\]\n]+?)\]\]")
MDLINK_RE = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
BLOCK_RE = re.compile(r"(?:^|\s)\^([A-Za-z0-9-]+)\s*$")
FORMULA_REF_RE = re.compile(r"formula\.([A-Za-z_][A-Za-z0-9_]*)")
# Text outside the links of a property value, in words, up to which it reads as a label (an icon, a word, separators)
# meant to be a link; longer text is a sentence and stays text.
LINK_LABEL_WORDS = 3
YAML_ANCHOR_RE = re.compile(r"^\s*(?:-\s+)*(?:[^\s'\"#&*][^:#\n]*:\s+)?[&*][A-Za-z0-9_][\w-]*(?:\s|$)", re.M)


class Report:
    def __init__(self, owned, all_errors):
        self.owned, self.all_errors = owned, all_errors
        self.errors, self.warns = [], []

    def add(self, path, msg, severity="error"):
        if severity == "error" and not self.all_errors and self.owned is not None and path not in self.owned:
            severity = "warn"
        (self.errors if severity == "error" else self.warns).append(f"{path}: {msg}")


# ---------- YAML ----------
YAML_ENGINE = None


def yaml_engine():
    global YAML_ENGINE
    if YAML_ENGINE is None:
        try:
            import yaml  # noqa: F401
            YAML_ENGINE = "pyyaml"
        except ImportError:
            YAML_ENGINE = "ruby" if shutil.which("ruby") else "none"
    return YAML_ENGINE


def yaml_load(text):
    """Return (data, error). data is None when YAML could not be checked."""
    engine = yaml_engine()
    if engine == "pyyaml":
        import yaml
        try:
            return yaml.safe_load(text), None
        except yaml.YAMLError as e:
            return None, str(e).splitlines()[0]
    if engine == "ruby":
        code = ("require 'yaml'; require 'json'; require 'date'; "
                "d = YAML.safe_load($stdin.read, permitted_classes: [Date, Time], aliases: true); "
                "puts JSON.generate(d)")
        p = subprocess.run(["ruby", "-e", code], input=text, capture_output=True, text=True, encoding="utf-8")
        if p.returncode != 0:
            return None, (p.stderr.strip().splitlines() or ["YAML error"])[-1]
        return json.loads(p.stdout), None
    return None, None


# ---------- vault index ----------
def walk(vault):
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for f in files:
            if not f.startswith("."):
                yield os.path.relpath(os.path.join(root, f), vault).replace(os.sep, "/")


def resolve(name, files, here):
    """Resolve a wikilink target like Obsidian. Returns (path or None, ambiguous)."""
    if not name:
        return here, False
    # A dot does not mean an extension: "Release v1.5" links to "Release v1.5.md".
    for cand in (name + ".md", name):
        low = cand.lower()
        exact = [f for f in files if f.lower() == low]
        if exact:
            return exact[0], False
        hits = [f for f in files if f.lower().endswith("/" + low)]
        if hits:
            return sorted(hits, key=len)[0], len(hits) > 1
    return None, False


def norm_heading(h):
    h = re.sub(r"[#|^:\[\]%]", " ", h)
    return re.sub(r"\s+", " ", h).strip()


# ---------- markdown ----------
def split_frontmatter(text):
    if not text.startswith("---\n"):
        return None, text, 0
    end = text.find("\n---", 4)
    if end == -1:
        return None, text, 0
    after = text.find("\n", end + 4)
    after = len(text) if after == -1 else after + 1
    return text[4:end + 1], text[after:], text[:after].count("\n")


def parse_md(text):
    fm, body, _ = split_frontmatter(text)
    headings, blocks, bases, prose = [], set(), [], []
    fence, fence_lang, buf = None, "", []
    for line in body.split("\n"):
        stripped = line.strip()
        m = re.match(r"^(`{3,}|~{3,})\s*([\w-]*)", stripped)
        if fence is None and m:
            fence, fence_lang, buf = m.group(1), m.group(2).lower(), []
            continue
        if fence is not None:
            if stripped.startswith(fence) and stripped.strip("`~") == "":
                if fence_lang == "base":
                    bases.append("\n".join(buf))
                fence = None
            else:
                buf.append(line)
            continue
        hm = HEADING_RE.match(line)
        if hm:
            headings.append(hm.group(2))
        bm = BLOCK_RE.search(line)
        if bm:
            blocks.add(bm.group(1))
        prose.append(re.sub(r"`[^`\n]*`", "", line))
    return fm, headings, blocks, bases, "\n".join(prose)


# ---------- checks ----------
def check_links(path, text, files, md_info, base_views, rep):
    for m in WIKILINK_RE.finditer(text):
        inner = m.group(2).replace("\\|", "|")
        target = inner.split("|", 1)[0].strip()
        name, _, sub = target.partition("#")
        dest, ambiguous = resolve(name.strip(), files, path)
        label = f"[[{inner}]]"
        if dest is None:
            rep.add(path, f"unresolved link {label}")
            continue
        if ambiguous:
            rep.add(path, f"ambiguous link {label}; several files share the name, use [[folder/name]]", "warn")
        if not sub:
            continue
        if dest.endswith(".md") and dest in md_info:
            heads, blocks = md_info[dest]
            if sub.startswith("^"):
                if sub[1:] not in blocks:
                    rep.add(path, f"block ^{sub[1:]} not found in {dest} for {label}")
                continue
            for part in sub.split("#"):
                n = norm_heading(part)
                if any(norm_heading(h) == n for h in heads):
                    continue
                if any(norm_heading(h).lower() == n.lower() for h in heads):
                    rep.add(path, f"heading case differs for {label} in {dest}", "warn")
                else:
                    rep.add(path, f"heading '{part}' not found in {dest} for {label}")
        elif dest.endswith(".base"):
            views = base_views.get(dest)
            if views is not None and sub not in views:
                rep.add(path, f"view '{sub}' not found in {dest}; views: {', '.join(views) or 'none'}")
    for m in MDLINK_RE.finditer(text):
        url = m.group(1)
        if re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I):
            continue
        if url.startswith("#"):
            rep.add(path, f"anchor link ({url}) does not navigate in Obsidian; use [[#Heading]]", "warn")
            continue
        local = url.split("#", 1)[0]
        from urllib.parse import unquote
        rel = os.path.normpath(os.path.join(os.path.dirname(path), unquote(local)))
        if local and rel not in files:
            rep.add(path, f"markdown link to missing file {url}")


def cells(line):
    return re.sub(r"\\\|", "", line.strip()).strip("|").count("|") + 1


def check_tables(path, text, rep):
    """A row whose cell count differs from its header renders as a broken table: an unescaped `|` in a cell,
    inline code included, or a `[[note|alias]]` link, which needs `[[note\\|alias]]` inside a table."""
    _, body, offset = split_frontmatter(text)
    lines, fence, i = body.split("\n"), None, 0
    while i < len(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})", lines[i])
        if m:
            fence = None if fence and lines[i].strip().startswith(fence) else (fence or m.group(1))
        elif fence is None and lines[i].lstrip().startswith("|") and i + 1 < len(lines) \
                and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            want, j = cells(lines[i]), i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if cells(lines[j]) != want:
                    rep.add(path, f"line {offset + j + 1}: table row has {cells(lines[j])} cells, its header {want}; "
                                  "escape a | in a cell as \\| (also in [[note\\|alias]] links and inline code)")
                j += 1
            i = j
            continue
        i += 1


def check_ids(ids, parsed, rep):
    """Notes that carry an `id` property: unique, the file name starts with it, and prose links it.

    Only notes with an `id` are checked, and plain mentions only in notes that have frontmatter,
    so plain docs are never flagged.
    """
    for note_id, paths in sorted(ids.items()):
        if len(paths) > 1:
            rep.add(paths[0], f"id '{note_id}' is used by {len(paths)} notes: {', '.join(paths)}", "warn")
        for path in paths:
            name = os.path.splitext(os.path.basename(path))[0]
            if not name.startswith(note_id):
                rep.add(path, f"file name should start with its id '{note_id}'", "warn")
    if not ids:
        return
    pattern = re.compile(r"(?<![\w-])(" + "|".join(re.escape(i) for i in sorted(ids, key=len, reverse=True)) + r")(?![\w-])")
    for path, (fm, _, _, _, prose) in parsed.items():
        if fm is None:
            continue  # a plain doc has no frontmatter: never flagged
        for line in prose.split("\n"):
            if line.lstrip().startswith("#"):
                continue
            bare = MDLINK_RE.sub("", WIKILINK_RE.sub("", line))
            for m in pattern.finditer(bare):
                if path not in ids.get(m.group(1), []):
                    rep.add(path, f"id '{m.group(1)}' is plain text; link it: [[...|{m.group(1)}]]", "warn")
                    break


def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_strings(v)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from walk_strings(v)


def label_beside_link(value):
    """A property value a Base shows as text, though it reads as a link: a label beside one or more wikilinks.

    A Base links a value only when the whole value is one wikilink, so `"🔧 [[Fix login]]"` is text and
    `"[[Fix login|🔧 Fix login]]"` is a link. A sentence that holds links is prose and is not flagged."""
    if not isinstance(value, str) or not WIKILINK_RE.search(value) or WIKILINK_RE.fullmatch(value.strip()):
        return False
    if any(m.group(1) for m in WIKILINK_RE.finditer(value)):
        return False  # an embed, not a link
    rest = WIKILINK_RE.sub(" ", value)
    return len(re.findall(r"[^\s,;·/()]+", rest)) <= LINK_LABEL_WORDS


def check_frontmatter(path, fm, rep, prop_types, ids=None):
    for i, line in enumerate(fm.split("\n"), start=2):
        if re.match(r"^\s*(-\s+|[\w-]+:\s+)\[\[", line):
            rep.add(path, f"frontmatter line {i}: unquoted wikilink is read as a nested list; quote it: \"[[...]]\"")
    data, err = yaml_load(fm)
    if err:
        rep.add(path, f"frontmatter YAML error: {err}")
        return ""
    if data is None:
        return ""
    if not isinstance(data, dict):
        rep.add(path, "frontmatter is not a key/value map")
        return ""
    for key, value in data.items():
        kind = "list" if isinstance(value, list) else "empty" if value is None else type(value).__name__
        if isinstance(value, dict):
            rep.add(path, f"property '{key}' is a nested object; Obsidian cannot show or query it", "warn")
        if kind != "empty":
            prop_types.setdefault(key, {}).setdefault(kind, path)
        for item in value if isinstance(value, list) else [value]:
            if label_beside_link(item):
                rep.add(path, f"property '{key}': {item!r} shows as text in a Base; make it one wikilink with the "
                              f"text in its alias, as [[note|text]]", "warn")
    note_id = data.get("id")
    if ids is not None and isinstance(note_id, (str, int)) and str(note_id).strip():
        ids.setdefault(str(note_id).strip(), []).append(path)
    for tag in (data.get("tags") or []) if isinstance(data.get("tags"), list) else []:
        t = str(tag)
        if " " in t or t.startswith("#") or t.replace("/", "").isdigit():
            rep.add(path, f"tag '{t}' is invalid: no spaces, no leading #, needs a non-digit")
    return "\n".join(walk_strings(data))


def check_base(path, text, rep, label=""):
    where = f"{label}: " if label else ""
    data, err = yaml_load(text)
    if err:
        rep.add(path, f"{where}base YAML error: {err}")
        return None
    if data is None:
        return None
    if not isinstance(data, dict):
        rep.add(path, f"{where}base is not a YAML map")
        return None
    formulas = set((data.get("formulas") or {}).keys())
    for ref in sorted(set(FORMULA_REF_RE.findall(text))):
        if ref not in formulas:
            rep.add(path, f"{where}formula.{ref} is used but not defined in formulas")
    for key in (data.get("properties") or {}):
        if not re.match(r"^(note|formula|file)\.", str(key)):
            rep.add(path, f"{where}properties key '{key}' needs a note./formula./file. prefix or displayName is ignored")
    if "file.backlinks" in text:
        rep.add(path, f"{where}file.backlinks is slow and does not refresh; reverse the lookup with file.links or file.hasLink(this.file)", "warn")
    if YAML_ANCHOR_RE.search(text):
        rep.add(path, f"{where}YAML anchor or alias (&id001/*id001): readers see the alias, not the value; dump without aliases", "warn")
    custom = set((data.get("summaries") or {}).keys())
    views = data.get("views")
    if not isinstance(views, list) or not views:
        rep.add(path, f"{where}base has no views")
        return []
    names = []
    for i, v in enumerate(views):
        vn = str(v.get("name", f"views[{i}]")) if isinstance(v, dict) else f"views[{i}]"
        names.append(vn)
        if not isinstance(v, dict):
            rep.add(path, f"{where}view {i} is not a map")
            continue
        if v.get("type") not in VIEW_TYPES:
            rep.add(path, f"{where}view '{vn}' has type {v.get('type')!r}; core types: {', '.join(sorted(VIEW_TYPES))}", "warn")
        for s in v.get("sort") or []:
            if not isinstance(s, dict) or "property" not in s or s.get("direction") not in ("ASC", "DESC"):
                rep.add(path, f"{where}view '{vn}' sort entry {s!r} is silently ignored; use property + direction ASC|DESC")
        gb = v.get("groupBy")
        if gb is not None and (not isinstance(gb, dict) or "property" not in gb):
            rep.add(path, f"{where}view '{vn}' groupBy needs 'property'")
        if v.get("type") == "kanban":
            prop = str((gb or {}).get("property", "")) if isinstance(gb, dict) else ""
            if not prop:
                rep.add(path, f"{where}kanban view '{vn}' needs groupBy")
            elif prop.startswith("formula.") or (prop.startswith("file.") and prop != "file.folder"):
                rep.add(path, f"{where}kanban view '{vn}' groups by {prop}; cards cannot be dragged. Group by a note property", "warn")
        for prop, summ in (v.get("summaries") or {}).items():
            if summ not in SUMMARIES and summ not in custom:
                rep.add(path, f"{where}view '{vn}' summary {summ!r} for {prop} is not a default or defined summary")
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        rep.add(path, f"{where}duplicate view names {sorted(dupes)}; embeds by view name are ambiguous")
    return names


def check_canvas(path, text, files, rep):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        rep.add(path, f"canvas JSON error: {e}")
        return
    ids, node_ids = set(), set()
    for n in data.get("nodes", []):
        nid = n.get("id")
        if nid in ids:
            rep.add(path, f"duplicate id {nid}")
        ids.add(nid)
        node_ids.add(nid)
        for k in ("id", "type", "x", "y", "width", "height"):
            if k not in n:
                rep.add(path, f"node {nid} misses '{k}'")
        t = n.get("type")
        if t not in NODE_TYPES:
            rep.add(path, f"node {nid} has type {t!r}")
        need = {"text": "text", "file": "file", "link": "url"}.get(t)
        if need and need not in n:
            rep.add(path, f"{t} node {nid} misses '{need}'")
        if t == "file" and n.get("file") and n["file"] not in files:
            rep.add(path, f"file node {nid} points at missing file {n['file']}")
        if t == "text" and "\\n" in n.get("text", ""):
            rep.add(path, f"text node {nid} has a literal \\n; it renders as backslash-n", "warn")
    for e in data.get("edges", []):
        eid = e.get("id")
        if eid in ids:
            rep.add(path, f"duplicate id {eid}")
        ids.add(eid)
        for end in ("fromNode", "toNode"):
            if e.get(end) not in node_ids:
                rep.add(path, f"edge {eid} {end} {e.get(end)!r} is not a node")
        for side in ("fromSide", "toSide"):
            if side in e and e[side] not in SIDES:
                rep.add(path, f"edge {eid} {side} {e[side]!r}")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vault")
    ap.add_argument("--all-errors", action="store_true")
    args = ap.parse_args()
    vault = os.path.abspath(args.vault)

    owned = None
    mpath = os.path.join(vault, ".obsidianate", "manifest.json")
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as fh:
            owned = {k.replace("\\", "/") for k in json.load(fh)}
    rep = Report(owned, args.all_errors)

    files = sorted(walk(vault))
    texts, md_info, base_views, prop_types, ids = {}, {}, {}, {}, {}
    for f in files:
        if f.endswith((".md", ".base", ".canvas")):
            with open(os.path.join(vault, f), encoding="utf-8", errors="replace") as fh:
                texts[f] = fh.read()
    parsed = {}
    for f, t in texts.items():
        if f.endswith(".md"):
            parsed[f] = parse_md(t)
            md_info[f] = (parsed[f][1], parsed[f][2])
        elif f.endswith(".base"):
            base_views[f] = check_base(f, t, rep)
        elif f.endswith(".canvas"):
            check_canvas(f, t, files, rep)

    for f, (fm, _, _, bases, prose) in parsed.items():
        link_text = prose
        if fm is not None:
            link_text += "\n" + check_frontmatter(f, fm, rep, prop_types, ids)
        for i, b in enumerate(bases):
            check_base(f, b, rep, label=f"base block {i + 1}")
        check_links(f, link_text, files, md_info, base_views, rep)
        check_tables(f, texts[f], rep)
    for f, t in texts.items():
        if f.endswith(".canvas"):
            try:
                for n in json.loads(t).get("nodes", []):
                    if n.get("type") == "text":
                        check_links(f, n.get("text", ""), files, md_info, base_views, rep)
            except json.JSONDecodeError:
                pass

    check_ids(ids, parsed, rep)

    for key, kinds in sorted(prop_types.items()):
        if len(kinds) > 1:
            detail = "; ".join(f"{k} in {p}" for k, p in kinds.items())
            rep.add(sorted(kinds.values())[0], f"property '{key}' has mixed types ({detail}); set one type in .obsidian/types.json", "warn")

    for e in rep.errors:
        print("ERROR " + e)
    for w in rep.warns:
        print("WARN  " + w)
    engine = yaml_engine()
    print(f"errors: {len(rep.errors)}, warnings: {len(rep.warns)}, files: {len(texts)}, "
          f"yaml: {engine if engine != 'none' else 'NOT CHECKED (install PyYAML or ruby)'}, "
          f"scope: {'manifest' if owned is not None and not args.all_errors else 'all files'}")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
