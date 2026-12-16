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


if __name__ == "__main__":
    unittest.main()
