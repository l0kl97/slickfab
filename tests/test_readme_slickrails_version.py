"""README: Ab welcher slickrails-Version die Verzahnung gilt.

slickfab liest die Prüfbefehle aus `.slickrails/config.sh`. Belegt ist dieser Pfad
ab slickrails 1.4.0 (erster öffentlicher Stand). Beide READMEs nennen das im
Abschnitt zu slickrails, zusammen mit dem Befehl zum Nachsehen der eigenen Version.
Für Git mit beiden Bash-Wächtern gilt abweichend die Mindestversion 1.8.2.
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (Datei, Abschnitt zu slickrails, Versionsangabe)
READMES = (
    ("README.md", "## slickfab and slickrails",
     "from slickrails 1.4.0 (path `.slickrails/config.sh`)"),
    ("README.de.md", "## slickfab und slickrails",
     "ab slickrails 1.4.0 (Pfad `.slickrails/config.sh`)"),
)
CHECK_COMMAND = "`slickrails version`"


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def section(text, heading):
    start = text.index(heading + "\n")
    end = text.find("\n## ", start + len(heading))
    return text[start:end if end != -1 else len(text)]


def line_with(text, needle):
    # Eine Zeile = ein Aufzählungspunkt. Der Abschnitt ist eine Liste ohne
    # Leerzeilen, ein Absatz wäre also die ganze Liste.
    for line in text.splitlines():
        if needle in line:
            return line
    return None


class ReadmeSlickrailsVersionTest(unittest.TestCase):
    def test_slickrails_section_names_minimum_version_and_path(self):
        for rel, heading, phrase in READMES:
            with self.subTest(file=rel):
                self.assertIn(phrase, section(read(rel), heading))

    def test_version_phrase_comes_with_the_command_to_check_it(self):
        for rel, heading, phrase in READMES:
            with self.subTest(file=rel):
                line = line_with(section(read(rel), heading), phrase)
                self.assertIsNotNone(line, phrase)
                self.assertIn(CHECK_COMMAND, line)

    def test_command_in_another_bullet_does_not_count(self):
        # Grenze: Befehl in einem anderen Punkt derselben Liste zählt nicht.
        phrase = READMES[0][2]
        text = ("- **Check commands.** Works " + phrase + ".\n"
                "- **`retro`.** Run " + CHECK_COMMAND + " for help.\n")
        self.assertNotIn(CHECK_COMMAND, line_with(text, phrase))
        self.assertIn(CHECK_COMMAND, line_with(
            "- Works " + phrase + "; " + CHECK_COMMAND + " shows it.\n", phrase))

    def test_slickrails_section_distinguishes_the_two_minimum_versions(self):
        for rel, _, _ in READMES:
            with self.subTest(file=rel):
                phrases = re.findall(
                    r"(?:from|ab|at least|mindestens) slickrails (\d+\.\d+\.\d+)", read(rel))
                self.assertCountEqual(phrases, ["1.4.0", "1.8.2"])

    def test_project_config_names_the_same_git_minimum_version(self):
        # Die Projekt-Konfiguration nennt dieselbe Mindestversion für git der Prüfrollen.
        self.assertEqual(re.findall(r"slickrails (\d+\.\d+\.\d+) or later",
                                    read("docs/project-config.md")), ["1.8.2"])

    def test_both_readmes_explain_the_git_allow_rule_for_manual_sessions(self):
        # Nur beim Start der Prüfrolle, nicht in den Projekt-Settings: Dort gälte die Regel für jede
        # Session, der Rollen-Wächter prüft aber nur die Prüfrollen (Security-Review der Allow-Regel).
        wording = (
            "Start manually launched review roles with `--allowedTools 'Bash(git -c core.hooksPath=/dev/null:*)'`, "
            "as the Herdr templates do, not via `permissions.allow` in the project settings: there it would "
            "apply to every session, while the role's Bash guard only checks the review roles. "
            "The rule only skips the confirmation prompt. The Bash guards still decide which commands can run.",
            "Manuell gestartete Prüfrollen startest du mit `--allowedTools 'Bash(git -c core.hooksPath=/dev/null:*)'`, "
            "wie die Herdr-Vorlagen, nicht über `permissions.allow` in den Projekteinstellungen: Dort gälte "
            "die Regel für jede Session, der Bash-Wächter der Rolle prüft aber nur die Prüfrollen. "
            "Die Regel überspringt nur die Rückfrage. Die Bash-Wächter entscheiden weiterhin, welche Befehle laufen dürfen.",
        )
        for (rel, heading, _), phrase in zip(READMES, wording):
            with self.subTest(file=rel):
                self.assertIn(phrase, line_with(section(read(rel), heading), "1.8.2"))


if __name__ == "__main__":
    unittest.main()
