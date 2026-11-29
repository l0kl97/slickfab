"""Beitragen und Sicherheit: CONTRIBUTING.md, SECURITY.md und die PR-Vorlage.

- Jeder Befehl und jede Datei, die CONTRIBUTING.md, SECURITY.md oder die PR-Vorlage
  nennen, existiert (so wie tests/check_fab.py die README prüft): Pfade in `…` und in
  Links, Skripte hinter `sh`/`python3` samt ihrer `--optionen`, Werkzeuge aus dem Repo
  samt Unterbefehl, Umgebungsvariablen und `/slickfab:<schritt>`. In ```sh-Blöcken ist
  jede Zeile ein Befehl; ein unbekanntes Programm ist dort ein Befund.
- CONTRIBUTING.md nennt, was ein Beitragender wissen muss (Worktree außerhalb des
  Plugin-Ordners, Tests, Regelblöcke, Dossiers, private Bezüge, Hooks) und sagt die
  Sprachen richtig: Schritte und Rollen sind englisch, das Entwicklungsprotokoll deutsch.
- SECURITY.md: privater Meldeweg über GitHub, Umfang, Antwortzeit, keine Mailadresse.
- README.md und README.de.md verlinken CONTRIBUTING.md und SECURITY.md.
"""
import glob
import os
import re
import shlex
import shutil
import tempfile
import unittest

import check_fab as cf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTRIBUTING = "CONTRIBUTING.md"
SECURITY = "SECURITY.md"
PR_TEMPLATE = os.path.join(".github", "PULL_REQUEST_TEMPLATE.md")
DOCS = (CONTRIBUTING, SECURITY, PR_TEMPLATE)


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


# --- Befehle und Dateien in der Doku ------------------------------------------------

SPAN = re.compile(r"`([^`\n]+)`")
SH_FENCE = re.compile(r"^```(?:sh|shell|bash)\n(.*?)^```", re.S | re.M)
ANY_FENCE = re.compile(r"^```.*?^```", re.S | re.M)
LINK = re.compile(r"\]\(([^)\s]+)\)")
PATHLIKE = re.compile(r"^\.?[\w.<>*-]+(?:/[\w.<>*-]*)+$|^[\w-]+\.(?:md|py|sh|yml|json)$")
ENV = re.compile(r"^([A-Z][A-Z0-9_]+)=")
SLASH = re.compile(r"^/slickfab:([a-z][a-z0-9-]*)$")
INTERPRETERS = ("sh", "python3")
# Programme außerhalb des Repos, die die Doku nennen darf.
EXTERNAL = ("git", "gh", "claude", "cd")
# Wo eine Umgebungsvariable gelesen werden muss.
ENV_DIRS = ("tests", "hooks", "runtime", "skills")


def path_exists(root, rel):
    rel = rel.rstrip("/")
    parts = rel.split("/")
    if any("<" in p for p in parts):  # Platzhalter: der Ordner davor muss existieren
        parts = parts[:next(i for i, p in enumerate(parts) if "<" in p)]
        return os.path.isdir(os.path.join(root, *parts)) if parts else True
    if "*" in rel:
        return bool(glob.glob(os.path.join(root, rel)))
    return os.path.exists(os.path.join(root, rel))


def env_known(root, name):
    for d in ENV_DIRS:
        for base, _, files in os.walk(os.path.join(root, d)):
            for f in files:
                try:
                    with open(os.path.join(base, f), encoding="utf-8") as fh:
                        if name in fh.read():
                            return True
                except (UnicodeDecodeError, OSError):
                    continue
    return False


def command_findings(root, rel, line, strict):
    """Befunde für einen Befehl. strict: Zeile aus einem sh-Block, muss ein Befehl sein."""
    try:
        tokens = shlex.split(line)
    except ValueError:
        return ["%s: Befehl nicht lesbar: %s" % (rel, line)]
    if not tokens:
        return []
    prog = tokens[0]
    if prog in INTERPRETERS and len(tokens) > 1:
        script, args = tokens[1], tokens[2:]
    elif PATHLIKE.match(prog):
        script, args = prog, tokens[1:]
    elif prog in EXTERNAL:
        return []
    else:
        return ["%s: unbekanntes Programm '%s' in: %s" % (rel, prog, line)] if strict else []
    if not os.path.isfile(os.path.join(root, script)):
        return ["%s: Skript '%s' existiert nicht (%s)" % (rel, script, line)]
    text = read(root, script)
    out = []
    for i, a in enumerate(args):
        if "<" in a:
            continue
        if a.startswith("-"):
            flag = a.split("=", 1)[0]
            if not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(flag), text):
                out.append("%s: '%s' kennt die Option '%s' nicht" % (rel, script, flag))
        elif i == 0 and prog not in INTERPRETERS:
            if not re.search(r"[\"']%s[\"']" % re.escape(a), text):
                out.append("%s: '%s' kennt den Unterbefehl '%s' nicht" % (rel, script, a))
        elif PATHLIKE.match(a) and not path_exists(root, a):
            out.append("%s: Datei '%s' existiert nicht" % (rel, a))
    return out


def doc_findings(root, rel):
    """Alle Befunde einer Doku-Datei: fehlende Dateien, Befehle, Optionen, Schritte."""
    if not os.path.isfile(os.path.join(root, rel)):
        return ["%s: fehlt" % rel]
    text = read(root, rel)
    out = []
    for block in SH_FENCE.findall(text):
        for line in block.splitlines():
            line = line.split("  #", 1)[0].strip()
            if line:
                out += command_findings(root, rel, line, strict=True)
    prose = ANY_FENCE.sub("", text)
    for target in LINK.findall(prose):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        if not path_exists(root, target.split("#", 1)[0]):
            out.append("%s: Link auf '%s' führt ins Leere" % (rel, target))
    steps = cf.existing_steps(root)
    for span in SPAN.findall(prose):
        span = span.strip()
        m = SLASH.match(span.split(" ", 1)[0])
        if m:
            if m.group(1) not in steps:
                out.append("%s: Befehl '/slickfab:%s' existiert nicht" % (rel, m.group(1)))
            continue
        m = ENV.match(span)
        if m:
            if not env_known(root, m.group(1)):
                out.append("%s: Umgebungsvariable '%s' liest niemand" % (rel, m.group(1)))
            continue
        if " " in span:
            first = span.split()[0]
            if first in INTERPRETERS + EXTERNAL or PATHLIKE.match(first):
                out += command_findings(root, rel, span, strict=False)
            continue
        if PATHLIKE.match(span) and not path_exists(root, span):
            out.append("%s: Datei '%s' existiert nicht" % (rel, span))
    return out


class DocsNameOnlyWhatExistsTest(unittest.TestCase):
    def test_real_docs_have_no_findings(self):
        fails = []
        for rel in DOCS:
            fails += doc_findings(ROOT, rel)
        self.assertEqual(fails, [])


class DocFindingsCatchesTest(unittest.TestCase):
    """Fehlerfälle: Jede Art von erfundenem Befehl oder Pfad macht die Prüfung rot."""

    def setUp(self):
        base = os.path.join(ROOT, ".test-tmp")
        os.makedirs(base, exist_ok=True)
        self.root = tempfile.mkdtemp(prefix="contrib-", dir=base)
        self.addCleanup(shutil.rmtree, self.root)
        self.put("tests/run.sh", 'case "$arg" in --fast) ;; esac\n')
        self.put("tests/runner.py", "os.environ.get('SLICKFAB_TEST_HEARTBEAT')\n")
        self.put("runtime/herdr/tool", 'sub.add_parser("add")\n')
        self.put("skills/review/SKILL.md", "x\n")
        self.put("docs/features/_TEMPLATE.md", "x\n")

    def put(self, rel, text):
        full = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)

    def findings(self, text):
        self.put("DOC.md", text)
        return doc_findings(self.root, "DOC.md")

    def test_valid_doc_has_no_findings(self):
        self.assertEqual(self.findings(
            "```sh\ngit clone https://example.com/x.git\ncd x\nsh tests/run.sh --fast  # quick\n```\n"
            "Run `sh tests/run.sh`, `runtime/herdr/tool add <name>`, `/slickfab:review <pr>`, "
            "`SLICKFAB_TEST_HEARTBEAT=<seconds>`, see `docs/features/<slug>.md`, "
            "`docs/features/_TEMPLATE.md` and [x](tests/run.sh), [web](https://example.com).\n"), [])

    def test_missing_file_in_backticks(self):
        self.assertEqual(self.findings("See `docs/nope.md`.\n"),
                         ["DOC.md: Datei 'docs/nope.md' existiert nicht"])

    def test_missing_link_target(self):
        self.assertEqual(self.findings("See [policy](SECURITY.md).\n"),
                         ["DOC.md: Link auf 'SECURITY.md' führt ins Leere"])

    def test_missing_script_behind_interpreter(self):
        self.assertEqual(self.findings("Run `python3 tests/gone.py`.\n"),
                         ["DOC.md: Skript 'tests/gone.py' existiert nicht (python3 tests/gone.py)"])

    def test_unknown_option(self):
        self.assertEqual(self.findings("```sh\nsh tests/run.sh --quick\n```\n"),
                         ["DOC.md: 'tests/run.sh' kennt die Option '--quick' nicht"])

    def test_option_must_match_whole_word(self):
        # Grenze der Options-Prüfung: '--fast' im Skript erlaubt weder die Kurzform
        # '--fa' noch die Verlängerung '--fast-x' noch '-fast', das in '--fast' steckt.
        self.assertEqual(self.findings("```sh\nsh tests/run.sh --fa\nsh tests/run.sh --fast-x\n"
                                       "sh tests/run.sh -fast\n```\n"),
                         ["DOC.md: 'tests/run.sh' kennt die Option '--fa' nicht",
                          "DOC.md: 'tests/run.sh' kennt die Option '--fast-x' nicht",
                          "DOC.md: 'tests/run.sh' kennt die Option '-fast' nicht"])

    def test_missing_path_argument_behind_script(self):
        self.assertEqual(self.findings("Run `python3 tests/runner.py docs/gone.md`.\n"),
                         ["DOC.md: Datei 'docs/gone.md' existiert nicht"])

    def test_unknown_subcommand_of_repo_tool(self):
        self.assertEqual(self.findings("Run `runtime/herdr/tool remove x`.\n"),
                         ["DOC.md: 'runtime/herdr/tool' kennt den Unterbefehl 'remove' nicht"])

    def test_unknown_program_in_sh_block(self):
        self.assertEqual(self.findings("```sh\nnpm test\n```\n"),
                         ["DOC.md: unbekanntes Programm 'npm' in: npm test"])

    def test_unknown_step(self):
        self.assertEqual(self.findings("Then `/slickfab:ship`.\n"),
                         ["DOC.md: Befehl '/slickfab:ship' existiert nicht"])

    def test_unknown_env_variable(self):
        self.assertEqual(self.findings("Set `SLICKFAB_NOPE=1`.\n"),
                         ["DOC.md: Umgebungsvariable 'SLICKFAB_NOPE' liest niemand"])

    def test_placeholder_needs_existing_folder(self):
        self.assertEqual(self.findings("Write `docs/dossiers/<slug>.md`.\n"),
                         ["DOC.md: Datei 'docs/dossiers/<slug>.md' existiert nicht"])

    def test_missing_doc_is_a_finding(self):
        self.assertEqual(doc_findings(self.root, "GONE.md"), ["GONE.md: fehlt"])


# --- Inhalt von CONTRIBUTING und SECURITY --------------------------------------------

class ContributingTest(unittest.TestCase):
    def setUp(self):
        self.text = read(ROOT, CONTRIBUTING)

    def test_names_what_a_contributor_needs(self):
        for needle in ("git clone", "git worktree add", "outside the plugin folder",
                       "sh tests/run.sh", "--fast", "minutes",
                       "<!-- regel:", "python3 tests/rules_golden.py --update", "tests/golden/rules.md",
                       "mutation probe", "docs/features/_TEMPLATE.md",
                       "tests/test_public_scrub.py", ".githooks", "core.hooksPath"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.text)

    def test_languages_are_stated_as_they_are(self):
        # Die Rollen sind seit der englischen Serie englisch, die Schritte auch.
        prose = SPAN.sub("", ANY_FENCE.sub("", self.text))
        self.assertNotRegex(prose, r"(?i)\b(steps|roles)\b[^.]*\bin German\b")
        self.assertRegex(prose, r"Steps, roles and user docs[^.]*\bEnglish\b")
        self.assertRegex(prose, r"feature dossiers[^.]*\bGerman\b|\bGerman\b[^.]*feature dossiers")


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


class SecurityTest(unittest.TestCase):
    def setUp(self):
        self.text = read(ROOT, SECURITY)

    def test_private_reporting_through_github(self):
        self.assertIn("private vulnerability reporting", self.text.lower())
        self.assertIn("/security/advisories/new", self.text)
        self.assertRegex(self.text.lower(), r"do not open a public issue")

    def test_scope_names_guards_docs_lookup_and_dispatcher(self):
        for path in ("hooks/role_bash_guard.py", "hooks/docs_lookup_guard.py",
                     "skills/docs-lookup/lookup.py", "runtime/herdr/slickfab-dispatch"):
            with self.subTest(path=path):
                self.assertIn("`%s`" % path, self.text)

    def test_states_a_response_time(self):
        self.assertRegex(self.text, r"within \d+ (?:days|hours)")

    def test_no_mail_address(self):
        self.assertEqual(EMAIL.findall(self.text), [])


class ReadmesLinkTest(unittest.TestCase):
    def test_both_readmes_link_contributing_and_security(self):
        for readme in ("README.md", "README.de.md"):
            text = read(ROOT, readme)
            for target in (CONTRIBUTING, SECURITY):
                with self.subTest(readme=readme, target=target):
                    self.assertRegex(text, r"\]\(%s\)" % re.escape(target))


class PullRequestTemplateTest(unittest.TestCase):
    def test_short_and_points_to_contributing(self):
        text = read(ROOT, PR_TEMPLATE)
        self.assertIn("https://github.com/l0kl97/slickfab/blob/main/CONTRIBUTING.md", text)
        self.assertLessEqual(len(text.splitlines()), 25)


if __name__ == "__main__":
    unittest.main()
