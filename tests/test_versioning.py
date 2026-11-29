"""Eine Version, ein CHANGELOG, ein Release-Ablauf, eine Update-Anleitung.

Claude Code erkennt ein Update eines Plugins an seiner Version: Solange
`version` in `.claude-plugin/plugin.json` gleich bleibt, behalten Nutzer die
zwischengespeicherte Fassung, auch bei neuen Commits. Darum gilt:

- Die Version steht nur in `plugin.json`. Der Eintrag in `marketplace.json`
  hat keine eigene (sonst warnt `claude plugin validate` bei Abweichung, und
  plugin.json gewinnt ohnehin).
- Der oberste Release-Eintrag in `CHANGELOG.md` (Keep a Changelog) trägt
  dieselbe Version wie `plugin.json`.
- `docs/releasing.md` ist die Checkliste für ein Release.
- Beide READMEs erklären im Abschnitt Update, wie Nutzer ein Update holen und
  wie sie Auto-Update einschalten.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(".claude-plugin", "plugin.json")
MARKETPLACE = os.path.join(".claude-plugin", "marketplace.json")
CHANGELOG = "CHANGELOG.md"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
# Release-Überschrift nach Keep a Changelog: `## [0.2.0] - 2026-11-29`
RELEASE_HEADING = re.compile(r"^## \[(?P<version>[^\]]+)\] - (?P<date>\S+)\s*$", re.M)
ANY_H2 = re.compile(r"^## \[(?P<name>[^\]]+)\]", re.M)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def plugin_version(text):
    return json.loads(text).get("version")


def changelog_releases(text):
    """[(version, datum)] der Release-Einträge in Reihenfolge; `Unreleased` zählt nicht."""
    return [(m.group("version"), m.group("date")) for m in RELEASE_HEADING.finditer(text)]


def version_mismatch(plugin_text, changelog_text):
    """None, wenn die Version in plugin.json der obersten Release im CHANGELOG entspricht,
    sonst ein Satz, der die Abweichung nennt."""
    version = plugin_version(plugin_text)
    releases = changelog_releases(changelog_text)
    if not releases:
        return "CHANGELOG has no release entry"
    top = releases[0][0]
    if version != top:
        return "plugin.json says %r, top CHANGELOG release is %r" % (version, top)
    return None


def as_tuple(version):
    return tuple(int(p) for p in version.split("."))


class OneVersionTest(unittest.TestCase):
    def test_plugin_version_is_semver(self):
        self.assertRegex(plugin_version(read(PLUGIN)) or "", SEMVER)

    def test_plugin_version_matches_top_changelog_release(self):
        self.assertIsNone(version_mismatch(read(PLUGIN), read(CHANGELOG)))

    def test_deviating_version_is_caught(self):
        # Widerlegt, wenn eine abweichende Version grün bliebe.
        changelog = "# Changelog\n\n## [Unreleased]\n\n## [0.2.0] - 2026-11-29\n\n## [0.1.0] - 2026-11-01\n"
        self.assertIsNone(version_mismatch('{"version": "0.2.0"}', changelog))
        self.assertIsNotNone(version_mismatch('{"version": "0.2.1"}', changelog))
        # Eine ältere Release weiter unten reicht nicht: es zählt die oberste.
        self.assertIsNotNone(version_mismatch('{"version": "0.1.0"}', changelog))
        self.assertIsNotNone(version_mismatch('{}', changelog))

    def test_changelog_without_release_is_caught(self):
        self.assertIsNotNone(version_mismatch('{"version": "0.2.0"}', "# Changelog\n\n## [Unreleased]\n"))
        self.assertIsNotNone(version_mismatch('{"version": "0.2.0"}', ""))

    def test_marketplace_entries_carry_no_own_version(self):
        for entry in json.loads(read(MARKETPLACE))["plugins"]:
            with self.subTest(plugin=entry.get("name")):
                self.assertNotIn("version", entry)


class ChangelogFormatTest(unittest.TestCase):
    def test_follows_keep_a_changelog(self):
        text = read(CHANGELOG)
        self.assertTrue(text.startswith("# Changelog\n"))
        self.assertIn("https://keepachangelog.com/en/1.1.0/", text)
        self.assertIn("https://semver.org/", text)

    def test_unreleased_section_comes_first(self):
        names = [m.group("name") for m in ANY_H2.finditer(read(CHANGELOG))]
        self.assertEqual(names[0], "Unreleased")

    def test_every_h2_is_unreleased_or_a_dated_release(self):
        text = read(CHANGELOG)
        h2 = [line for line in text.splitlines() if line.startswith("## ")]
        releases = changelog_releases(text)
        self.assertEqual(len(h2), len(releases) + 1, h2)

    def test_releases_are_semver_dated_and_newest_first(self):
        releases = changelog_releases(read(CHANGELOG))
        self.assertTrue(releases)
        for version, date in releases:
            with self.subTest(version=version):
                self.assertRegex(version, SEMVER)
                self.assertRegex(date, r"^\d{4}-\d{2}-\d{2}$")
        versions = [as_tuple(v) for v, _ in releases]
        self.assertEqual(versions, sorted(versions, reverse=True))
        self.assertEqual(len(set(versions)), len(versions))

    def test_unordered_changelog_is_caught(self):
        # Gegenprobe zur Reihenfolge: aufsteigend sortiert ist falsch.
        text = "## [0.1.0] - 2026-11-01\n## [0.2.0] - 2026-11-29\n"
        versions = [as_tuple(v) for v, _ in changelog_releases(text)]
        self.assertNotEqual(versions, sorted(versions, reverse=True))

    def test_release_heading_needs_a_date(self):
        self.assertEqual(changelog_releases("## [0.2.0]\n"), [])
        self.assertEqual(changelog_releases("## [0.2.0] - 2026-11-29\n"), [("0.2.0", "2026-11-29")])

    def test_first_release_mentions_the_english_version(self):
        text = read(CHANGELOG)
        version, _ = changelog_releases(text)[-1]
        start = text.index("## [%s]" % version)
        self.assertRegex(text[start:], r"(?i)english")


RELEASING = os.path.join("docs", "releasing.md")
# Punkte der Checkliste in dieser Reihenfolge: (wofür, Text, der im Punkt stehen muss)
CHECKLIST = (
    ("version", "`.claude-plugin/plugin.json`"),
    ("changelog", "`CHANGELOG.md`"),
    ("pressure", "sh tests/pressure/run.sh"),
    ("suite", "sh tests/run.sh"),
    ("validate", "claude plugin validate ."),
    ("tag", "git tag -a vX.Y.Z"),
    ("release", "gh release create vX.Y.Z"),
)
CHECKBOX = re.compile(r"^- \[ \] ", re.M)


def checklist_items(text):
    """Die Punkte `- [ ] …` einer Checkliste, Folgezeilen eines Punkts gehören zu ihm."""
    items = []
    for line in text.splitlines():
        if CHECKBOX.match(line):
            items.append(line)
        elif items and line.startswith("  ") and line.strip():
            items[-1] += "\n" + line
    return items


def order_of(items, needles):
    """Index des ersten Punkts, der den jeweiligen Text enthält, oder None."""
    out = []
    for needle in needles:
        out.append(next((i for i, item in enumerate(items) if needle in item), None))
    return out


class ReleaseChecklistTest(unittest.TestCase):
    def test_checklist_names_every_step_in_order(self):
        items = checklist_items(read(RELEASING))
        positions = order_of(items, [needle for _, needle in CHECKLIST])
        for (name, needle), pos in zip(CHECKLIST, positions):
            with self.subTest(step=name):
                self.assertIsNotNone(pos, needle)
        self.assertEqual(positions, sorted(positions))

    def test_pressure_rerun_is_tied_to_changed_steps_or_roles(self):
        items = checklist_items(read(RELEASING))
        pos = order_of(items, ["sh tests/pressure/run.sh"])[0]
        self.assertIsNotNone(pos)
        self.assertIn("skills/", items[pos])
        self.assertIn("agents/", items[pos])

    def test_release_notes_come_from_the_changelog(self):
        items = checklist_items(read(RELEASING))
        pos = order_of(items, ["gh release create vX.Y.Z"])[0]
        self.assertIsNotNone(pos)
        self.assertIn("--notes-file", items[pos])

    def test_reordered_checklist_is_caught(self):
        # Gegenprobe: Tag vor dem CHANGELOG ist die falsche Reihenfolge.
        text = "- [ ] git tag -a vX.Y.Z\n- [ ] `CHANGELOG.md`\n"
        positions = order_of(checklist_items(text), ["`CHANGELOG.md`", "git tag -a vX.Y.Z"])
        self.assertNotEqual(positions, sorted(positions))

    def test_continuation_lines_belong_to_their_item(self):
        text = "- [ ] Tag it:\n  `git tag -a vX.Y.Z`\n- [ ] next\n"
        self.assertEqual(checklist_items(text), ["- [ ] Tag it:\n  `git tag -a vX.Y.Z`", "- [ ] next"])

    def test_changelog_links_to_the_checklist(self):
        self.assertIn("(docs/releasing.md)", read(CHANGELOG))


# (Datei, Überschrift des Abschnitts, Wort für Auto-Update)
READMES = (
    ("README.md", "## Update", "auto-update"),
    ("README.de.md", "## Update", "Auto-Update"),
)
UPDATE_COMMANDS = (
    "/plugin marketplace update slickfab",
    "claude plugin update slickfab@slickfab",
)


def section(text, heading):
    start = text.find(heading + "\n")
    if start == -1:
        return None
    end = text.find("\n## ", start + len(heading))
    return text[start:end if end != -1 else len(text)]


class ReadmeUpdateTest(unittest.TestCase):
    def test_update_section_names_both_commands_in_order(self):
        for rel, heading, _ in READMES:
            with self.subTest(file=rel):
                text = section(read(rel), heading)
                self.assertIsNotNone(text, heading)
                positions = [text.find(c) for c in UPDATE_COMMANDS]
                self.assertNotIn(-1, positions, UPDATE_COMMANDS)
                self.assertEqual(positions, sorted(positions))

    def test_update_section_explains_auto_update(self):
        for rel, heading, word in READMES:
            with self.subTest(file=rel):
                text = section(read(rel), heading) or ""
                self.assertIn(word, text)
                self.assertIn("/plugin", text)
                self.assertIn("Marketplaces", text)
                self.assertIn("autoUpdate", text)

    def test_update_section_follows_install(self):
        for rel, heading, _ in READMES:
            with self.subTest(file=rel):
                text = read(rel)
                install = "## Install\n" if rel == "README.md" else "## Installieren\n"
                self.assertLess(text.index(install), text.find(heading + "\n"))

    def test_update_section_links_the_changelog(self):
        for rel, heading, _ in READMES:
            with self.subTest(file=rel):
                self.assertIn("(CHANGELOG.md)", section(read(rel), heading) or "")

    def test_missing_section_is_caught(self):
        self.assertIsNone(section("# x\n\n## Install\n\nfoo\n", "## Update"))


if __name__ == "__main__":
    unittest.main()
