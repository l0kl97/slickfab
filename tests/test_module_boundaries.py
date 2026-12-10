"""Modulgrenzen in Zerlegung, Zerlegungsprüfung, Review und Umsetzung.

Erwartete Wortlaute stammen aus dem Auftrag (ein Modul je Ticket außer dem
Tracer, Überschneidungen in der Liste, Befundkategorie „Architektur“ mit vier
Arten und ihrer Gewichtung, höchstens zwei Sätze in implement), nicht aus den
Dateien selbst. Die Gleichheit des eingebetteten Vokabulars prüft
test_contract_blocks.
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def step_part(rel, heading):
    """Text ab der Überschrift `heading` bis zur nächsten gleich tiefen oder höheren Überschrift;
    Überschriften in Codeblöcken (```) zählen nicht."""
    level = len(heading.split(" ", 1)[0])
    lines = read(rel).splitlines(True)
    start = lines.index(heading + "\n")
    out, fence = [], False
    for line in lines[start + 1:]:
        if line.startswith("```"):
            fence = not fence
        elif not fence and re.match(r"#{1,%d} " % level, line):
            break
        out.append(line)
    return "".join(out)


class TicketsModuleTest(unittest.TestCase):
    """tickets: Modul je Ticket, Tracer als Ausnahme, Überschneidungen ausgewiesen."""

    RULE = "skills/tickets/SKILL.md"

    def test_template_names_the_module(self):
        cut = step_part(self.RULE, "### 3. Cut")
        self.assertIn("## Schnittstellen\n\n"
                      "- Modul: <the one module this ticket owns; for the tracer “quer”>\n", cut)

    def test_list_shows_the_module(self):
        confirm = step_part(self.RULE, "### 6. Check the split and get it confirmed")
        self.assertIn("   delivers: <one sentence> · module: <module> · files: <short>\n", confirm)

    def test_one_module_per_ticket_except_tracer(self):
        cut = step_part(self.RULE, "### 3. Cut")
        self.assertIn("- **One module per ticket:** Cut so that each ticket touches only the module it owns, "
                      "with the module names from the spec's section `Architektur` or `ARCHITECTURE.md`. "
                      "Only the tracer cuts across on purpose. Without a module map, this rule is not binding.",
                      cut)

    def test_overlap_blocked_or_cut_differently(self):
        deps = step_part(self.RULE, "### 4. Set dependencies")
        self.assertIn("- Before you block, check whether a different cut gives the file to one ticket only; "
                      "then both can run in parallel.", deps)

    def test_list_shows_overlaps(self):
        confirm = step_part(self.RULE, "### 6. Check the split and get it confirmed")
        self.assertIn("Overlaps: none | <file>: <ticket numbers> → blocked by <no.> | cut differently\n",
                      confirm)


class ChallengeModuleTest(unittest.TestCase):
    """challenge: Die Zerlegungsprüfung kontrolliert Modulzuordnung und Überschneidung."""

    def test_split_check_checks_modules_and_overlap(self):
        check = step_part("skills/challenge/SKILL.md", "### 4. Split check (assignment for the checker)")
        self.assertIn("- **Modules:** Every ticket names the module it owns and touches only that one; "
                      "only the tracer cuts across. Tickets that run in parallel share no file; an overlap "
                      "without a blocked-by relation or a different cut is a finding. Without a module map "
                      "(no `ARCHITECTURE.md`, no modules in the spec), a ticket across modules is not a "
                      "finding.", check)


class ReviewArchitectureTest(unittest.TestCase):
    """review: Befundkategorie „Architektur“ mit vier Arten und Gewichtung."""

    RULE = "skills/review/SKILL.md"

    def part(self):
        return step_part(self.RULE, "#### Architecture")

    def test_category_sits_in_the_rules_axis(self):
        text = read(self.RULE)
        self.assertLess(text.index("### 6. Axis: rules"), text.index("#### Architecture"))
        self.assertLess(text.index("#### Architecture"), text.index("### 7. Mutation probe"))

    def test_four_kinds(self):
        part = self.part()
        self.assertIn("Findings of the category `Architektur`; the terms mean what the block "
                      "`architektur` under `Vertrag` says:", part)
        for line in (
                "- **Boundary violation:** code reaches into the inside of another module or bypasses "
                "its interface.",
                "- **New coupling:** a new dependency between modules that neither the spec nor an ADR "
                "justifies.",
                "- **Shallow module:** a new module or layer that fails the deletion test, a mere "
                "pass-through.",
                "- **Test on the inside:** a test reaches past the interface instead of through it."):
            with self.subTest(line=line[:30]):
                self.assertIn(line, part)

    def test_weighting(self):
        self.assertIn("If the repo has switched on a boundary check (`CHECK_ARCH` in `.slickrails/config.sh` "
                      "is not empty), a finding at a boundary it covers is `Required`. Otherwise it is "
                      "`Optional` (a suggestion), unless it clearly breaks a boundary that `ARCHITECTURE.md` "
                      "states; then it is `Required`.", self.part())

    def test_documented_rule_keeps_its_severity(self):
        # Pre-Push-Review: ohne diesen Satz drückte „Otherwise it is `Optional`“ einen Verstoß gegen eine
        # dokumentierte Repo-Regel (rules.md, Spec-Schnittstelle) unter `Required` und ließ MERGE zu.
        self.assertIn("A finding that also breaks another documented rule of the repo (a rule file from "
                      "step 1, the spec) keeps the severity of that rule.", self.part())

    def test_boundary_check_named_once(self):
        # Auflage des Leads: der Schlüssel steht an genau einer Stelle im Schritt.
        self.assertEqual(read(self.RULE).count("CHECK_ARCH"), 1)

    def test_evidence_for_architecture_findings(self):
        self.assertIn("As evidence, quote `ARCHITECTURE.md`, the spec, an ADR or a line of the block "
                      "`architektur`.", self.part())


class ImplementInterfaceTest(unittest.TestCase):
    """implement: höchstens zwei Sätze; erst die Schnittstelle, Tests an der Schnittstelle."""

    SENTENCE = ("If the ticket creates or changes an interface, write the interface first and the "
                "implementation behind it second; the tests reach the module only through that interface.")

    def test_sentence_in_step_two(self):
        self.assertIn(self.SENTENCE, step_part("skills/implement/SKILL.md", "### 2. Translate criteria into tests"))

    def test_at_most_two_sentences_about_interface_first(self):
        hits = [l for l in read("skills/implement/SKILL.md").splitlines()
                if "interface first" in l or "Schnittstelle zuerst" in l]
        self.assertEqual(len(hits), 1)
        self.assertLessEqual(len(re.findall(r"[.!?](\s|$)", hits[0])), 2)


if __name__ == "__main__":
    unittest.main()
