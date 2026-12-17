"""Tests for check_vault.py. Run: python3 -X utf8 -m unittest discover -s skills/obsidianate/scripts -p 'test_*.py'"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_vault.py")
FLOW = "```mermaid\nflowchart LR\n  A[Code] --> B(Model)\n```\n"
FLOW_SPACED = "```mermaid\nflowchart LR\n    A[Code]   -->  B(Model)\n\n```\n"
OTHER = "```mermaid\nflowchart LR\n  C[Code] --> D[(Store)]\n```\n"
KEY = "```mermaid\nflowchart LR\n  K[Code]:::code\n```\n"


def run_lines(notes):
    with tempfile.TemporaryDirectory() as vault:
        for name, body in notes.items():
            path = os.path.join(vault, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, vault], capture_output=True, text=True,
                           encoding="utf-8")
    return p.stdout.splitlines(), p.returncode


def run(notes):
    lines, rc = run_lines(notes)
    return [line for line in lines if line.startswith("ERROR")], rc


class MermaidCopies(unittest.TestCase):
    def test_copies(self):
        cases = [
            # (case, notes, errors expected, the names each error must hold)
            ("two notes, whitespace folded", {"a.md": "# A\n" + FLOW, "b/b.md": "# B\n" + FLOW_SPACED},
             1, ["a.md", "b/b.md", "2 notes"]),
            ("three notes, one line", {"a.md": FLOW, "b.md": FLOW, "c.md": FLOW}, 1,
             ["a.md", "b.md", "c.md", "3 notes"]),
            ("different diagrams", {"a.md": FLOW, "b.md": OTHER}, 0, []),
            ("one note twice is not a copy across notes", {"a.md": FLOW + FLOW}, 0, []),
            ("a note copies the legend's diagram", {"ref/Diagram legend.md": "# Legend\n" + KEY,
                                                     "a.md": "# A\n" + KEY},
             1, ["a.md", "ref/Diagram legend.md", "![[Diagram legend]]"]),
            ("a note embeds the legend", {"ref/Diagram legend.md": "# Legend\n" + KEY,
                                          "a.md": "# A\n> [!info]- Legend\n> ![[Diagram legend]]\n"}, 0, []),
        ]
        for case, notes, count, names in cases:
            with self.subTest(case):
                errors, rc = run(notes)
                self.assertEqual(len(errors), count, errors)
                self.assertEqual(rc, 1 if count else 0)
                for name in names:
                    self.assertIn(name, errors[0])


class LabelBesideLink(unittest.TestCase):
    """A Base links a property value only when the whole value is one wikilink."""

    def test_values(self):
        cases = [
            # (case, the property's YAML, warnings expected)
            ("icon beside a link", 'needs: "🔧 [[Fix login]]"', 1),
            ("icon in the alias", 'needs: "[[Fix login|🔧 Fix login]]"', 0),
            ("two links and an icon in one list item", 'needs: ["🔧 [[Fix login]], [[Add search]]"]', 1),
            ("one link per list item", 'needs: ["[[Fix login|🔧 Fix login]]", "[[Add search]]"]', 0),
            ("a sentence that holds a link", 'why: "Search waits on [[Fix login]] because both read the same session"', 0),
            ("an embed", 'cover: "![[cover.png]] art"', 0),
        ]
        for case, prop, count in cases:
            with self.subTest(case):
                lines, _ = run_lines({"a.md": f"---\n{prop}\n---\n# A\n", "Fix login.md": "# F\n",
                                      "Add search.md": "# S\n", "cover.png": ""})
                warns = [line for line in lines if "shows as text in a Base" in line]
                self.assertEqual(len(warns), count, lines)


WAITS_BASE = """formulas:
  waiting_for: list(waits_on).filter(!value.asFile().properties.done)
  blocker_owner: list(waits_on).filter(!value.asFile().properties.done).map(value.asFile().properties.owner)
  decider_owner: list(waits_on).filter(!value.asFile().properties.done).map(value.asFile().properties.decides)
views:
  - type: table
    name: Waiting on you
    filters:
      and:
        - formula.blocker_owner.contains(this)
    order: [file.name, formula.waiting_for, formula.blocker_owner]
  - type: table
    name: Mine
    filters:
      and:
        - owner == this
    order: [file.name, COLUMNS]
"""


def task(owner, waits=(), done=False, blocked=None):
    lines = [f'owner: "[[{owner}]]"', "waits_on: [" + ", ".join(f'"[[{w}]]"' for w in waits) + "]",
             f"done: {str(done).lower()}"] + ([f"blocked: {str(blocked).lower()}"] if blocked is not None else [])
    return "---\n" + "\n".join(lines) + "\n---\n# T\n"


class WaitsOnYou(unittest.TestCase):
    """Every wait names what it waits on, its view shows the blocker's owner, and that owner's page lists it."""

    PHRASES = ("lists what waits on", "names nothing it waits on", "waits on itself", "but not who owns")
    SEEN, MINE = "![[W.base#Waiting on you]]\n", "![[W.base#Mine]]\n"

    def test_waits(self):
        cases = [
            # (case, the notes, the columns of view Mine, the phrase each warning holds, how many)
            ("the blocker's owner lists what waits on it", {"A.md": task("Ann", ["B"]), "B.md": task("Bo"),
                                                            "Bo.md": "# Bo\n" + self.SEEN}, "formula.waiting_for, formula.blocker_owner", None, 0),
            ("the blocker's owner lists only its own work", {"A.md": task("Ann", ["B"]), "B.md": task("Bo"),
                                                             "Bo.md": "# Bo\n" + self.MINE}, "what", "lists what waits on", 1),
            ("a wait on its own owner's note", {"A.md": task("Ann", ["B"]), "B.md": task("Ann")}, "what", None, 0),
            ("a done blocker", {"A.md": task("Ann", ["B"]), "B.md": task("Bo", done=True)}, "what", None, 0),
            ("a done waiter", {"A.md": task("Ann", ["B"], done=True), "B.md": task("Bo")}, "what", None, 0),
            ("blocked, naming nothing", {"A.md": task("Ann", blocked=True)}, "what", "names nothing it waits on", 1),
            ("blocked, naming its blocker", {"A.md": task("Ann", ["B"], blocked=True), "B.md": task("Ann")}, "what", None, 0),
            ("a cycle", {"A.md": task("Ann", ["B"]), "B.md": task("Ann", ["A"])}, "what", "waits on itself", 1),
            ("a view shows the wait, not its owner", {}, "formula.waiting_for", "but not who owns", 1),
            ("a view shows the wait and its owner", {}, "formula.waiting_for, formula.blocker_owner", None, 0),
            ("an owners column named so, reading another property", {}, "formula.waiting_for, formula.decider_owner", None, 0),
        ]
        for case, notes, columns, phrase, count in cases:
            with self.subTest(case):
                notes = {"Ann.md": "# Ann\n" + self.SEEN, **notes, "W.base": WAITS_BASE.replace("COLUMNS", columns)}
                notes.setdefault("Bo.md", "# Bo\n" + self.SEEN)
                lines, _ = run_lines(notes)
                found = [line for line in lines if any(p in line for p in self.PHRASES)]
                self.assertEqual(len(found), count, lines)
                for line in found:
                    self.assertIn(phrase, line)


class Cases(unittest.TestCase):
    """A case is one person's: a short top written for them, an append-only log, the archive once done."""

    TOP = "Should the branch open on Sundays?\n\n- **Yes:** the rota gains a shift.\n- **No:** it stays closed.\n"
    LOG = "\n## Log\n\n- 2026-12-16: put to her at the staff meeting.\n"

    def case(self, fm, body):
        return f"---\nowner: \"[[Mira Thorne|Mira]]\"\n{fm}\n---\n# C-01 Sunday opening\n\n{body}"

    def test_shape(self):
        cases = [
            # (case, the case note's path, extra frontmatter, its body, warnings expected, a text each one holds)
            ("a short top for its owner", "cases/C-01.md", 'done: false', self.TOP + self.LOG, 0, None),
            ("`what` names its owner", "cases/C-01.md", 'done: false\nwhat: "Mira picks the hours"', self.TOP + self.LOG, 1,
             "names its owner"),
            ("the first line asks someone", "cases/C-01.md", "done: false", "Ask the council about Sundays.\n" + self.LOG, 1,
             "starts with 'ask'"),
            ("seven lines above the log", "cases/C-01.md", "done: false", "a\nb\nc\nd\ne\nf\ng\n" + self.LOG, 1, "7 lines above"),
            ("a log line with no date", "cases/C-01.md", "done: false", self.TOP + "\n## Log\n\n- asked her\n", 1, "dated one-liner"),
            ("wraps a note that is no case", "cases/C-01.md", 'done: false\nwraps: "[[Mira Thorne]]"', self.TOP + self.LOG, 1,
             "is no case"),
            ("a done case outside the archive", "cases/C-01.md", "done: true", self.TOP + self.LOG, 1, "Archive/"),
            ("a done case in the archive", "cases/Archive/C-01.md", "done: true", self.TOP + self.LOG, 0, None),
            ("a note with no log is no case", "cases/C-01.md", 'done: true\nwhat: "Mira picks"', "Ask Mira.\n", 0, None),
        ]
        for case, path, fm, body, count, text in cases:
            with self.subTest(case):
                lines, _ = run_lines({path: self.case(fm, body), "people/Mira Thorne.md": "# Mira Thorne\n"})
                warns = [line for line in lines if " case: " in line]
                self.assertEqual(len(warns), count, lines)
                for line in warns:
                    self.assertIn(text, line)

    def test_log_base(self):
        """With --log-base, a log line the base revision has is never rewritten."""
        for case, new_log, count in [("a line added", "- 2026-12-16: a\n- 2026-12-17: b\n", 0),
                                     ("a line rewritten", "- 2026-12-16: a, edited\n", 1)]:
            with self.subTest(case), tempfile.TemporaryDirectory() as vault:
                path = os.path.join(vault, "C-01.md")
                git = ["git", "-C", vault, "-c", "user.name=t", "-c", "user.email=t@example.com"]
                for log, commit in (("- 2026-12-16: a\n", True), (new_log, False)):
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(self.case("done: false", self.TOP + "\n## Log\n\n" + log))
                    if commit:
                        subprocess.run(["git", "init", "-q", vault], check=True)
                        subprocess.run(git + ["add", "."], check=True)
                        subprocess.run(git + ["commit", "-q", "-m", "x"], check=True)
                p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, vault, "--log-base", "HEAD"], capture_output=True,
                                   text=True, encoding="utf-8")
                self.assertEqual(len([l for l in p.stdout.splitlines() if "append-only" in l]), count, p.stdout)


class PlainLinks(unittest.TestCase):
    """Whatever can be a link is a link: a property that holds links holds no plain names."""

    def test_values(self):
        cases = [
            # (case, the second note's property, warnings expected, a text each one holds)
            ("a link like the first note's", 'owner: "[[Bo]]"', 0, None),
            ("the plain name of a note", 'owner: "Bo"', 1, "write [[Bo]]"),
            ("a plain name with no note", 'owner: "Town hall"', 1, "no note has this name"),
            ("a placeholder word", 'owner: "nobody"', 0, None),
            ("a list with one plain name", 'owner: ["[[Ann]]", "Bo"]', 1, "write [[Bo]]"),
            ("a property that holds no links", 'kind: "Bo"', 0, None),
            ("a label beside a link is the other check's", 'owner: "🔧 [[Bo]]"', 0, None),
        ]
        for case, prop, count, text in cases:
            with self.subTest(case):
                lines, _ = run_lines({"A.md": '---\nowner: "[[Ann]]"\nkind: "ask"\nwhy: "it waits on [[Bo]] for now"\n---\n# A\n',
                                      "B.md": f"---\n{prop}\n---\n# B\n", "Ann.md": "# Ann\n", "Bo.md": "# Bo\n"})
                warns = [line for line in lines if "plain text in a property of links" in line]
                self.assertEqual(len(warns), count, lines)
                for line in warns:
                    self.assertIn(text, line)


class MermaidEdges(unittest.TestCase):
    """A reversed edge loses its arrowhead in Obsidian; an id label needs the table to be read."""

    def test_edges(self):
        cases = [
            # (case, the diagram's lines, warnings expected)
            ("a forward read", "flowchart TB\n  S -.->|desk reads new loans| R", 0),
            ("a reversed dotted edge", "flowchart TB\n  R <-.-|new loans| S", 1),
            ("a reversed edge with a quoted label", 'flowchart TB\n  R <-- "new loans" --- S', 1),
            ("both ways is forward", "flowchart TB\n  A <-->|typed messages| B\n  C <-.-> D", 0),
            ("a label that starts with an id", "flowchart TB\n  A -->|C3 reads| B", 1),
            ("a label that is a range of ids", "flowchart TB\n  A <-->|K2-K4| B", 1),
            ("a label of group letters", "flowchart TB\n  A -->|M, W| B", 1),
            ("a numbered step", 'flowchart TB\n  A -->|"1 asks"| B', 0),
            ("a node id after a label", "flowchart TB\n  S1 -->|3 slip for the list| S2", 0),
            ("words in capitals", "flowchart TB\n  A -->|HTTPS, from the kit| B\n  B -->|TODO, DONE, ASK| C", 0),
            ("a state move with an id", "stateDiagram-v2\n  [*] --> raised: W1 a check fails", 1),
            ("a state move in words", "stateDiagram-v2\n  [*] --> raised: a check fails", 0),
            ("a sequence is not a flowchart", "sequenceDiagram\n  A->>B: C3 reads", 0),
        ]
        for case, diagram, count in cases:
            with self.subTest(case):
                lines, _ = run_lines({"a.md": f"# A\n```mermaid\n{diagram}\n```\n"})
                warns = [line for line in lines if line.startswith("WARN") and "Mermaid" in line]
                self.assertEqual(len(warns), count, lines)


DASHED = "  classDef ext fill:#64748b33,stroke:#64748b,stroke-dasharray:4 3"


def path_of(n):
    return "\n".join(f"  N{i} -->|{i}| N{i + 1}" for i in range(1, n + 1))


class OverviewCharts(unittest.TestCase):
    """Spacing below Mermaid's default and invisible links squeeze a chart; an overview draws its main path only, forward;
    a part drawn twice splits one flow into separate charts."""

    PHRASES = ("below Mermaid's default", "invisible link", "labelled arrows", "points back up the path", "drawn twice",
               "frame to frame", "untitled fold")

    def test_charts(self):
        legend = "Diagram legend.md"
        cases = [
            # (case, note name, the diagram's lines, warning phrase expected or None)
            ("default spacing", "a.md", "flowchart TB\n  A --> B", None),
            ("rank spacing squeezed", "a.md",
             '%%{init: {"flowchart": {"rankSpacing": 1, "nodeSpacing": 20}}}%%\nflowchart TB\n  A --> B',
             "below Mermaid's default"),
            ("spacing in a config block", "a.md", "---\nconfig:\n  flowchart:\n    nodeSpacing: 10\n---\nflowchart TB\n  A --> B",
             "below Mermaid's default"),
            ("spacing at or above the default", "a.md",
             '%%{init: {"flowchart": {"rankSpacing": 50, "nodeSpacing": 80}}}%%\nflowchart TB\n  A --> B', None),
            ("an invisible link", "a.md", "flowchart TB\n  A --> B\n  A ~~~ B", "invisible link"),
            ("the legend stacks its rows with invisible links", legend, "flowchart TB\n  A --> B\n  A ~~~ B", None),
            ("an overview at the cap", "0a Overview.md", "flowchart TB\n" + path_of(12), None),
            ("an overview over the cap", "0a Overview.md", "flowchart TB\n" + path_of(13), "labelled arrows"),
            ("a zoomed chart over the cap", "1a Zoom.md", "flowchart TB\n" + path_of(13), None),
            ("an overview arrow back up the path", "0a Overview.md",
             "flowchart TB\n  A -->|1 asks| B\n  B -->|2| C(catalogue):::store\n  C ==>|3 blocked| B", "points back up the path"),
            ("an arrow back up a path whose numbers take their period", "0a Overview.md",
             "flowchart TB\n  A -->|1. asks| B\n  B -->|2.| C\n  C ==>|3. blocked| B", "points back up the path"),
            ("an unnumbered arrow back up the path", "0a Overview.md",
             "flowchart TB\n  A -->|1| B\n  B -- 2 slips --> C\n  C -->|stacks record| B", "points back up the path"),
            ("a bracket inside a quoted box", "0a Overview.md",
             'flowchart TB\n  A -->|1| B\n  B -->|2| C["x [y] z"]\n  C["x [y] z"] -->|3 back| A', "points back up the path"),
            ("a repeated box in the overview", "0a Overview.md",
             "flowchart TB\n  CH{{van}} -->|1| G[desk]\n  G -->|2| CH2{{van}}", "drawn twice"),
            ("the last step closes the loop to the outside part", "0a Overview.md",
             f"flowchart TB\n{DASHED}\n  P([visitor]) -->|1| CH{{{{loan network}}}}:::ext\n  CH -->|2| G[desk]\n  G -->|3| CH", None),
            ("the outside part set by a class line", "0a Overview.md",
             f"flowchart TB\n{DASHED}\n  P -->|1| CH\n  CH -->|2| G\n  G -->|3| CH\n  class CH ext", None),
            ("the outside part starts step 1", "0a Overview.md",
             f"flowchart TB\n{DASHED}\n  CH{{{{loan network}}}}:::ext -->|1| ING[post room]\n  ING -->|2| G[desk]\n  G -->|3| CH", None),
            ("a step from frame to frame", "1a Zoom.md",
             'flowchart TB\n  subgraph S1[in]\n    A[desk] -->|1 asks| B[shelf]\n  end\n  subgraph S2[out]\n'
             '    C[van]\n  end\n  S1 -->|2 slip for the list| S2', "frame to frame"),
            ("a step with its period from frame to frame", "1a Zoom.md",
             'flowchart TB\n  subgraph S1[in]\n    A[desk]\n  end\n  subgraph S2[out]\n    C[van]\n  end\n'
             '  S1 -->|2. slip for the list| S2', "frame to frame"),
            ("an arrow at an untitled fold", "1a Zoom.md",
             'flowchart TB\n  subgraph S1[" "]\n    direction LR\n    A[desk] --> B[shelf]\n  end\n'
             '  style S1 fill:none,stroke:none\n  G{{gate}}\n  S1 --> G\n  G -->|go| C[van]', "untitled fold"),
            ("arrows only inside an untitled fold", "1a Zoom.md",
             'flowchart TB\n  subgraph S1[" "]\n    A[desk] --> B[shelf]\n  end\n  S1 ~~~ C[van]', "invisible link"),
            ("an arrow at a titled fold", "1a Zoom.md",
             'flowchart TB\n  subgraph S1["On alpha"]\n    A[desk] --> B[shelf]\n  end\n  G{{gate}} --> S1', None),
            ("a step from a part to a named group", "1a Zoom.md",
             'flowchart TB\n  A[desk] ==>|5 starts| S2\n  subgraph S2[stacks team]\n    C[picker]\n  end', None),
            ("an unnumbered link between frames", "1a Zoom.md",
             'flowchart TB\n  subgraph S1[in]\n    A[desk]\n  end\n  subgraph S2[out]\n    C[van]\n  end\n'
             '  S1 -.->|reads the store| S2', None),
            ("a middle step back to the outside part", "0a Overview.md",
             f"flowchart TB\n{DASHED}\n  P -->|1| CH:::ext\n  CH -->|2| G\n  G -->|3| CH\n  G -->|4| X", "points back up the path"),
            ("a part drawn twice across frames", "1b Zoom.md",
             'flowchart TB\n  subgraph F1[in]\n    A[("hold<br>shelf<br>log")] --> B[desk]\n  end\n'
             '  subgraph F2[out]\n    A2[("hold shelf log")] -.->|reads| C[picker]\n  end\n  F1 --> F2', "drawn twice"),
            ("a part drawn in a frame and outside it", "1b Zoom.md",
             'flowchart TB\n  OP(librarian) --> G[desk]\n  subgraph F1[team]\n    OP2(librarian) --> X[van]\n  end', "drawn twice"),
            ("two boxes of one name in one frame of a zoom", "1b Zoom.md",
             "flowchart TB\n  A(librarian) --> B[desk]\n  C(librarian) --> B", None),
            ("a frame named like a part is not a part", "1b Zoom.md",
             "flowchart TB\n  subgraph R[desk]\n    A[desk] --> B[shelf]\n  end", None),
            ("the legend draws A and B in every row", legend,
             'flowchart LR\n  A1[A] --> B1[B]\n  subgraph F["group"]\n    F1[A] ~~~ F2[B]\n  end', None),
            ("both ways is not back", "0a Overview.md", "flowchart TB\n  A -->|1| B\n  B -->|2| C\n  C <-->|typed| B", None),
            ("a zoomed chart may loop", "2c Zoom.md", "flowchart TB\n  A -->|1| B\n  B -->|2| C\n  C -->|3 blocked| B", None),
        ]
        for case, name, diagram, phrase in cases:
            with self.subTest(case):
                lines, _ = run_lines({name: f"# A\n```mermaid\n{diagram}\n```\n"})
                found = [line for line in lines if any(p in line for p in self.PHRASES)]
                self.assertEqual(len(found), 0 if phrase is None else 1, lines)
                for line in found:
                    self.assertIn(phrase, line)


def note(tag, *headings):
    return f"---\ntags: [{tag}]\n---\n# Title\n" + "".join(f"\n## {h}\n\ntext\n" for h in headings)


class FoldEdges(unittest.TestCase):
    """An arrow at an untitled fold (subgraph S1[" "]) lands mid-row; each case is one way Mermaid
    writes an edge, so the check reads every form of it."""

    HEAD = 'flowchart TB\n  subgraph S1[" "]\n    direction LR\n    X1 --> X2\n  end\n  subgraph T1["Titled"]\n    Y1\n  end\n'
    CASES = [
        # (edge line, untitled folds it links)
        ("A --> S1", ["S1"]),
        ("S1 -->|go| B", ["S1"]),
        ("S1 -- go --> B", ["S1"]),
        ("A & S1 --> B", ["S1"]),
        ("S1 & A --> B", ["S1"]),
        ("A --> B & S1", ["S1"]),
        ("A --> S1;", ["S1"]),
        ("A --> B; B --> S1", ["S1"]),
        ('A["a; b"] --> S1', ["S1"]),
        ('A["x; S1"] --> B', []),
        ("A -.-> S1", ["S1"]),
        ("A ==> S1", ["S1"]),
        ("A <-->|2 asks| S1", ["S1"]),
        ("A --> B --> S1", ["S1"]),
        ("S1:::cls --> B", ["S1"]),
        ("A --- S1", ["S1"]),
        ("S1 ~~~ B", []),
        ("A --> T1", []),
        ('A["S1 label"] --> B', []),
        ("X1 --> X2", []),
        ("style S1 fill:none,stroke:none", []),
        ("%% A --> S1", []),
        ("%%A --> S1", []),
    ]

    def test_edges(self):
        sys.path.insert(0, os.path.dirname(SCRIPT))
        import check_vault
        for line, expected in self.CASES:
            with self.subTest(line):
                self.assertEqual(check_vault.fold_edges(self.HEAD + "  " + line + "\n"), expected)


class Templates(unittest.TestCase):
    """Every note type in use has a template, and a note keeps its template's headings."""

    PHRASES = ("no template", "template's heading", "as a row")

    def test_templates(self):
        tpl = {"templates/Scenario template.md": note("v/scenario", "How it goes", "What each part did")}
        cases = [
            # (case, notes, warning phrases expected, in order)
            ("a note with its template's headings", {**tpl, "s/a.md": note("v/scenario", "How it goes", "What each part did")}, []),
            ("a heading with words added after the template's", {
                **tpl, "s/a.md": note("v/scenario", "How it goes", "What each part did, and when")}, []),
            ("a note missing a heading", {**tpl, "s/a.md": note("v/scenario", "How it goes")}, ["template's heading"]),
            ("a type with no template", {**tpl, "q/a.md": note("v/question"), "q/b.md": note("v/question")}, ["no template"]),
            ("no templates folder", {"q/a.md": note("v/question")}, ["no template"]),
            ("the templates folder Obsidian is set to", {
                ".obsidian/templates.json": '{"folder": "copy-me"}', "copy-me/Question.md": note("v/question"),
                "q/a.md": note("v/question")}, []),
            ("a note with no properties", {**tpl, "a.md": "# A\n"}, []),
            ("a plain doc with tags, outside the manifest", {
                **tpl, ".obsidianate/manifest.json": '["s/a.md"]', "keep/post.md": note("blog")}, []),
            ("a note with an id, outside the manifest", {
                **tpl, ".obsidianate/manifest.json": "[]", "q/Q-1 A.md": note("v/question").replace("---\ntags", "---\nid: Q-1\ntags")},
             ["no template"]),
            ("a base that shows the template as a row", {
                **tpl, "bases/S.base": 'filters:\n  and:\n    - file.hasTag("v/scenario")\nviews:\n  - type: table\n    name: All\n'},
             ["as a row"]),
            ("a base that keeps to its own folder", {
                **tpl, "bases/S.base": 'filters:\n  and:\n    - file.inFolder("s")\n    - file.hasTag("v/scenario")\n'
                                      'views:\n  - type: table\n    name: All\n'}, []),
            ("a view that lists the type without the folder", {
                **tpl, "bases/S.base": 'views:\n  - type: table\n    name: All\n    filters:\n      or:\n'
                                      '        - file.hasTag("v/scenario")\n        - file.hasTag("v/other")\n'}, ["as a row"]),
            ("a base that leaves the templates out", {
                **tpl, "bases/S.base": 'filters:\n  and:\n    - file.hasTag("v/scenario")\n    - \'!file.inFolder("templates")\'\n'
                                      'views:\n  - type: table\n    name: All\n'}, []),
        ]
        for case, notes, phrases in cases:
            with self.subTest(case):
                lines, _ = run_lines(notes)
                found = [line for line in lines if any(p in line for p in self.PHRASES)]
                self.assertEqual(len(found), len(phrases), lines)
                for line, phrase in zip(found, phrases):
                    self.assertIn(phrase, line)


if __name__ == "__main__":
    unittest.main()
