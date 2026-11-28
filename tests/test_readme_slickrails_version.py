"""README: Ab welcher slickrails-Version die Verzahnung gilt.

slickfab liest die Prüfbefehle aus `.slickrails/config.sh`. Belegt ist dieser Pfad
ab slickrails 1.4.0 (erster öffentlicher Stand). Beide READMEs nennen das im
Abschnitt zu slickrails, zusammen mit dem Befehl zum Nachsehen der eigenen Version.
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


def paragraph_with(text, needle):
    for block in re.split(r"\n\s*\n", text):
        if needle in block:
            return block
    return None


class ReadmeSlickrailsVersionTest(unittest.TestCase):
    def test_slickrails_section_names_minimum_version_and_path(self):
        for rel, heading, phrase in READMES:
            with self.subTest(file=rel):
                self.assertIn(phrase, section(read(rel), heading))

    def test_version_phrase_comes_with_the_command_to_check_it(self):
        for rel, heading, phrase in READMES:
            with self.subTest(file=rel):
                block = paragraph_with(section(read(rel), heading), phrase)
                self.assertIsNotNone(block, phrase)
                self.assertIn(CHECK_COMMAND, block)

    def test_no_other_minimum_version_is_named(self):
        # Genau eine Versionsangabe pro README, damit sich keine zweite widerspricht.
        for rel, _, _ in READMES:
            with self.subTest(file=rel):
                versions = set(re.findall(r"(?:from|ab) slickrails (\d+\.\d+\.\d+)", read(rel)))
                self.assertEqual(versions, {"1.4.0"})


if __name__ == "__main__":
    unittest.main()
