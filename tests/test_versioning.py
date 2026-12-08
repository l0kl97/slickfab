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
- Die Installationsbefehle stimmen in beiden READMEs und der Betriebsarten-Doku
  überein. Beide READMEs zeigen früh die Voraussetzungen und danach die Installation.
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


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def in_code_block(lines):
    """Je Zeile: liegt sie in einem Codeblock (``` oder ~~~, Zaunzeilen eingeschlossen)?
    Ein Block schließt nur mit einem Zaun derselben Art, der mindestens so lang ist."""
    mask, fence = [], None
    for line in lines:
        m = FENCE.match(line)
        if fence is None and m:
            fence = m.group(1)
            mask.append(True)
        elif fence is not None:
            mask.append(True)
            closing = m and not line[m.end():].strip()
            if closing and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
        else:
            mask.append(False)
    return mask


def without_code_blocks(text):
    lines = text.splitlines()
    return "\n".join(line for line, code in zip(lines, in_code_block(lines)) if not code)


def plugin_version(text):
    return json.loads(text).get("version")


def changelog_releases(text):
    """[(version, datum)] der Release-Einträge in Reihenfolge; `Unreleased` zählt nicht."""
    return [(m.group("version"), m.group("date")) for m in RELEASE_HEADING.finditer(without_code_blocks(text))]


def h2_headings(text):
    """Alle Zeilen, die mit `## ` beginnen, in Reihenfolge."""
    return [line for line in without_code_blocks(text).splitlines() if line.startswith("## ")]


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
        self.assertEqual(h2_headings(read(CHANGELOG))[0], "## [Unreleased]")

    def test_every_h2_is_unreleased_or_a_dated_release(self):
        text = read(CHANGELOG)
        h2 = h2_headings(text)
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
    for line in without_code_blocks(text).splitlines():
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

    def test_known_validate_warning_about_claude_md_is_explained(self):
        # `claude plugin validate .` warnt: CLAUDE.md im Wurzelordner wird nicht als Kontext
        # geladen. Die Datei ist der slickrails-Block für die Arbeit am Repo und bleibt.
        text = read(RELEASING)
        self.assertIn("CLAUDE.md at the plugin root is not loaded as project context", text)
        self.assertIn("This warning is expected", text)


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
    """Der Abschnitt ab `heading` bis vor das nächste `## ` außerhalb von Codeblöcken."""
    lines = text.splitlines(True)
    heads = [i for i, (line, code) in enumerate(zip(lines, in_code_block(lines))) if not code and line.startswith("## ")]
    start = next((i for i in heads if lines[i].rstrip("\n") == heading), None)
    if start is None:
        return None
    end = next((i for i in heads if i > start), len(lines))
    return "".join(lines[start:end])


class ReadmeInstallTest(unittest.TestCase):
    def test_all_documented_install_commands_match(self):
        expected = {
            "claude plugin marketplace add l0kl97/slickfab",
            "claude plugin install slickfab@slickfab",
        }
        command = re.compile(r"\bclaude plugin (?:marketplace add|install)\b[^`\r\n]*")
        for rel in ("README.md", "README.de.md", "docs/operating-modes.md"):
            with self.subTest(file=rel):
                actual = {match.strip() for match in command.findall(read(rel))}
                self.assertEqual(actual, expected,
                                 f"{rel}: unexpected {sorted(actual - expected)}, "
                                 f"missing {sorted(expected - actual)}")

    def test_readmes_show_requirements_early_and_install_before_slickrails(self):
        cases = (
            ("README.md", "## Install", "Mode | What you need", ("Manual", "Assisted", "Autopilot")),
            ("README.de.md", "## Installieren", "Modus | Was du brauchst", ("Hand", "Assistiert", "Autopilot")),
        )
        for rel, heading, header, modes in cases:
            text = read(rel)
            with self.subTest(file=rel, check="requirements table"):
                intro = re.split(r"^## ", without_code_blocks(text), maxsplit=1, flags=re.M)[0]
                table = re.search(rf"^\| {re.escape(header)} \|\n"
                                  r"\| *:?-+:? *\| *:?-+:? *\|\n((?:\|[^\n]+\|\n)+)", intro, re.M)
                self.assertIsNotNone(table, "requirements table missing before the first section")
                rows = re.findall(r"^\| ([^|]+?) \| [^|\n]+ \|$", table[1], re.M)
                self.assertCountEqual(rows, modes)

            with self.subTest(file=rel, check="installation order"):
                lines = text.splitlines()
                install = [i for i, (line, code) in enumerate(zip(lines, in_code_block(lines)))
                           if not code and line == heading]
                slickrails = [i for i, (line, code) in enumerate(zip(lines, in_code_block(lines)))
                              if code and line.strip() == "slickrails init"]
                self.assertEqual(len(install), 1, f"expected one {heading} heading")
                self.assertTrue(slickrails, "slickrails init example missing")
                self.assertLess(install[0], min(slickrails),
                                f"{heading} must precede the slickrails init example")

    def test_readmes_name_python3_in_the_first_mode(self):
        # Erstlauf eines Fremden: python3 stand nur in CONTRIBUTING.md. Die Wächter der Rollen
        # laufen darauf; die übrigen Modi bauen auf dem ersten auf.
        cases = (("README.md", "Manual", "`python3` 3.9 or newer"),
                 ("README.de.md", "Hand", "`python3` 3.9 oder neuer"))
        for rel, mode, needle in cases:
            with self.subTest(file=rel):
                row = re.search(rf"^\| {mode} \| ([^\n]+) \|$", read(rel), re.M)
                self.assertIsNotNone(row, mode)
                self.assertIn(needle, row[1])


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


# Markdown in Codeblöcken ist Beispieltext: Ein Release-Kopf, eine Checkbox oder ein
# `## ` darin zählt nicht (.slickrails/review-learnings.md, 2026-11-24).
FENCES = ("```", "~~~")


class CodeBlockTest(unittest.TestCase):
    def test_release_heading_in_a_code_block_does_not_count(self):
        for fence in FENCES:
            with self.subTest(fence=fence):
                changelog = (
                    "# Changelog\n\n## [Unreleased]\n\n%s\n## [9.9.9] - 2030-01-01\n%s\n\n"
                    "## [0.2.0] - 2026-11-29\n" % (fence, fence)
                )
                self.assertEqual(changelog_releases(changelog), [("0.2.0", "2026-11-29")])
                self.assertIsNone(version_mismatch('{"version": "0.2.0"}', changelog))
                self.assertIsNotNone(version_mismatch('{"version": "9.9.9"}', changelog))
                self.assertEqual(h2_headings(changelog), ["## [Unreleased]", "## [0.2.0] - 2026-11-29"])

    def test_h2_in_a_code_block_does_not_end_the_section(self):
        for fence in FENCES:
            with self.subTest(fence=fence):
                text = "## Update\n\n%s\n## not a heading\n%s\n\nafter\n\n## Next\n" % (fence, fence)
                self.assertEqual(
                    section(text, "## Update"),
                    "## Update\n\n%s\n## not a heading\n%s\n\nafter\n\n" % (fence, fence),
                )

    def test_checkbox_in_a_code_block_is_no_checklist_item(self):
        for fence in FENCES:
            with self.subTest(fence=fence):
                text = "- [ ] real\n%s\n- [ ] example\n%s\n" % (fence, fence)
                self.assertEqual(checklist_items(text), ["- [ ] real"])

    def test_fence_closes_only_with_its_own_kind(self):
        # Ein ~~~ schließt keinen ```-Block: der Kopf darunter bleibt im Block.
        changelog = "```\n~~~\n## [9.9.9] - 2030-01-01\n```\n## [0.2.0] - 2026-11-29\n"
        self.assertEqual(changelog_releases(changelog), [("0.2.0", "2026-11-29")])

    def test_fence_closes_only_when_long_enough_and_bare(self):
        top = "## [0.2.0] - 2026-11-29\n"
        inside = "## [9.9.9] - 2030-01-01\n"
        for opened in ("````\n```\n", "```\n```py\n"):
            with self.subTest(opened=opened):
                self.assertEqual(changelog_releases(opened + inside + "````\n" + top), [("0.2.0", "2026-11-29")])

    def test_four_spaces_do_not_open_a_fence(self):
        self.assertEqual(changelog_releases("    ```\n## [0.2.0] - 2026-11-29\n"), [("0.2.0", "2026-11-29")])


if __name__ == "__main__":
    unittest.main()
