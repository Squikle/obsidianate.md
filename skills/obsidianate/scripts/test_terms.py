"""Tests for terms.py. Run: python3 -X utf8 -m unittest discover -s skills/obsidianate/scripts -p 'test_*.py'"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terms  # noqa: E402

FM = "---\nwhat: x\n---\n"
ILL = "[[Interlibrary loan|ILL]]"
NOTES = {
    "concepts/Interlibrary loan.md": "---\ntype: concept\naliases: [ILL]\n---\n# Interlibrary loan\n",
    "concepts/Hold shelf.md": "---\ntags: [x]\n---\n# Hold shelf\n",
    "concepts/All concepts.md": "---\ntype: view\n---\n# All concepts\n",
    "templates/Concept template.md": "---\ntype: concept\n---\n# The thing\n",
    "cases/Archive/Old idea.md": "---\ntype: concept\n---\n# Old idea\n",
    "desk/Return slot.md": "---\ntype: concept\naliases:\n  - drop box\n  - \"book drop\"\n---\n# Return slot\n",
    "concepts/Glossary.md": "---\nwhat: x\n---\n# Glossary\n## ILL\nx\n## hold shelf\nx\n## ILL desk\nx\n## ISBN\nx\n"
                            "## ID\nx\n## Loan, renewal\nx\n## `due_date`\nx\n## C# shelf\nx\n"
                            "**Lead words:** a paragraph.\n## Places\n\n- **Reading room:** the front room.\n"
                            "- **Back office**: staff only. ^back-office\n- **reading room:** a second line.\n"
                            "## Kinds\n### Ledger\nx\n"
                            "```\n## Not a heading\n- **Fenced word:** x\n```\n",
}


class Index(unittest.TestCase):
    """Concept notes give their name and aliases; a Glossary gives each one-term heading no concept owns."""

    def test_index(self):
        self.assertEqual(terms.term_index(NOTES), {
            "Interlibrary loan": "Interlibrary loan", "ILL": "Interlibrary loan", "Hold shelf": "Hold shelf",
            "Return slot": "Return slot", "drop box": "Return slot", "book drop": "Return slot",
            "ILL desk": "Glossary#ILL desk", "ISBN": "Glossary#ISBN", "Reading room": "Glossary",
            "Back office": "Glossary#^back-office", "Ledger": "Glossary#Ledger"})

    def test_two_glossaries_link_by_path(self):
        notes = {"a/Glossary.md": "---\nwhat: x\n---\n## Shelf mark\n",
                 "b/Glossary.md": "---\nwhat: x\n---\n## Due slip\nx\n- **Fine slip:** x\n"}
        self.assertEqual(terms.term_index(notes), {"Shelf mark": "a/Glossary#Shelf mark",
                                                   "Due slip": "b/Glossary#Due slip", "Fine slip": "b/Glossary"})

    def test_no_terms(self):
        """A vault with no concept note and no Glossary changes nothing and warns about nothing."""
        notes = {"plan/A.md": FM + "Ask for an ILL today.\n", "people/Ann.md": FM + "# Ann\n"}
        index = terms.term_index(notes)
        self.assertEqual(index, {})
        self.assertEqual(terms.link_first("plan/A.md", notes["plan/A.md"], index), notes["plan/A.md"])
        self.assertEqual(terms.warnings(notes), [])


class Terms(unittest.TestCase):
    """The first plain mention of a concept's name or alias, or of a Glossary entry, in a note links to it."""

    BODIES = [
        # (body under FM, the body after --fix-links, or None when nothing changes)
        ("Ask for an ILL today.\n", f"Ask for an {ILL} today.\n"),
        (f"Ask for an {ILL}; ILL again.\n", None),
        ("ILL and ILL.\nILL.\n", f"{ILL} and ILL.\nILL.\n"),
        ("| a | ILL |\n", "| a | [[Interlibrary loan\\|ILL]] |\n"),
        ("> | a | ILL |\n", "> | a | [[Interlibrary loan\\|ILL]] |\n"),
        ("`ILL` x\n```mermaid\nA[ILL] --> B\n```\n~~~\nILL\n~~~\n````md\n```\nILL\n```\n````\n", None),
        ("# ILL\n## On ILL\n> [!info]- ILL\n", None),
        ("https://x.io/ILL and [ILL](https://x.io) and <https://x.io/ILL> and [ILL][1]\n", None),
        ("[[Other|ILL]] and ![[ILL pictured]]\n", None),
        ("[[Glossary#ILL|ILL]] then ILL\n", None),
        ("[[#ILL desk]], ILL desk\n", "[[#ILL desk]], [[Glossary#ILL desk|ILL desk]]\n"),
        ("C-ILL, ILLs, ILL-only/x, x/ILL, #ILL, ILL.md\n", None),
        ("the ILL desk for an ILL\n", f"the [[Glossary#ILL desk|ILL desk]] for an {ILL}\n"),
        ("ISBN and ID and Loan and due_date\n", "[[Glossary#ISBN|ISBN]] and ID and Loan and due_date\n"),
        ("a hold shelf, Hold shelf\n", "a [[Hold shelf|hold shelf]], Hold shelf\n"),
        ("Hold shelf first\n", "[[Hold shelf]] first\n"),
        ("the book drop, then the Return slot\n", "the [[Return slot|book drop]], then the Return slot\n"),
        ("All concepts and Glossary\n", None),
        ("%%ILL%% and\n%%\nILL\n%%\n", None),
        ("## Log\n- 2026-01-02: ILL sent\n## Next\nILL\n", f"## Log\n- 2026-01-02: ILL sent\n## Next\n{ILL}\n"),
        ("| ILL | ISBN |\n|---|:--|\n| ILL | x |\n> | ILL |\n> | --- |\n",
         "| ILL | ISBN |\n|---|:--|\n| [[Interlibrary loan\\|ILL]] | x |\n> | ILL |\n> | --- |\n"),
        ("> [!info]- Chart\n> ```mermaid\n> A[ILL] --> B\n> ```\n", None),
        ("> [!info]- ILL\n> ## ILL\n>### On ILL\n", None),
        ("> [!note] Title\n> uses ILL\n", f"> [!note] Title\n> uses {ILL}\n"),
        ("the reading room and the back office\n",
         "the [[Glossary|reading room]] and the [[Glossary#^back-office|back office]]\n"),
        ("[[Glossary|Reading room]] then reading room\n", None),
        ("[[Glossary]] then reading room\n", "[[Glossary]] then [[Glossary|reading room]]\n"),
        ("| a | back office |\n", "| a | [[Glossary#^back-office\\|back office]] |\n"),
        ("a Ledger\n", "a [[Glossary#Ledger|Ledger]]\n"),
        ("Places, Kinds, Not a heading, Fenced word, lead words\n", None),
        ("Concept template and Old idea\n", None),
    ]
    NOTES_CASES = [
        # (note, whole text, text after --fix-links, or None)
        ("plan/A.md", "---\r\nwhat: x\r\n---\r\na ILL\r\nb\r\n", f"---\r\nwhat: x\r\n---\r\na {ILL}\r\nb\r\n"),
        ("plan/A.md", "---\nwhat: ILL\n---\n# A\n", None),
        ("plan/Plain.md", "A plain doc keeps its ILL.\n", None),
        ("concepts/Interlibrary loan.md", "---\ntype: concept\naliases: [ILL]\n---\nILL goes to the hold shelf.\n",
         "---\ntype: concept\naliases: [ILL]\n---\nILL goes to the [[Hold shelf|hold shelf]].\n"),
        ("concepts/Glossary.md", FM + "## ISBN\nAn ISBN, a hold shelf.\n", None),
        ("journal/2026-12-20 x.md", FM + "ILL\n", None),
        ("changelog/x.md", FM + "ILL\n", None),
        ("raw/x.md", FM + "ILL\n", None),
        ("templates/x.md", FM + "ILL\n", None),
        ("cases/Archive/x.md", FM + "ILL\n", None),
        ("archive/x.md", FM + "ILL\n", None),
        ("reports/Status.md", FM + "ILL\n", None),
        ("plan/reports/x.md", FM + "ILL\n", None),
        ("README.md", FM + "ILL\n", None),
        ("plan/AGENTS.md", FM + "ILL\n", None),
        ("CLAUDE.md", FM + "ILL\n", None),
    ]

    def cases(self):
        return [("plan/A.md", FM + body, None if fixed is None else FM + fixed) for body, fixed in self.BODIES] \
            + self.NOTES_CASES

    def test_fix_links(self):
        for rel, text, fixed in self.cases():
            with self.subTest((rel, text)):
                notes = {**NOTES, rel: text}
                got = terms.link_first(rel, text, terms.term_index(notes))
                self.assertEqual(got, text if fixed is None else fixed)
                self.assertEqual(terms.link_first(rel, got, terms.term_index({**notes, rel: got})), got)

    def test_check(self):
        for rel, text, fixed in self.cases():
            with self.subTest((rel, text)):
                got = [m for r, m in terms.warnings({**NOTES, rel: text}) if r == rel]
                if fixed is None:
                    self.assertEqual(got, [])
                    continue
                first = next(n for n, (a, b) in enumerate(zip(text.split("\n"), fixed.split("\n")), 1) if a != b)
                self.assertTrue(got and got[0].startswith(f"line {first}: unlinked term '"), got)
        self.assertEqual(terms.warnings({**NOTES, "plan/A.md": FM + "| a | ILL |\n"}),
                         [("plan/A.md", "line 4: unlinked term 'ILL'; link its first mention as "
                                        "[[Interlibrary loan\\|ILL]] (check_vault.py --fix-links does it)")])
        self.assertEqual(terms.warnings({**NOTES, "plan/A.md": FM + "ILL and ISBN\n"}),
                         [("plan/A.md", f"line 4: unlinked term 'ILL'; link its first mention as {ILL} "
                                        "(check_vault.py --fix-links does it)"),
                          ("plan/A.md", "line 4: unlinked term 'ISBN'; link its first mention as "
                                        "[[Glossary#ISBN|ISBN]] (check_vault.py --fix-links does it)")])
        self.assertEqual(terms.warnings({**NOTES, "plan/A.md": FM + "| a | reading room |\n"}),
                         [("plan/A.md", "line 4: unlinked term 'reading room'; link its first mention as "
                                        "[[Glossary\\|reading room]] (check_vault.py --fix-links does it)")])


class Settings(unittest.TestCase):
    """A word in `not_terms` links nothing; a note in a skipped folder keeps its words and gives no term."""

    def test_not_terms(self):
        """`not_terms` drops a concept's alias and Glossary entries, in any case; the other terms still link."""
        words = ["ill", "READING ROOM", "Ledger"]
        self.assertEqual(terms.term_index(NOTES, not_terms=words), {
            "Interlibrary loan": "Interlibrary loan", "Hold shelf": "Hold shelf",
            "Return slot": "Return slot", "drop box": "Return slot", "book drop": "Return slot",
            "ILL desk": "Glossary#ILL desk", "ISBN": "Glossary#ISBN", "Back office": "Glossary#^back-office"})
        text = FM + "Ask for an ILL in the reading room, a Ledger by the hold shelf.\n"
        notes = {**NOTES, "plan/A.md": text}
        self.assertEqual(terms.link_first("plan/A.md", text, terms.term_index(notes, not_terms=words)),
                         FM + "Ask for an ILL in the reading room, a Ledger by the [[Hold shelf|hold shelf]].\n")
        self.assertEqual([m.split(";")[0] for r, m in terms.warnings(notes, not_terms=words) if r == "plan/A.md"],
                         ["line 4: unlinked term 'hold shelf'"])

    def test_skip_dirs(self):
        """A folder name matches at any depth; a folder path, from the vault's root; either in any case."""
        skip = terms.SKIP_DIRS | {"copy-me", "meta/tpl"}
        notes = {**NOTES, "copy-me/Shelving.md": "---\ntype: concept\n---\n# Shelving\n",
                 "meta/tpl/Front desk.md": "---\ntype: concept\n---\n# Front desk\n"}
        self.assertTrue({"Shelving", "Front desk"} <= set(terms.term_index(notes)))
        index = terms.term_index(notes, skip_dirs=skip)
        self.assertFalse({"Shelving", "Front desk"} & set(index))
        cases = [
            # (note, whether it keeps its words)
            ("copy-me/x.md", True), ("a/Copy-Me/x.md", True), ("meta/tpl/x.md", True), ("META/Tpl/b/x.md", True),
            ("templates/x.md", True), ("a/meta/tpl/x.md", False), ("meta/x.md", False), ("copy-me.md", False),
        ]
        for rel, kept in cases:
            with self.subTest(rel):
                text = FM + "an ILL\n"
                self.assertEqual(terms.link_first(rel, text, index, skip_dirs=skip), text if kept else FM + f"an {ILL}\n")
                self.assertEqual(len([r for r, _ in terms.warnings({**notes, rel: text}, skip_dirs=skip) if r == rel]),
                                 0 if kept else 1)

    def test_vault_settings(self):
        """Settings that are missing, no JSON or of another shape are read as none; a word list keeps its strings."""
        cases = [
            # (case, .obsidianate/vault.json or None, .obsidian/templates.json or None, not_terms, folders added)
            ("no settings", None, None, (), set()),
            ("words and a folder", '{"docs": "built", "not_terms": ["Draft", "check"]}', '{"folder": "/copy-me/"}',
             ("Draft", "check"), {"copy-me"}),
            ("a nested folder", None, '{"folder": "meta/tpl"}', (), {"meta/tpl"}),
            ("no JSON", '{"not_terms": [', "{folder", (), set()),
            ("JSON that is no object", '["Draft"]', '"copy-me"', (), set()),
            ("values of another type", '{"not_terms": "Draft"}', '{"folder": 5}', (), set()),
            ("a list with values that are no words", '{"not_terms": ["Draft", 3, null, ["x"], " "]}', '{"folder": " "}',
             ("Draft",), set()),
        ]
        for case, settings, templates, words, folders in cases:
            with self.subTest(case), tempfile.TemporaryDirectory() as vault:
                for rel, text in ((terms.VAULT_SETTINGS, settings), (terms.TEMPLATES_SETTINGS, templates)):
                    if text is not None:
                        os.makedirs(os.path.dirname(os.path.join(vault, rel)), exist_ok=True)
                        with open(os.path.join(vault, rel), "w", encoding="utf-8") as fh:
                            fh.write(text)
                self.assertEqual(terms.vault_settings(vault), (words, frozenset(terms.SKIP_DIRS | folders)))


class Aliases(unittest.TestCase):
    """`aliases` belong on concept notes only: elsewhere they hide an old name the link check cannot see."""

    def test_alias_notes(self):
        notes = {**NOTES, "people/Ann.md": "---\naliases: [Annie]\n---\n# Ann\n",
                 "decisions/D-01 x.md": "---\nid: D-01\naliases:\n  - D1\n---\n# D-01 x\n",
                 "plan/Plain.md": "aliases: [x]\n"}
        self.assertEqual([rel for rel, _ in terms.alias_warnings(notes)], ["decisions/D-01 x.md", "people/Ann.md"])


if __name__ == "__main__":
    unittest.main()
