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

    def test_only_spec_and_architecture_embed_the_block_so_far(self):
        # Freigabe am Ticket: der Skill architecture bettet denselben Block ein.
        import glob
        users = sorted(os.path.relpath(p, ROOT)
                       for p in glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))
                       if "<!-- vertrag:architektur -->" in read(os.path.relpath(p, ROOT)))
        # Freigabe des Leads: architecture und review betten als zweiter und dritter ein.
        self.assertEqual(users, ["skills/architecture/SKILL.md", "skills/review/SKILL.md",
                                 "skills/spec/SKILL.md"])


class ResearchNoteTest(unittest.TestCase):
    """Quellenhinweis in docs/research/ mit Lizenz."""

    def test_names_sources_and_licence(self):
        text = read("docs/research/architektur.md")
        self.assertIn("John Ousterhout, „A Philosophy of Software Design“", text)
        self.assertIn("[mattpocock/skills](https://github.com/mattpocock/skills)", text)
        self.assertRegex(text, r"`codebase-design`.*\| MIT \|")

    def test_source_links_the_research_note(self):
        self.assertIn("(research/architektur.md)", read(SOURCE))

    def test_names_the_source_of_the_architecture_skill(self):
        text = read("docs/research/architektur.md")
        self.assertIn("- Der Skill `architecture` lehnt sich an `improve-codebase-architecture` an: "
                      "bei oft geänderten Pfaden anfangen, Bericht außerhalb des Repos, danach ein "
                      "Grilling; eigene Texte, eigene Einstufung (stark, prüfenswert, spekulativ).", text)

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


SKILL = "skills/architecture/SKILL.md"


def rule(text, name):
    m = re.search(r"<!-- regel:%s -->\n(.*?)<!-- /regel:%s -->" % (name, name), text, re.S)
    return m.group(1) if m else ""


class ArchitectureSkillTest(unittest.TestCase):
    """Neuer Skill architecture: Wortlaute aus den Akzeptanzkriterien des Tickets."""

    def setUp(self):
        path = os.path.join(ROOT, SKILL)
        self.assertTrue(os.path.isfile(path), "%s fehlt" % SKILL)
        self.text = read(SKILL)
        self.front = self.text.split("\n---\n", 1)[0]

    def test_only_on_request_and_on_opus(self):
        # Nur auf Aufruf; Modell Opus wie der Planer (Entscheidung A am Ticket).
        self.assertIn("\ndisable-model-invocation: true", self.front)
        self.assertIn("\nmodel: opus", self.front)
        self.assertIn("description: Use only when someone asks for it, with “architecture” or "
                      "“where should we improve the architecture?”.", self.front)

    def test_changes_no_code(self):
        self.assertIn("You change no code.", rule(self.text, "einleitung"))
        self.assertIn("never as a big rebuild", rule(self.text, "einleitung"))

    def test_runs_in_the_main_session(self):
        # Kürzung nach dem Review: steht jetzt in derselben Zeile wie „Only when the human calls it“.
        self.assertIn("- Only when the human calls it, for example when a retro keeps finding rework "
                      "caused by coupling between modules. Runs in the main session with the human, "
                      "on Opus: it ends in an interview that only the human can answer.",
                      rule(self.text, "wann"))

    def test_reads_recent_commits_and_prefers_frequent_paths(self):
        part = rule(self.text, "lage-lesen")
        self.assertIn("`git log --since=6.months --name-only --format=` counted per path, and the last "
                      "50 commit subjects.", part)
        self.assertIn("Paths that change often, and paths that change together, are where you look first.",
                      part)

    def test_module_map_uses_floorplan_when_installed(self):
        part = rule(self.text, "modulkarte")
        self.assertIn("If the skill `floorplan` is installed in this session, use it for the map; "
                      "otherwise build the map from folders and imports.", part)
        self.assertIn("You commit nothing", part)

    def test_candidate_definition(self):
        part = rule(self.text, "kandidaten")
        self.assertIn("- it is shallow and passes the deletion test: without it, the complexity would "
                      "vanish or move to one place, not spread;", part)
        self.assertIn("- it causes friction you can show:", part)
        self.assertIn("- deepening it would gain locality or leverage", part)

    def test_three_ratings(self):
        part = rule(self.text, "kandidaten")
        self.assertIn("Rate each candidate `stark` (strong: all three with evidence from the history), "
                      "`prüfenswert` (worth checking: friction shown, gain plausible) or `spekulativ` "
                      "(speculative: a hunch without evidence).", part)
        self.assertIn("Without a module map, every proposal is a recommendation.", part)

    def test_report_outside_the_repo_with_fields_and_top_recommendation(self):
        part = rule(self.text, "bericht")
        # Pre-Push-Review: `${TMPDIR:-/tmp}` in Bash scheitert an der Berechtigungsprüfung.
        self.assertIn("Write the report as Markdown with the Write tool into the temp folder, not into "
                      "the repo: `<temp>/slickfab-architecture-<repo>-<date>.md`, where `<temp>` is the "
                      "system temp folder (`$TMPDIR`, else `/tmp`) or the one your environment names.", part)
        self.assertNotIn("${TMPDIR", self.text)
        # Kürzung nach dem Review: die Felder stehen in einem Satz statt in einer Vorlage.
        self.assertIn("Per candidate, under a heading with the module or files: **Files** (paths), "
                      "**Friction** (what goes wrong today, with commits or findings), **Proposal** "
                      "(the deeper module: what moves inside, the interface callers keep), "
                      "**Expected gain** (locality or leverage, concretely) and **Rating** (`stark`, "
                      "`prüfenswert` or `spekulativ`).", part)
        self.assertNotIn("```", part)
        self.assertIn("a **Top recommendation**, the one candidate you would start with and why", part)
        self.assertIn("ask which one to pursue. Then wait.", part)

    def test_afterwards_grill_architecture_md_adr_spec(self):
        part = rule(self.text, "danach")
        self.assertIn("run `/slickfab:grill` on it in this conversation", part)
        self.assertIn("- a draft of `ARCHITECTURE.md` if the repo has none, otherwise an update of it", part)
        self.assertIn("- an ADR in `docs/adr/` for every decision made or rejected", part)
        self.assertIn("- a spec through `/slickfab:spec`. Preparatory refactorings that the change needs "
                      "first become tickets of their own, before the change itself.", part)
        # Kürzung nach dem Review: „none chosen“ steht nur noch im Ergebnisfeld.
        self.assertNotIn("If the human chooses none", part)

    def test_result_names_report_ratings_and_choice(self):
        part = rule(self.text, "ergebnis")
        self.assertIn("**Report:** <path in the temp folder>", part)
        self.assertIn("**Top recommendation:** <candidate> — <one sentence why>", part)
        self.assertIn("**Chosen by the human:** <candidate> or “none yet”", part)

    def test_planner_wrapper_stays_without_the_step(self):
        # Entscheidung A: kein Bash/Write für den Planer, der Skill läuft in der Hauptsitzung.
        self.assertNotIn("architecture", read("agents/planner.md"))

    def test_model_table_gives_the_planner_opus(self):
        import sys
        sys.path.insert(0, os.path.join(ROOT, "runtime", "herdr"))
        import slickfab_models
        self.assertEqual(slickfab_models.model_for("planner"), "opus")


class FabKnowsArchitectureTest(unittest.TestCase):
    """fab kennt den Schritt und schlägt ihn nach einer Retro mit wiederholter Kopplung vor."""

    def setUp(self):
        self.text = read("skills/fab/SKILL.md")

    def test_step_row(self):
        self.assertIn("| `architecture` | find modules worth deepening in an existing repo | "
                      "conversation with the human, only on request |", rule(self.text, "schritte"))

    def test_retro_with_repeated_coupling_rework(self):
        self.assertIn("If an `Ergebnis retro` in this conversation names rework caused by coupling "
                      "between modules at least twice, you propose `/slickfab:architecture` in a fresh "
                      "session instead of `/slickfab:grill`.", rule(self.text, "entscheiden"))


if __name__ == "__main__":
    unittest.main()
