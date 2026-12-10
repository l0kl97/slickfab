"""Architektur-Vokabular, Architektur-Abschnitt der Spec und Hinweis in grill.

Erwartete Wortlaute stammen aus dem Auftrag (Begriffe, Löschtest, die zwei
Merksätze, die vier Fragen, höchstens zwei Zeilen in grill), nicht aus den
Dateien selbst. Gleichheit der eingebetteten Kopie mit der Quelle prüft
test_contract_blocks; hier geht es um Inhalt, Ort und Umfang.
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = "docs/architecture.md"
BLOCK = re.compile(r"<!-- vertrag:architektur -->\n(.*?)<!-- /vertrag:architektur -->", re.S)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def block(rel):
    found = BLOCK.findall(read(rel))
    return found[0] if len(found) == 1 else None


class VocabularySourceTest(unittest.TestCase):
    """Eine Quelle, kompakter Kern: Begriffe je eine Zeile, Löschtest, zwei Merksätze."""

    def setUp(self):
        self.body = block(SOURCE)
        self.assertIsNotNone(self.body, "%s braucht genau einen Block vertrag:architektur" % SOURCE)

    def test_each_term_has_one_line(self):
        terms = ("Module", "Interface", "Depth", "Seam", "Adapter", "Leverage", "Locality")
        for term in terms:
            with self.subTest(term=term):
                lines = [l for l in self.body.splitlines() if l.startswith("- **%s:**" % term)]
                self.assertEqual(len(lines), 1, term)

    def test_interface_names_its_four_parts(self):
        line = [l for l in self.body.splitlines() if l.startswith("- **Interface:**")][0]
        self.assertIn("signature, invariants, allowed order of calls, error cases", line)

    def test_deletion_test(self):
        self.assertIn("- **Deletion test:** imagine the module gone and its callers doing its work. "
                      "If the complexity vanishes, it was a pass-through; if it spreads into the "
                      "callers, the module earns its place.", self.body)

    def test_two_maxims(self):
        self.assertIn("- **The interface is the test surface.**", self.body)
        self.assertIn("- **One adapter is a hypothetical seam; two make a real one.**", self.body)

    def test_nothing_is_forced_without_a_module_map(self):
        self.assertIn("In a repo without a module map, all of this is a recommendation, "
                      "not a requirement.", self.body)

    def test_core_stays_compact(self):
        # Auflage des Leads: eingebetteter Kern höchstens rund 20 Zeilen.
        self.assertLessEqual(len(self.body.rstrip("\n").splitlines()), 20)

    def test_explanations_stay_in_the_source(self):
        text = read(SOURCE)
        self.assertIn("## Explanations", text.split("<!-- /vertrag:architektur -->", 1)[1])

    def test_only_spec_embeds_the_block_so_far(self):
        import glob
        users = sorted(os.path.relpath(p, ROOT)
                       for p in glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))
                       if "<!-- vertrag:architektur -->" in read(os.path.relpath(p, ROOT)))
        # Freigabe des Leads: review bettet für die Befundkategorie „Architektur“ als zweiter ein.
        self.assertEqual(users, ["skills/review/SKILL.md", "skills/spec/SKILL.md"])


class ResearchNoteTest(unittest.TestCase):
    """Quellenhinweis in docs/research/ mit Lizenz."""

    def test_names_sources_and_licence(self):
        text = read("docs/research/architektur.md")
        self.assertIn("John Ousterhout, „A Philosophy of Software Design“", text)
        self.assertIn("[mattpocock/skills](https://github.com/mattpocock/skills)", text)
        self.assertRegex(text, r"`codebase-design`.*\| MIT \|")

    def test_source_links_the_research_note(self):
        self.assertIn("(research/architektur.md)", read(SOURCE))

    def test_research_index_links_the_note(self):
        self.assertIn("(architektur.md)", read("docs/research/README.md"))


class SpecArchitectureSectionTest(unittest.TestCase):
    """Spec-Template: Abschnitt Architektur mit vier Fragen, Modulnamen aus ARCHITECTURE.md."""

    def setUp(self):
        self.text = read("skills/spec/SKILL.md")

    def test_template_has_section_with_four_fields(self):
        self.assertIn("## Architektur\n\n"
                      "- **Besitzer:** <the one module that owns the change; the others only call it>\n"
                      "- **Schnittstelle:** <“unchanged”, or before → after: signature, invariants, "
                      "order of calls, error cases>\n"
                      "- **Neues Modul oder Seam:** <“none”, or which one, with the result of the "
                      "deletion test>\n"
                      "- **ADR:** <needed or not, one sentence why>\n", self.text)

    def test_four_questions(self):
        self.assertIn("The section `Architektur` answers four questions: Which module owns the change? "
                      "Does an interface change, and how? Does a new module or seam come into being "
                      "(with the deletion test)? Is an ADR needed?", self.text)

    def test_terms_point_to_the_embedded_block(self):
        self.assertIn("The terms mean what the block `architektur` under `Vertrag` says.", self.text)

    def test_one_owner_and_an_interface_proposal(self):
        self.assertIn("If the change reaches into several modules, you still name exactly one owner "
                      "and propose the interface through which the others reach it.", self.text)
        self.assertIn("If `grill` did not settle owner or interface, classify them as in step 3; "
                      "even if they go back to `grill`, name your proposal.", self.text)

    def test_module_names_from_architecture_md(self):
        self.assertIn("If the repo has an `ARCHITECTURE.md`, the spec uses its module names.", self.text)

    def test_without_module_map_it_is_a_recommendation(self):
        self.assertIn("Without a module map, the section is a recommendation: answer what the repo "
                      "shows and do not invent module names.", self.text)

    def test_reads_architecture_md_with_the_repo(self):
        self.assertIn("`GLOSSARY.md`, `ARCHITECTURE.md`, `docs/adr/`", self.text)


class GrillHintTest(unittest.TestCase):
    """grill: höchstens zwei Zeilen Hinweis, dass offene Architekturfragen dort geklärt werden."""

    HINT = ("Open architecture questions are settled here, not in the spec: which module owns the "
            "change, whether an interface changes, whether a new module or seam is needed.\n"
            "The spec only records the answers in its section `Architektur`.")

    def test_hint_wording(self):
        self.assertIn(self.HINT, read("skills/grill/SKILL.md"))

    def test_at_most_two_lines_about_architecture(self):
        lines = [l for l in read("skills/grill/SKILL.md").splitlines()
                 if re.search(r"architect|Architektur", l, re.I)]
        self.assertLessEqual(len(lines), 2, lines)


if __name__ == "__main__":
    unittest.main()
