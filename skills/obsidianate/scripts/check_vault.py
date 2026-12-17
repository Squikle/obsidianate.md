#!/usr/bin/env python3
"""Static checks for an Obsidian vault: properties, links, embeds, Bases, Canvas, ids, waits, copied diagrams,
chart shapes and templates.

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
LEGEND_NOTE = "Diagram legend"  # the one note every diagram embeds its legend from
# Properties that never hold links; a placeholder (`nobody`, `none`) is one lowercase word and names no note.
NOT_LINK_KEYS = ("tags", "aliases", "cssclasses")
PLACEHOLDER_RE = re.compile(r"^[a-z]+(?:/[a-z]+)?$")
CASE_LOG = "## Log"  # the heading that makes a note with an `owner` a case
CASE_TOP_LINES = 6  # the most non-blank lines a case holds above its log
CASE_ARCHIVE = "Archive"  # the folder a done case moves to
LOG_LINE_RE = re.compile(r"- \d{4}-\d{2}-\d{2}: \S")
WAIT_KEYS = ("waits_on", "held_by")  # the properties that list what a note waits on
# A filter or column about waits: a wait list, a derived one (`waiting_for`) or a written one (`blocker_owners`).
# The checkbox `blocked` says that a note waits, not on what, so it does not count.
WAIT_WORD_RE = re.compile(r"wait|held_by|blocked_by|blocker")
# Written by a generator at a wait chain's end: each link carries its owner (`blockers`) or is the owner (`blocker_owners`).
WAIT_OWNER_KEYS = ("blockers", "blocker_owners")
# A flowchart edge written backwards (A <-.- B, A <-- "x" --- B): Obsidian's renderer draws it with no arrowhead
REVERSED_EDGE_RE = re.compile(r"<(?:-\.-|--|==)(?![-.=>])")
# An edge label that starts with an id or a group code (|C3 reads|, |K2-K4|, |M, W|) instead of words
ID_LABEL_RE = re.compile(r"[->=]\|\s*\"?(?:[A-Z]{1,2}\d+(?:-[A-Z]{0,2}\d+)?\b|[A-Z](?:,\s*[A-Z])*\s*\"?\s*\|)")
STATE_ID_LABEL_RE = re.compile(r"-->\s*[\w\[\]*]+\s*:\s*[A-Z]{1,2}\d+\b")
# Mermaid's own flowchart nodeSpacing and rankSpacing (mermaid 11.4.1's defaults); less crowds the labels into the boxes
MERMAID_DEFAULT_SPACING = 50
SPACING_RE = re.compile(r"\b(rankSpacing|nodeSpacing)\b\"?\s*:\s*(\d+)")
INVISIBLE_LINK = "~~~"  # a link Mermaid lays out but does not draw
OVERVIEW_PREFIX = "0a "  # the overview chart's note: the zoom series names it 0a (obsidian-syntax.md)
# An overview draws its main path only: about nine steps with a fork or two take a dozen labelled arrows
OVERVIEW_MAX_LABELLED_EDGES = 12
STEP_RE = re.compile(r"^(\d+)(?:-\d+)?\.?(?:\s|$)")  # a label that starts with a step number: |5|, |5.|, |8-9. reply|
FLOW_SKIP_RE = re.compile(r"^(?:subgraph|end|class|classDef|style|linkStyle|direction|click|flowchart|graph)\b")
_TXT = r'(?:"[^"]*"|[^"])*?'  # a box's text; a quoted part may hold brackets: A["x [y] z"]
NODE_SHAPE_RE = re.compile(r"(\w+)(?:\(\[{0}\]\)|\[\[{0}\]\]|\[\({0}\)\]|\(\({0}\)\)|\{{\{{{0}\}}\}}|\[{0}\]|\({0}\)|\{{{0}\}}|>{0}\])"
                           .format(_TXT))
# A flowchart edge: source, a "<" for both ways, a label inline (A -- 2 slips --> B) or in pipes (A -->|2| B), target
FLOW_EDGE_RE = re.compile(r"(\w+)\s*(<)?(?:(?:--|==|-\.)\s+([^|]+?)\s+(?:-->|==>|\.->)|(?:-->|-\.->|==>|---|-\.-|===)"
                          r"(?:\|([^|]*)\|)?)\s*(?=(\w+))")
FRAME_RE = re.compile(r"^subgraph\s+(\w+)")  # a frame opens; its title is not a part
UNTITLED_FOLD_RE = re.compile(r'^subgraph\s+([\w-]+)\s*\[\s*"\s*"\s*\]')  # a fold with no title: an arrow at it lands mid-row
# The fold check reads every statement this way:
# skip these lines, drop the labels and boxes' text, split statements at ";", then cut each at its links
FOLD_SKIP_RE = re.compile(r"^(?:%%|(?:subgraph|end|direction|style|class|classDef|linkStyle|click)\b)")
FOLD_LABEL_RE = re.compile(r"\|[^|]*\||\"[^\"]*\"|\[[^\]]*\]+|\([^)]*\)+|\{[^}]*\}+")
FOLD_LINK_RE = re.compile(r"(--\s[^-]*?\s-->|<?(?:-{2,}|={2,}|-\.+-)[->ox]?|~~~)")
PIPE_LABEL_RE = re.compile(r"\|[^|]*\|")  # an edge label in pipes, which may hold brackets that are not a box
# A class drawn dashed: the style rules mark what is outside the project's control by stroke-dasharray
DASHED_CLASS_RE = re.compile(r"^classDef\s+([\w,]+)\s.*stroke-dasharray")
CLASS_LINE_RE = re.compile(r"^class\s+([\w,]+)\s+(\w+)")
BREAK_RE = re.compile(r"<br\s*/?>", re.I)
TEMPLATES_DIR = "templates"  # where the copy-me notes live, unless .obsidian/templates.json names another folder
BASE_TAG_RE = re.compile(r"file\.hasTag\(\s*[\"']([^\"']+)[\"']\s*\)")
BASE_FOLDER_RE = re.compile(r"file\.inFolder\(\s*[\"']([^\"']+)[\"']\s*\)")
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
    headings, blocks, bases, prose, mermaid = [], set(), [], [], []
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
                elif fence_lang == "mermaid":
                    mermaid.append("\n".join(buf))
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
    return fm, headings, blocks, bases, "\n".join(prose), mermaid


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
    for path, (fm, _, _, _, prose, _) in parsed.items():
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


def check_diagram_copies(parsed, rep):
    """A Mermaid diagram lives in one note and is embedded elsewhere: a copy goes stale when one place is edited.

    Blocks are compared with whitespace folded. A copy of the legend note's diagram names the embed to use instead.
    """
    where = {}
    for path, info in parsed.items():
        for block in info[5]:
            key = " ".join(block.split())
            if key:
                where.setdefault(key, set()).add(path)
    for key, paths in sorted(where.items(), key=lambda kv: sorted(kv[1])):
        if len(paths) < 2:
            continue
        legend = sorted(p for p in paths if os.path.splitext(os.path.basename(p))[0].lower() == LEGEND_NOTE.lower())
        if legend:
            for path in sorted(paths - set(legend)):
                rep.add(path, f"copies the Mermaid diagram of {legend[0]}; embed it instead: ![[{LEGEND_NOTE}]]")
            continue
        names = sorted(paths)
        rep.add(names[0], f"the same Mermaid diagram is in {len(names)} notes: {', '.join(names)}; "
                          "keep it in one note and embed it in the others with ![[note#heading]]")


def check_mermaid_edges(path, blocks, rep):
    """Warn on a flowchart edge written backwards, and on an arrow label that is an id instead of words."""
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip() and not ln.strip().startswith("%%")]
        kind = lines[0].split()[0] if lines else ""
        for ln in lines[1:]:
            if kind in ("flowchart", "graph"):
                if REVERSED_EDGE_RE.search(ln):
                    rep.add(path, f"Mermaid edge written backwards, so Obsidian draws it with no arrowhead: '{ln}'; "
                                  "write it forward, A -.-> B", "warn")
                if ID_LABEL_RE.search(ln):
                    rep.add(path, f"Mermaid label is an id, not words: '{ln}'; say what moves in plain words", "warn")
            elif kind.startswith("stateDiagram") and STATE_ID_LABEL_RE.search(ln):
                rep.add(path, f"Mermaid label is an id, not words: '{ln}'; say what moves in plain words", "warn")


def fold_edges(block):
    """Untitled folds (subgraph X[" "]) that a drawn arrow starts or ends at; invisible links (~~~) don't count."""
    lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
    untitled = {m.group(1) for ln in lines for m in [UNTITLED_FOLD_RE.match(ln)] if m}
    hits = []
    statements = (s for ln in lines if untitled and not FOLD_SKIP_RE.match(ln) for s in FOLD_LABEL_RE.sub("", ln).split(";"))
    for stmt in statements:
        parts = FOLD_LINK_RE.split(stmt)
        for i in range(1, len(parts), 2):
            if parts[i] == INVISIBLE_LINK:
                continue
            for side in (parts[i - 1], parts[i + 1]):
                for end in side.split("&"):
                    name = end.strip().split(":::")[0]
                    if name in untitled and name not in hits:
                        hits.append(name)
    return hits


def flow_edges(lines):
    """Return (source, target, label, both ways) for each edge of a flowchart's lines, node shapes and classes dropped."""
    edges = []
    for ln in lines:
        if FLOW_SKIP_RE.match(ln):
            continue
        ln = NODE_SHAPE_RE.sub(r"\1", re.sub(r":::\w+", "", ln))
        for m in FLOW_EDGE_RE.finditer(ln):
            label = (m.group(3) or m.group(4) or "").strip().strip('"').strip()
            edges.append((m.group(1), m.group(5), label, bool(m.group(2))))
    return edges


def back_edges(edges, outside=frozenset()):
    """Edges that point back up a numbered path. A box sits at the first step it starts; a box that starts none sits
    just after the last step that reaches it. An edge is back when its target sits before its source. The last step
    may close the loop: back to an outside (dashed) box the first step starts at or reaches, such as the answer back to the loan network."""
    pos, sink, step = {}, {}, {}
    for e in edges:
        src, dst, label, both = e
        m = STEP_RE.match(label)
        if m and not both:
            step[e] = int(m.group(1))
            pos[src] = min(pos.get(src, float("inf")), step[e])
            sink[dst] = max(sink.get(dst, 0), step[e] + 0.5)
    pos.update({k: v for k, v in sink.items() if k not in pos})
    entry = {box for e, n in step.items() if n == min(step.values()) for box in e[:2]} & outside if step else set()

    def closes_loop(e):
        return step.get(e) == max(step.values()) and e[1] in entry

    return [e for e in edges if not e[3] and e[0] in pos and e[1] in pos and pos[e[1]] < pos[e[0]] and not closes_loop(e)]


def outside_boxes(lines):
    """The boxes of a flowchart drawn in a dashed class: the parts outside the project's control."""
    dashed = {c for ln in lines for m in [DASHED_CLASS_RE.match(ln)] if m for c in m.group(1).split(",")}
    boxes = set()
    for ln in lines:
        m = CLASS_LINE_RE.match(ln)
        if m and m.group(2) in dashed:
            boxes.update(m.group(1).split(","))
        elif not FLOW_SKIP_RE.match(ln):
            boxes.update(b for b, c in re.findall(r"(\w+):::(\w+)", NODE_SHAPE_RE.sub(r"\1", ln)) if c in dashed)
    return boxes


def repeated_parts(lines, anywhere):
    """Box texts that two boxes of one flowchart draw: in different frames (the root is a frame too), or anywhere
    when `anywhere`. Return (text, ids) per repeat; a frame's title is not a box."""
    frames, first = [""], {}
    for ln in lines:
        m = FRAME_RE.match(ln)
        if m:
            frames.append(m.group(1))
            continue
        if ln == "end" and len(frames) > 1:
            frames.pop()
            continue
        if FLOW_SKIP_RE.match(ln):
            continue
        for b in NODE_SHAPE_RE.finditer(PIPE_LABEL_RE.sub(" ", ln)):
            text = b.group(0)[len(b.group(1)):].strip("[](){}>/\\ ").strip('"')
            text = " ".join(BREAK_RE.sub(" ", text).split()).lower()
            if text:
                first.setdefault(b.group(1), (text, frames[-1]))
    by_text = {}
    for box, (text, frame) in first.items():
        by_text.setdefault(text, []).append((box, frame))
    return [(t, [b for b, _ in boxes]) for t, boxes in by_text.items()
            if len(boxes) > 1 and (anywhere or len({f for _, f in boxes}) > 1)]


def check_chart_shape(path, blocks, rep):
    """Warn on spacing below Mermaid's default and on invisible links; an overview chart draws its main path, forward."""
    name = os.path.basename(path)
    legend = os.path.splitext(name)[0].lower() == LEGEND_NOTE.lower()
    for i, block in enumerate(blocks, start=1):
        squeezed = [f"{k} {v}" for k, v in SPACING_RE.findall(block) if int(v) < MERMAID_DEFAULT_SPACING]
        if squeezed:
            rep.add(path, f"Mermaid block {i} sets {', '.join(squeezed)}, below Mermaid's default {MERMAID_DEFAULT_SPACING}: "
                          "labels crowd into the boxes; drop it and fold the chart into rows instead, only where "
                          "every part stays drawn once", "warn")
        lines = [ln.strip() for ln in block.split("\n") if ln.strip() and not ln.strip().startswith("%%")]
        if not legend:
            for ln in lines:
                if INVISIBLE_LINK in ln:
                    rep.add(path, f"Mermaid block {i} has an invisible link for layout: '{ln}'; steer the layout with "
                                  "forward edges, the order of declarations or subgraphs", "warn")
        kind = lines[0].split()[0] if lines else ""
        if legend or kind not in ("flowchart", "graph"):
            continue
        overview = name.startswith(OVERVIEW_PREFIX)
        frames = {m.group(1) for ln in lines[1:] for m in [FRAME_RE.match(ln)] if m}
        linked = fold_edges(block)
        if linked:
            rep.add(path, f"Mermaid block {i} links the untitled fold(s) {', '.join(linked)}: Mermaid aims the arrow at "
                          "the fold's middle, so it lands on whichever box sits there; give the fold a title that names "
                          "the group, or draw the chain as one column", "warn")
        for src, dst, label, _ in flow_edges(lines[1:]):
            if STEP_RE.match(label) and src in frames and dst in frames:
                rep.add(path, f"Mermaid block {i} has a step that runs frame to frame: {src} -> {dst} ({label}); one flow "
                              "is never split into frames: draw the step from the part that does it to the part it "
                              "reaches", "warn")
        for text, boxes in repeated_parts(lines[1:], overview):
            rep.add(path, f"Mermaid block {i} has a part drawn twice: '{text}' ({', '.join(boxes)}); one flow is never "
                          "split into frames that draw a part twice: draw it once, and let the chart run past "
                          "near square", "warn")
        if not overview:
            continue
        edges = flow_edges(lines[1:])
        labelled = sum(1 for e in edges if e[2])
        if labelled > OVERVIEW_MAX_LABELLED_EDGES:
            rep.add(path, f"overview chart has {labelled} labelled arrows, over {OVERVIEW_MAX_LABELLED_EDGES}: draw its "
                          "main path only and move the side arrows to the zoomed notes", "warn")
        for src, dst, label, _ in back_edges(edges, outside_boxes(lines[1:])):
            rep.add(path, f"overview arrow points back up the path: {src} -> {dst} ({label or 'no label'}); draw it in "
                          "a zoomed note; only the last step may close the loop, back to the outside part the path "
                          "came in from", "warn")


def templates_folder(vault):
    try:
        with open(os.path.join(vault, ".obsidian", "templates.json"), encoding="utf-8") as fh:
            folder = json.load(fh).get("folder")
    except (OSError, ValueError, AttributeError):
        folder = None
    return (folder or TEMPLATES_DIR).strip("/")


def sub_headings(text):
    """The note's headings below its title (## and deeper), outside code fences, folded for comparison."""
    _, body, _ = split_frontmatter(text)
    out, fence = [], None
    for line in body.split("\n"):
        fm = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fm and fence is None:
            fence = fm.group(1)
        elif fm and line.strip().startswith(fence) and line.strip().strip("`~") == "":
            fence = None
        elif fence is None:
            hm = HEADING_RE.match(line)
            if hm and len(hm.group(1)) >= 2:
                out.append(norm_heading(hm.group(2)).lower())
    return out


def check_templates(vault, notes, texts, rep, owned=None):
    """A note type (a note's first tag) in use has a template, and each note of it keeps the template's headings;
    a heading may add words after the template's own. Only an emitted note counts (one in the manifest, every note
    when there is none) or a note with an id, so a plain doc with tags is left alone. A base that lists a type's notes
    by tag leaves out the templates folder, else the template shows as a row."""
    folder = templates_folder(vault)
    tpl, uses = {}, {}
    for path, data in sorted(notes.items()):
        tags = data.get("tags")
        tags = [tags] if isinstance(tags, str) else tags
        if not isinstance(tags, list) or not tags:
            continue
        kind = str(tags[0])
        if path.startswith(folder + "/"):
            tpl.setdefault(kind, path)
        elif owned is None or path in owned or data.get("id"):
            uses.setdefault(kind, []).append(path)
    for path, text in sorted(texts.items()):
        if not path.endswith(".base"):
            continue
        data, err = yaml_load(text)
        if err or not isinstance(data, dict):
            continue
        views = [v.get("filters") for v in data.get("views") or [] if isinstance(v, dict)] or [None]
        for kind, tpath in sorted(tpl.items()):
            if any(filter_value({"and": [data.get("filters"), v]}, tpath, kind) is not False
                   for v in views) and any(kind == g or kind.startswith(g + "/") for g in BASE_TAG_RE.findall(text)):
                rep.add(path, f"lists notes tagged '{kind}' and does not leave out {folder}/, so {tpath} shows as a "
                              f"row: add '!file.inFolder(\"{folder}\")' to its top-level and", "warn")
                break

    for kind, paths in sorted(uses.items()):
        if kind not in tpl:
            rep.add(paths[0], f"{len(paths)} note(s) of type '{kind}' and no template for it in {folder}/: add a copy-me "
                              "note with its properties and headings", "warn")
            continue
        need = sub_headings(texts[tpl[kind]])
        for path in paths:
            have = sub_headings(texts[path])
            missing = [h for h in need if not any(x == h or (x.startswith(h) and not x[len(h)].isalnum()) for x in have)]
            if missing:
                shown = "', '".join(missing)
                rep.add(path, f"missing its template's heading(s) '{shown}' ({tpl[kind]}); keep them, "
                              "with words added after them if the note needs", "warn")


def filter_value(node, path, tag):
    """A base filter's value for one file (its path and its first tag): True, False, or None when the filter reads
    anything but the file's folder and tags."""
    if node is None:
        return True
    if isinstance(node, str):
        s = node.strip()
        neg = s.startswith("!")
        m = BASE_FOLDER_RE.fullmatch(s.lstrip("!").strip())
        g = BASE_TAG_RE.fullmatch(s.lstrip("!").strip())
        if m:
            v = path.startswith(m.group(1).strip("/") + "/")
        elif g:
            v = tag == g.group(1) or tag.startswith(g.group(1) + "/")
        else:
            return None
        return (not v) if neg else v
    if not isinstance(node, dict):
        return None
    for op, kids in node.items():
        vals = [filter_value(k, path, tag) for k in (kids if isinstance(kids, list) else [kids])]
        if op == "not":
            op, vals = "and", [None if v is None else not v for v in vals]
        if op == "and":
            return False if False in vals else (True if all(vals) else None)
        if op == "or":
            return True if True in vals else (False if all(v is False for v in vals) else None)
    return None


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


def check_frontmatter(path, fm, rep, prop_types, ids=None, notes=None):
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
    if notes is not None:
        notes[path] = data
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


def check_base(path, text, rep, label="", store=None):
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
    if store is not None:
        store[path] = data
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


def wait_links(data, files, here):
    """The notes a note's wait lists name, resolved like Obsidian."""
    out = []
    for key in WAIT_KEYS:
        value = data.get(key) or []
        for item in value if isinstance(value, list) else [value]:
            for m in WIKILINK_RE.finditer(str(item)):
                found, _ = resolve(m.group(2).split("|")[0].split("#")[0].strip(), files, here)
                if found and found not in out:
                    out.append(found)
    return out


def view_reads_waits(text, formulas):
    """Whether a filter or column, with the formulas it names, reads a wait list."""
    return bool(WAIT_WORD_RE.search(text + " " + " ".join(str(formulas.get(r, "")) for r in FORMULA_REF_RE.findall(text))))


def wait_column(col, formulas):
    """'waits' for a column of the blockers, 'owners' for one of their owners, else None."""
    name = col[5:] if col.startswith("note.") else col
    if name in WAIT_OWNER_KEYS:
        return "owners"
    if name in WAIT_KEYS:
        return "waits"
    expr = str(formulas.get(col[8:], "")) if col.startswith("formula.") else ""
    if not re.match(r"\s*list\((" + "|".join(WAIT_KEYS) + r")\)", expr) or ".length" in expr:
        return None  # a count or a status reads the waits but does not list them
    return "owners" if "owner" in expr or "owner" in name else "waits"  # named for owners, or reading them


def check_wait_views(bases, rep):
    """A view that lists what a row waits on also shows who owns each blocker, so a reader knows whom to chase."""
    for path, data in sorted(bases.items()):
        formulas = data.get("formulas") or {}
        for v in data.get("views") or []:
            cols = [str(c) for c in (v.get("order") or [])] if isinstance(v, dict) else []
            kinds = {c: wait_column(c, formulas) for c in cols}
            waits = [c for c, k in kinds.items() if k == "waits"]
            if waits and "owners" not in kinds.values():
                rep.add(path, f"view '{v.get('name')}' shows what a row waits on ({waits[0]}) but not who owns it; "
                              "add a column of the blockers' owners", "warn")


def check_waits(notes, bases, parsed, files, rep):
    """Every open wait names what it waits on, never itself, and the blocker's owner sees it on their own page.

    A note waits through its wait lists (`waits_on`, `held_by`); a ticked `blocked` with no wait list names nothing.
    The owner of an open note that another owner's open note waits on must embed a view whose filter reads a wait list
    and the embedding note (`this`).
    """
    def is_open(path):
        return path in notes and notes[path].get("done") is not True

    edges = {p: [w for w in wait_links(d, files, p) if is_open(w)] for p, d in notes.items() if is_open(p)}
    for path, data in sorted(notes.items()):
        if is_open(path) and data.get("blocked") is True and not wait_links(data, files, path):
            rep.add(path, f"blocked, but names nothing it waits on; list it in {WAIT_KEYS[0]}, or untick blocked", "warn")

    state, reported = {}, set()

    def visit(path, stack):
        state[path] = "open"
        for nxt in edges.get(path, []):
            if state.get(nxt) == "open":
                loop = stack[stack.index(nxt):] + [nxt]
                if frozenset(loop) not in reported:
                    reported.add(frozenset(loop))
                    rep.add(loop[0], "waits on itself through " + " -> ".join(loop) + "; nobody can start it", "warn")
            elif nxt not in state:
                visit(nxt, stack + [nxt])
        state[path] = "done"

    for path in sorted(edges):
        if path not in state:
            visit(path, [path])

    def owner(path):
        m = WIKILINK_RE.search(str(notes[path].get("owner") or ""))
        return resolve(m.group(2).split("|")[0].strip(), files, path)[0] if m else None

    def lists_waiters(page):
        inline, prose = parsed[page][3], parsed[page][4]
        texts = [b for b in inline if "this" in b and WAIT_WORD_RE.search(b)]
        for m in WIKILINK_RE.finditer(prose):
            target, _, view = m.group(2).split("|")[0].partition("#")
            base, _ = resolve(target.strip(), files, page)
            for v in (bases.get(base) or {}).get("views") or []:
                if isinstance(v, dict) and str(v.get("name")) == view.strip():
                    filters = json.dumps(v.get("filters") or {})
                    if "this" in filters and view_reads_waits(filters, bases[base].get("formulas") or {}):
                        texts.append(filters)
        return bool(texts)

    waiting = {}
    for path, blockers in sorted(edges.items()):
        for b in blockers:
            page = owner(b)
            if page and page != owner(path) and page in parsed:
                waiting.setdefault(page, []).append((path, b))
    for page, pairs in sorted(waiting.items()):
        if not lists_waiters(page):
            first = pairs[0]
            rep.add(page, f"{len(pairs)} open wait(s) end on this owner's notes ({first[0]} waits on {first[1]}), but no "
                          "view here lists what waits on it; embed one filtered to this note's blockers", "warn")


def check_plain_links(notes, files, rep):
    """Whatever can be a link is a link: in a property one of whose values is a wikilink, a plain name is one too.

    A plain name shows as text in a Base and opens nothing. A value with a link inside it is the label check's
    (label_beside_link), and a placeholder word (`nobody`) names no note, so neither counts.
    """
    holds = {k for data in notes.values() for k, v in data.items() if k not in NOT_LINK_KEYS
             for item in (v if isinstance(v, list) else [v]) if WIKILINK_RE.fullmatch(str(item).strip())}
    for path, data in sorted(notes.items()):
        for key in sorted(holds & set(data)):
            value = data[key]
            for item in value if isinstance(value, list) else [value]:
                s = str(item).strip() if item is not None and not isinstance(item, bool) else ""
                if not s or WIKILINK_RE.search(s) or PLACEHOLDER_RE.match(s):
                    continue
                found, _ = resolve(s, files, path)
                rep.add(path, f"property '{key}': {s!r} is plain text in a property of links; "
                              + (f"write [[{s}]]" if found else "no note has this name: give it a note, then link it"), "warn")


def case_parts(text):
    """A case's top block (the non-blank lines between its H1 and `## Log`) and its log lines, up to the next heading."""
    _, body, _ = split_frontmatter(text)
    lines = body.split("\n")
    h1 = next((i for i, line in enumerate(lines) if line.startswith("# ")), -1)
    lines = lines[h1 + 1:]
    i = lines.index(CASE_LOG)
    log = []
    for line in lines[i + 1:]:
        if line.startswith("#"):
            break
        if line.strip():
            log.append(line)
    return [line for line in lines[:i] if line.strip()], log


def link_names(value):
    """The names a link value reads as: its target's file name and its label."""
    out = set()
    for m in WIKILINK_RE.finditer(str(value or "")):
        target, _, label = m.group(2).partition("|")
        out |= {os.path.basename(target.split("#")[0]).strip(), label.strip()}
    return out - {""}


def check_cases(notes, texts, files, rep, log_base=None, vault=None):
    """One person, one case. A case is a note with an `owner` and a `## Log` heading: at most CASE_TOP_LINES lines above
    the log, its `what` and first line written for the owner (never their name, never "ask <them>"), dated one-line log
    entries, `wraps` naming another case, a done case in an `Archive/` folder and an open one outside it. With
    `log_base` (a git revision), a log line that revision has is never rewritten, moved or removed."""
    cases = {p for p, d in notes.items() if d.get("owner") and CASE_LOG in texts[p].split("\n")}
    for path in sorted(cases):
        data = notes[path]
        top, log = case_parts(texts[path])
        archived = CASE_ARCHIVE in path.split("/")[:-1]
        if data.get("done") is True and not archived:
            rep.add(path, f"case: done, so it moves to an {CASE_ARCHIVE}/ folder (keep its file name; never delete it)", "warn")
        elif data.get("done") is not True and archived:
            rep.add(path, f"case: open, so it does not belong in {CASE_ARCHIVE}/", "warn")
        if archived:
            continue
        names = link_names(data.get("owner"))
        for where, line in (("`what`", str(data.get("what") or "")), ("the first line", top[0] if top else "")):
            shown = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", line)
            named = sorted(n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", shown))
            if named:
                rep.add(path, f"case: {where} names its owner ({named[0]}); write it for them: the question or the action", "warn")
            if re.sub(r"^[\s>*_-]+", "", line).lower().startswith("ask "):
                rep.add(path, f"case: {where} starts with 'ask'; write the question itself, not who asks it", "warn")
        if len(top) > CASE_TOP_LINES:
            rep.add(path, f"case: {len(top)} lines above `{CASE_LOG}`; the top holds at most {CASE_TOP_LINES}: the question, "
                          "what each answer starts, a link to the details", "warn")
        for line in log:
            if not LOG_LINE_RE.match(line):
                rep.add(path, f"case: log line {line[:50]!r} is not a dated one-liner (`- YYYY-MM-DD: what happened (source)`)", "warn")
        wraps = data.get("wraps")
        for w in wraps if isinstance(wraps, list) else [wraps] if wraps else []:
            m = WIKILINK_RE.fullmatch(str(w).strip())
            found = resolve(m.group(2).split("|")[0].split("#")[0], files, path)[0] if m else None
            if found not in cases:
                rep.add(path, f"case: wraps {w!r}, which is no case (a note with an owner and a `{CASE_LOG}`)", "warn")
            elif link_names(notes[found].get("owner")) == names:
                rep.add(path, "case: wraps a case of its own owner; a wrapper asks its owner about someone else's case", "warn")
        if log_base and vault:
            old = subprocess.run(["git", "-C", vault, "show", f"{log_base}:./{path}"], capture_output=True, text=True,
                                 encoding="utf-8")
            if old.returncode == 0 and CASE_LOG in old.stdout.split("\n"):
                before = case_parts(old.stdout)[1]
                if log[:len(before)] != before:
                    rep.add(path, f"case: a log line {log_base} has was changed, moved or removed; the log is append-only: "
                                  "restore it and add a new line at the end", "warn")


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
    ap.add_argument("--log-base", metavar="REV", help="a git revision whose case log lines must be kept unchanged")
    args = ap.parse_args()
    vault = os.path.abspath(args.vault)

    owned = None
    mpath = os.path.join(vault, ".obsidianate", "manifest.json")
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as fh:
            owned = {k.replace("\\", "/") for k in json.load(fh)}
    rep = Report(owned, args.all_errors)

    files = sorted(walk(vault))
    texts, md_info, base_views, prop_types, ids, notes, base_data = {}, {}, {}, {}, {}, {}, {}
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
            base_views[f] = check_base(f, t, rep, store=base_data)
        elif f.endswith(".canvas"):
            check_canvas(f, t, files, rep)

    for f, (fm, _, _, bases, prose, _) in parsed.items():
        link_text = prose
        if fm is not None:
            link_text += "\n" + check_frontmatter(f, fm, rep, prop_types, ids, notes)
        for i, b in enumerate(bases):
            check_base(f, b, rep, label=f"base block {i + 1}")
        check_links(f, link_text, files, md_info, base_views, rep)
        check_tables(f, texts[f], rep)
        check_mermaid_edges(f, parsed[f][5], rep)
        check_chart_shape(f, parsed[f][5], rep)
    for f, t in texts.items():
        if f.endswith(".canvas"):
            try:
                for n in json.loads(t).get("nodes", []):
                    if n.get("type") == "text":
                        check_links(f, n.get("text", ""), files, md_info, base_views, rep)
            except json.JSONDecodeError:
                pass

    check_ids(ids, parsed, rep)
    check_wait_views(base_data, rep)
    check_waits(notes, base_data, parsed, files, rep)
    check_plain_links(notes, files, rep)
    check_cases(notes, texts, files, rep, args.log_base, vault)
    check_diagram_copies(parsed, rep)
    check_templates(vault, notes, texts, rep, owned)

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
