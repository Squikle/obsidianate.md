"""Each term of a vault stays linked: a concept note's name and `aliases`, and each Glossary entry no concept owns.

check_vault.py warns on a note's first plain mention of a term the note does not link; `--fix-links` writes
that link. Only vault notes (Markdown with frontmatter) are read for mentions; a plain doc keeps its text.
Stdlib only, Python 3.9+.
"""
import json
import os
import re

from emit_notes import MANIFEST, sha
from rebuild import MARKER as VAULT_SETTINGS  # its `not_terms`: words that name a note yet link nothing

# A note with this file name defines terms: a `## Term` heading with its meaning under it, or a
# `- **Term:** meaning` list item.
GLOSSARY = "Glossary.md"
CONCEPTS_DIR = "concepts"  # a note in a folder of this name is a concept unless its `type` says otherwise
CONCEPT_TYPE = "concept"  # the `type` value that makes a note a concept wherever it sits
# Append-only history, raw evidence, templates, done work and generated reports keep their words, at any depth.
SKIP_DIRS = frozenset({"changelog", "journal", "raw", "templates", "archive", "reports"})
TEMPLATES_SETTINGS = os.path.join(".obsidian", "templates.json")  # its `folder`: the templates folder Obsidian uses
# Read on a forge or by an agent tool, where a wikilink does not render.
SKIP_FILES = {"readme.md", "agents.md", "claude.md"}
LOG_HEADING = "## Log"  # an append-only log section: its lines keep their words
MIN_LEN = 3  # a term of 2 characters or fewer reads as a plain word
FENCE_RE = re.compile(r"^\s*(?:>\s*)*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6}) ")
# Headings and callout titles keep their text, in a callout too.
TITLE_RE = re.compile(r"^\s*(?:>\s*)*(?:#{1,6}[ \t]|\[!)")
TABLE_ROW_RE = re.compile(r"^\s*(?:>\s*)*\|")
TABLE_SEP_RE = re.compile(r"^\s*(?:>\s*)*\|?\s*:?-{3,}")  # the line under a table's header row
# Spans a term inside is not plain text: comments, inline code, wikilinks and embeds, Markdown and reference links,
# URLs, HTML tags.
MASK_RE = re.compile(r"%%.*?%%|`[^`]*`|!?\[\[[^\]]*\]\]|!?\[[^\]]*\]\([^)]*\)|\[[^\]]*\]\[[^\]]*\]"
                     r"|https?://\S+|<[^>]+>")
# A wikilink: its note, its heading or block, and the words it shows (`\|` in a table).
LINK_RE = re.compile(r"!?\[\[([^\]|#\\]*)(?:#([^\]|\\]*))?(?:\\?\|([^\]]*))?")
GLOSSARY_HEADING_RE = re.compile(r"^(#{2,6})[ \t]+(.+?)[ \t]*\r?$")
# A Glossary list item that defines a term, maybe ending in a block id; a paragraph's bold lead-in is no entry.
ENTRY_RE = re.compile(r"^[ \t]*[-*+][ \t]+\*\*([^*\n]+?)\*\*")
BLOCK_ID_RE = re.compile(r"\s\^([A-Za-z0-9-]+)\s*$")
# A term that lists several words, shows code or holds a character a link cannot carry is no term.
NOT_TERM_RE = re.compile(r"[,`#|\[\]^:%*]")


def body_start(lines):
    """The index of the first line after the frontmatter, or None when the note has none."""
    if not lines or lines[0].rstrip("\r") != "---":
        return None
    return next((i + 1 for i, s in enumerate(lines[1:], 1) if s.rstrip("\r") == "---"), None)


def frontmatter(text):
    lines = text.split("\n")
    end = body_start(lines)
    return "\n".join(lines[1:end - 1]) if end else None


def aliases(text):
    """The `aliases` of a note's frontmatter, written `[A, B]`, as a `- A` list or as one value."""
    head = frontmatter(text) or ""
    m = re.search(r"^aliases:[ \t]*(?:\[(.*)\]|(\S.*)|\r?\n((?:[ \t]*- .*\r?\n?)+))", head, re.M)
    if not m:
        return []
    items = m.group(1).split(",") if m.group(1) is not None else [m.group(2)] if m.group(2) is not None \
        else re.findall(r"- (.*)", m.group(3))
    return [i.strip().strip("\"'") for i in items if i.strip().strip("\"'")]


def is_glossary(rel):
    return os.path.basename(rel) == GLOSSARY


def read_json(vault, rel):
    """A vault's JSON settings file as a dict; {} when it is missing, unreadable, no JSON or no object."""
    try:
        with open(os.path.join(vault, rel), encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def vault_settings(vault):
    """(the words that are no terms, the folders whose notes keep their words): `not_terms` of the vault's settings,
    and SKIP_DIRS with the templates folder Obsidian is set to. A value of another shape is read as none."""
    words = read_json(vault, VAULT_SETTINGS).get("not_terms")
    folder = read_json(vault, TEMPLATES_SETTINGS).get("folder")
    folder = folder.strip().strip("/") if isinstance(folder, str) else ""
    return (tuple(w for w in words if isinstance(w, str) and w.strip()) if isinstance(words, list) else (),
            SKIP_DIRS | {folder} if folder else SKIP_DIRS)


def keeps_words(rel, skip_dirs=SKIP_DIRS):
    """A note whose text stays as written: under a folder of `skip_dirs` (a name at any depth, a path with a `/` from
    the vault's root, either in any case), or read where a wikilink does not render."""
    low = rel.lower()
    folders = low.split("/")[:-1]
    return os.path.basename(low) in SKIP_FILES or any(
        low.startswith(d.lower() + "/") if "/" in d else d.lower() in folders for d in skip_dirs)


def is_concept(rel, text):
    """A concept is a note whose `type` is concept, or a note in a concepts folder with no other `type`."""
    if is_glossary(rel) or not rel.endswith(".md"):
        return False
    m = re.search(r"^type:[ \t]*[\"']?([^\"'\r\n]*?)[\"']?[ \t]*$", frontmatter(text) or "", re.M)
    if m and m.group(1):
        return m.group(1) == CONCEPT_TYPE
    return CONCEPTS_DIR in (d.lower() for d in rel.split("/")[:-1])


def fence_after(fence, m, line):
    """The fence open after a fence line `m`: a closing line ends the open one, else the line opens one."""
    if fence is None:
        return m.group(1)
    closes = m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line[m.end():].strip()
    return None if closes else fence


def glossary_entries(text):
    """(term, anchor or None) per Glossary entry: a bold-lead list item, its block id the anchor, or a heading whose
    first line under it is its meaning. A heading whose first line under it is an entry or a deeper heading groups
    them and is no term."""
    events, fence = [], None  # (kind, heading level, value): a heading, an entry, or any other text
    lines = text.split("\n")
    for line in lines[body_start(lines) or 0:]:
        m = FENCE_RE.match(line)
        if m:
            fence = fence_after(fence, m, line)
            events.append(("text", 0, None))
            continue
        h, e = (None, None) if fence else (GLOSSARY_HEADING_RE.match(line), ENTRY_RE.match(line))
        if h:
            events.append(("heading", len(h.group(1)), h.group(2)))
        elif e:
            block = BLOCK_ID_RE.search(line.rstrip("\r"))
            term = e.group(1).strip().rstrip(":").strip()
            events.append(("entry", 0, (term, "^" + block.group(1) if block else None)))
        elif line.strip():
            events.append(("text", 0, None))
    out = []
    for n, (kind, level, value) in enumerate(events):
        nxt_kind, nxt_level, _ = events[n + 1] if n + 1 < len(events) else ("text", 0, None)
        if kind == "entry":
            out.append(value)
        elif kind == "heading" and (nxt_kind == "text" or nxt_kind == "heading" and nxt_level <= level):
            out.append((value, value))
    return out


def term_index(notes, not_terms=(), skip_dirs=SKIP_DIRS):
    """{term: link target}: each concept's name and aliases, then each one-term Glossary entry no concept owns; of two
    terms that differ only in their first letter's case, the first one read. A note that keeps its words gives none,
    and a word of `not_terms`, in any case, is no term."""
    index, seen, drop = {}, set(), {w.lower() for w in not_terms}

    def add(term, target):
        if len(term) < MIN_LEN or term.lower() in drop:
            return
        key = term[0].lower() + term[1:]
        if key not in seen:
            seen.add(key)
            index[term] = target

    for rel, text in sorted(notes.items()):
        if is_concept(rel, text) and not keeps_words(rel, skip_dirs):
            stem = os.path.basename(rel)[:-3]
            for term in [stem] + aliases(text):
                add(term, stem)
    glossaries = sorted(rel for rel in notes if is_glossary(rel) and not keeps_words(rel, skip_dirs))
    for rel in glossaries:
        name = "Glossary" if len(glossaries) == 1 else rel[:-3]
        for term, anchor in glossary_entries(notes[rel]):
            if not NOT_TERM_RE.search(term):
                add(term, f"{name}#{anchor}" if anchor else name)
    return index


def term_regex(index):
    """Every term, longest first, as a whole word; its first letter matches either case (`Hold shelf`, `hold shelf`)."""
    parts = []
    for term in sorted(index, key=lambda t: (-len(t), t)):
        first = f"[{term[0].upper()}{term[0].lower()}]" if term[0].isalpha() else re.escape(term[0])
        parts.append(first + re.escape(term[1:]))
    return re.compile(r"(?<![\w\-/.#@])(?:" + "|".join(parts) + r")(?![\w\-/]|\.\w)") if parts else None


def plain_lines(text):
    """(line index, line with its non-plain spans blanked) for each body line outside fences, comments, titles,
    table header rows and an append-only log."""
    lines, fence, comment, log = text.split("\n"), None, False, False
    for i in range(body_start(lines) or 0, len(lines)):
        line = lines[i]
        odd = line.count("%%") % 2 == 1
        if comment or (odd and not fence):
            comment = comment != odd
            continue
        m = FENCE_RE.match(line)
        if m:
            fence = fence_after(fence, m, line)
            continue
        if fence:
            continue
        h = HEADING_RE.match(line)
        if h:
            log = line.rstrip() == LOG_HEADING or (log and len(h.group(1)) > LOG_HEADING.index(" "))
        header = TABLE_ROW_RE.match(line) and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1])
        if not log and not TITLE_RE.match(line) and not header:
            yield i, MASK_RE.sub(lambda s: " " * len(s.group(0)), line)


def link_key(target):
    """The lowercase file name and heading a link opens: links resolve by file name, wherever the note sits."""
    name, _, sub = target.partition("#")
    return os.path.basename(name.strip()).lower() + ("#" + sub.strip().lower() if sub.strip() else "")


def term_key(term, target):
    """One link per key and note: a concept or a Glossary heading or block once, a Glossary entry with no anchor
    once per term."""
    key = link_key(target)
    return key if "#" in target or not is_glossary(target + ".md") else f"{key}|{term.lower()}"


def checked(rel, text, skip_dirs=SKIP_DIRS):
    """A note whose plain mentions are linked: a vault note outside the Glossary and the notes that keep words."""
    return rel.endswith(".md") and not is_glossary(rel) and not keeps_words(rel, skip_dirs) \
        and body_start(text.split("\n")) is not None


def first_mentions(rel, text, index, regex=None, skip_dirs=SKIP_DIRS):
    """{key: (target, line index, start, end)} of the first plain mention of each term key the note doesn't link
    yet."""
    regex = regex or term_regex(index)
    if regex is None or not checked(rel, text, skip_dirs):
        return {}
    by_key = {t[0].lower() + t[1:]: t for t in index}
    own, linked = os.path.basename(rel)[:-3], set()
    for m in LINK_RE.finditer(text):
        name = link_key(m.group(1)) or own.lower()
        linked |= {name, f"{name}#{(m.group(2) or '').strip().lower()}", f"{name}|{(m.group(3) or '').strip().lower()}"}
    out = {}
    for i, line in plain_lines(text):
        for m in regex.finditer(line):
            term = by_key[m.group(0)[0].lower() + m.group(0)[1:]]
            target, key = index[term], term_key(term, index[term])
            covers = {key, f"glossary#{term.lower()}"}
            if link_key(target).partition("#")[0] != own.lower() and key not in out and not covers & linked:
                out[key] = (target, i, m.start(), m.end())
    return out


def link(target, said, in_table):
    pipe = "\\|" if in_table else "|"
    return f"[[{target}]]" if said == target else f"[[{target}{pipe}{said}]]"


def link_first(rel, text, index, regex=None, skip_dirs=SKIP_DIRS):
    """The text with the first plain mention of each unlinked term linked; a table row escapes the alias pipe."""
    lines = text.split("\n")
    spots = sorted(first_mentions(rel, text, index, regex, skip_dirs).values(), key=lambda s: s[1:], reverse=True)
    for target, i, a, b in spots:
        line = lines[i]
        lines[i] = line[:a] + link(target, line[a:b], bool(TABLE_ROW_RE.match(line))) + line[b:]
    return "\n".join(lines)


def warnings(notes, scope=None, not_terms=(), skip_dirs=SKIP_DIRS):
    """(note, message) for each term a note in scope (all notes when None) mentions in plain text and doesn't link."""
    index, out = term_index(notes, not_terms, skip_dirs), []
    regex = term_regex(index)
    for rel in sorted(notes if scope is None else set(notes) & set(scope)):
        lines = notes[rel].split("\n")
        for target, i, a, b in sorted(first_mentions(rel, notes[rel], index, regex, skip_dirs).values(),
                                      key=lambda s: s[1:]):
            said = lines[i][a:b]
            out.append((rel, f"line {i + 1}: unlinked term '{said}'; link its first mention as "
                             f"{link(target, said, bool(TABLE_ROW_RE.match(lines[i])))} "
                             "(check_vault.py --fix-links does it)"))
    return out


def alias_warnings(notes):
    """(note, message) for each note that is not a concept and still carries `aliases`."""
    return [(rel, "'aliases' belong on a concept note only: links resolve by file name, so an alias elsewhere hides "
                  "a name the link check cannot see; give the term a concept note or drop the alias")
            for rel, text in sorted(notes.items()) if aliases(text) and not is_concept(rel, text)]


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def fix_vault(vault, files, scope=None, not_terms=(), skip_dirs=SKIP_DIRS):
    """Link the first plain mention of each term in every note of `files` in scope (all when None); the notes changed.

    A note the manifest records as written by emit_notes.py, unedited since, keeps that record for its linked text,
    so the next emit still updates it.
    """
    notes = {rel: read(os.path.join(vault, rel)) for rel in files if rel.endswith(".md")}
    index = term_index(notes, not_terms, skip_dirs)
    regex = term_regex(index)
    mpath = os.path.join(vault, MANIFEST)
    manifest = {}
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as fh:
            manifest = json.load(fh)
    changed, dirty = [], False
    for rel, text in sorted(notes.items()):
        if scope is not None and rel not in scope:
            continue
        new = link_first(rel, text, index, regex, skip_dirs)
        if new == text:
            continue
        with open(os.path.join(vault, rel), "w", encoding="utf-8", newline="") as fh:
            fh.write(new)
        changed.append(rel)
        key = next((k for k in manifest if k.replace("\\", "/") == rel), None)
        if key is not None and manifest[key] == sha(text.replace("\r\n", "\n")):
            manifest[key] = sha(new.replace("\r\n", "\n"))
            dirty = True
    if dirty:
        with open(mpath, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(manifest, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return changed
