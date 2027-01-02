"""Öffentlich-Scrub für Branchname, Commit-Nachrichten und PR-Text (tests/check_public_texts.py).

Die Beispielwerte sind zusammengesetzt ("SL" + "I-7"), damit diese Datei den
Datei-Scrub (tests/test_public_scrub.py) nicht selbst auslöst.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check_public_texts as cpt
from test_ci_workflow import run_lines, top_level_block
import test_public_scrub

TICKET = "SL" + "I-7"
NAME = "Jo" + "nah"
TICKET_PATTERN = "Ticket-ID des privaten Trackers"
NAME_PATTERN = "Name des Maintainers"


def run_main(env, root=ROOT):
    out = io.StringIO()
    code = cpt.main(env=env, root=root, out=out)
    return code, out.getvalue()


def git(root, *args):
    r = subprocess.run(["git", "-C", root, "-c", "user.name=Example", "-c", "user.email=example@example.com",
                        "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        raise AssertionError(r.stderr)
    return r.stdout.strip()


class TextsTest(unittest.TestCase):
    def test_hit_in_branch_name(self):
        hits = cpt.scan_texts([("Branchname", "feat/" + TICKET.lower() + "-scrub")])
        self.assertEqual(hits, [("Branchname", 1, TICKET_PATTERN)])

    def test_hit_in_pr_title_and_body_with_line(self):
        hits = cpt.scan_texts([("PR-Titel", "Fix für " + TICKET),
                               ("PR-Text", "Zeile eins\r\nZeile zwei\n\nvon " + NAME)])
        self.assertEqual(hits, [("PR-Titel", 1, TICKET_PATTERN), ("PR-Text", 4, NAME_PATTERN)])

    def test_single_carriage_return_ends_a_line(self):
        hits = cpt.scan_texts([("PR-Text", "Zeile eins\r" + TICKET)])
        self.assertEqual(hits, [("PR-Text", 2, TICKET_PATTERN)])

    def test_clean_text_has_no_hits(self):
        hits = cpt.scan_texts([("Branchname", "scrub-commit-texts"),
                               ("PR-Titel", "Ticket EX-12 gebaut"),
                               ("PR-Text", "Team Example, example@example.com, Terminal t9z")])
        self.assertEqual(hits, [])

    def test_empty_texts_have_no_hits(self):
        self.assertEqual(cpt.scan_texts([("Branchname", ""), ("PR-Titel", ""), ("PR-Text", "")]), [])

    def test_owner_exception_of_license_does_not_apply(self):
        # Die Ausnahme für LICENSE/NOTICE hängt am Dateinamen; ein Ort wie "LICENSE" ist kein Freibrief.
        self.assertEqual(cpt.scan_texts([("LICENSE", NAME)]), [("LICENSE", 1, NAME_PATTERN)])

    def test_patterns_come_from_the_file_scrub(self):
        # Eine Quelle: das Skript nutzt die Liste aus tests/test_public_scrub.py, keine Kopie.
        self.assertIs(cpt.COMPILED, test_public_scrub.COMPILED)
        with open(os.path.join(ROOT, "tests", "check_public_texts.py"), encoding="utf-8") as f:
            script = f.read()
        for _, rx in test_public_scrub.PATTERNS:
            self.assertNotIn(rx, script)


class ReportTest(unittest.TestCase):
    def test_names_pattern_and_place_but_not_the_match(self):
        lines = cpt.report([("PR-Text", 3, TICKET_PATTERN)])
        text = "\n".join(lines)
        self.assertIn("::error::", text)
        self.assertIn(TICKET_PATTERN, text)
        self.assertIn("PR-Text", text)
        self.assertIn("Zeile 3", text)
        self.assertNotIn(TICKET, text)

    def test_names_the_way_out(self):
        text = "\n".join(cpt.report([("PR-Titel", 1, NAME_PATTERN)]))
        self.assertIn("Commit-Nachricht", text)
        self.assertIn("PR-Titel oder PR-Text", text)
        self.assertIn("Branch", text)

    def test_no_hits_no_lines(self):
        self.assertEqual(cpt.report([]), [])


class MainTextsTest(unittest.TestCase):
    """main() liest nur die Umgebung; ohne Commit-Bereich prüft es die Texte und meldet ihn als fehlend."""

    def setUp(self):
        self.head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True,
                                   text=True, check=True, timeout=30).stdout.strip()

    def env(self, **kw):
        base = {"SCRUB_BASE": self.head, "SCRUB_HEAD": self.head}
        base.update(kw)
        return base

    def test_hit_in_pr_body_is_red_and_log_has_no_match(self):
        code, out = run_main(self.env(SCRUB_BODY="gebaut für " + TICKET))
        self.assertEqual(code, 1, out)
        self.assertIn("PR-Text", out)
        self.assertNotIn(TICKET, out)
        self.assertNotIn(TICKET.lower(), out.lower())

    def test_hit_in_branch_is_red_and_log_has_no_branch(self):
        branch = "feat/" + TICKET.lower()
        code, out = run_main(self.env(SCRUB_BRANCH=branch))
        self.assertEqual(code, 1, out)
        self.assertIn("Branchname", out)
        self.assertNotIn(branch, out)

    def test_hit_in_title_is_red(self):
        code, out = run_main(self.env(SCRUB_TITLE=NAME + " fixt"))
        self.assertEqual(code, 1, out)
        self.assertIn("PR-Titel", out)

    def test_clean_and_empty_inputs_are_green(self):
        code, out = run_main(self.env(SCRUB_BRANCH="", SCRUB_TITLE="", SCRUB_BODY=""))
        self.assertEqual(code, 0, out)
        code, out = run_main(self.env(SCRUB_BRANCH="x", SCRUB_TITLE="Titel", SCRUB_BODY="Text"))
        self.assertEqual(code, 0, out)


class EventFileTest(unittest.TestCase):
    """Im CI kommen Branchname, PR-Titel und PR-Text aus der Ereignisdatei (GITHUB_EVENT_PATH).

    Step-env zeigt GitHub im Kopf des Schritts im Log; aus der Datei gelesen erscheint der Text nirgends.
    """

    def setUp(self):
        self.head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True,
                                   text=True, check=True, timeout=30).stdout.strip()
        self.dir = tempfile.mkdtemp(prefix="scrub-event-")
        self.addCleanup(shutil.rmtree, self.dir)

    def event(self, data, raw=None):
        path = os.path.join(self.dir, "event.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps(data))
        return {"GITHUB_EVENT_PATH": path, "SCRUB_BASE": self.head, "SCRUB_HEAD": self.head}

    def pr(self, **kw):
        pr = {"title": "Titel", "body": "Text", "head": {"ref": "feature"}}
        pr.update(kw)
        return {"pull_request": pr}

    def test_hits_in_event_title_body_and_branch(self):
        for field, place in (("title", "PR-Titel"), ("body", "PR-Text")):
            with self.subTest(field):
                code, out = run_main(self.event(self.pr(**{field: "für " + TICKET})))
                self.assertEqual(code, 1, out)
                self.assertIn(place, out)
                self.assertNotIn(TICKET, out)
        code, out = run_main(self.event(self.pr(head={"ref": "feat/" + TICKET.lower()})))
        self.assertEqual(code, 1, out)
        self.assertIn("Branchname", out)

    def test_event_file_wins_over_env_texts(self):
        env = self.event(self.pr())
        env["SCRUB_TITLE"] = NAME
        self.assertEqual(run_main(env)[0], 0)

    def test_clean_event_and_null_body_are_green(self):
        self.assertEqual(run_main(self.event(self.pr(body=None)))[0], 0)

    def test_push_event_has_no_pr_texts(self):
        self.assertEqual(run_main(self.event({"before": "0" * 40, "after": self.head}))[0], 0)

    def test_unreadable_event_file_is_red(self):
        env = self.event(None, raw="{kaputt")
        code, out = run_main(env)
        self.assertEqual(code, 2, out)
        self.assertIn("Ereignisdatei", out)
        env["GITHUB_EVENT_PATH"] = os.path.join(self.dir, "fehlt.json")
        code, out = run_main(env)
        self.assertEqual(code, 2, out)
        code, out = run_main(self.event(None, raw="[]"))
        self.assertEqual(code, 2, out)


class CommitRangeTest(unittest.TestCase):
    """Commit-Nachrichten im Bereich base..head, an einem eigenen Git-Repo."""

    def setUp(self):
        base = os.path.join(ROOT, ".test-tmp")
        os.makedirs(base, exist_ok=True)
        self.repo = tempfile.mkdtemp(prefix="scrub-texts-", dir=base)
        self.addCleanup(shutil.rmtree, self.repo)
        self.git("init", "-q")

    def git(self, *args):
        return git(self.repo, *args)

    def commit(self, message):
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def env(self, base, head):
        return {"SCRUB_BASE": base, "SCRUB_HEAD": head}

    def test_hit_in_commit_message_of_range_is_red(self):
        base = self.commit("Start")
        self.commit("Neutral")
        bad = self.commit("Titel\n\nGebaut für " + TICKET)
        hits = cpt.scan_commits(self.repo, base, bad)
        self.assertEqual(hits, [("Commit " + bad[:12], 3, TICKET_PATTERN)])
        code, out = run_main(self.env(base, bad), root=self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Commit " + bad[:12], out)
        self.assertNotIn(TICKET, out)
        self.assertNotIn("Gebaut für", out)

    def test_commits_before_the_range_are_not_checked(self):
        base = self.commit("alt, von " + NAME)
        head = self.commit("neu und neutral")
        self.assertEqual(cpt.scan_commits(self.repo, base, head), [])
        self.assertEqual(run_main(self.env(base, head), root=self.repo)[0], 0)

    def test_clean_range_is_green(self):
        base = self.commit("Start")
        self.commit("Ticket EX-12 gebaut")
        head = self.commit("Team Example")
        code, out = run_main(self.env(base, head), root=self.repo)
        self.assertEqual(code, 0, out)

    def test_empty_range_is_green(self):
        head = self.commit("Start")
        self.assertEqual(cpt.commit_messages(self.repo, head, head), [])
        self.assertEqual(run_main(self.env(head, head), root=self.repo)[0], 0)

    def test_all_zero_base_checks_only_the_head_commit(self):
        # Erster Push eines Branches: GitHub meldet before = 000…0. Geprüft wird nur der neue Kopf.
        self.commit("alt, von " + NAME)
        head = self.commit("neu")
        self.assertEqual([s for s, _ in cpt.commit_messages(self.repo, "0" * 40, head)], [head])
        bad = self.commit("neu für " + TICKET)
        self.assertEqual(run_main(self.env("0" * 40, bad), root=self.repo)[0], 1)

    def test_commits_are_found_via_all_parents(self):
        base = self.commit("Start")
        self.git("checkout", "-q", "-b", "seite")
        side = self.commit("Seitenast für " + TICKET)
        self.git("checkout", "-q", "-")
        self.commit("Hauptast")
        self.git("merge", "-q", "--no-ff", "-m", "Merge", "seite")
        head = self.git("rev-parse", "HEAD")
        self.assertIn(("Commit " + side[:12], 1, TICKET_PATTERN), cpt.scan_commits(self.repo, base, head))

    def test_separator_bytes_in_a_message_do_not_hide_a_hit(self):
        # Git erlaubt \x1e in Nachrichten; ein Trennzeichen im Format darf den Rest nicht verschlucken.
        base = self.commit("Start")
        bad = self.commit("Titel\x1e" + TICKET)
        self.assertIn(("Commit " + bad[:12], 1, TICKET_PATTERN), cpt.scan_commits(self.repo, base, bad))
        self.assertEqual(run_main(self.env(base, bad), root=self.repo)[0], 1)

    def test_invalid_ranges_are_red(self):
        head = self.commit("Start")
        unknown = "1" * 40
        cases = {
            "unbekannter Beginn": (unknown, head),
            "unbekanntes Ende": (head, unknown),
            "Beginn fehlt": ("", head),
            "Ende fehlt": (head, ""),
            "beides fehlt": ("", ""),
            "Option statt SHA": ("--all", head),
            "Bereich statt SHA": (head + ".." + head, head),
            "Name statt SHA": ("HEAD", head),
        }
        for label, (base, end) in cases.items():
            with self.subTest(label):
                with self.assertRaises(cpt.RangeError):
                    cpt.commit_messages(self.repo, base, end)
                code, out = run_main(self.env(base, end), root=self.repo)
                self.assertEqual(code, 2, out)
                self.assertIn("::error::Commit-Bereich ungültig", out)
                if "fehlt" in label:
                    self.assertIn("fehlt", out)

    def test_push_run_on_main_does_not_advise_a_force_push(self):
        base = self.commit("Start")
        bad = self.commit("für " + TICKET)
        for event, force in (("push", False), ("pull_request", True)):
            with self.subTest(event):
                env = dict(self.env(base, bad), GITHUB_EVENT_NAME=event)
                code, out = run_main(env, root=self.repo)
                self.assertEqual(code, 1, out)
                self.assertEqual("--force-with-lease" in out, force, out)
        # Auch neben einem ungültigen Bereich: kein Rat, die Historie von main umzuschreiben.
        env = dict(self.env("", bad), GITHUB_EVENT_NAME="push", SCRUB_TITLE=NAME)
        code, out = run_main(env, root=self.repo)
        self.assertEqual(code, 2, out)
        self.assertIn("Ausweg: Der Commit liegt schon auf main", out)
        self.assertNotRegex(out, "force|rebase|reword")

    def failing_git(self, command, error):
        """Ersetzt subprocess.run: nur `git <command>` scheitert mit error, alles andere läuft echt."""
        real, calls = subprocess.run, []

        def run(args, **kw):
            calls.append((args[3], kw.get("timeout")))
            if args[3] == command:
                raise error
            return real(args, **kw)
        return unittest.mock.patch.object(cpt.subprocess, "run", run), calls

    def test_git_timeout_is_red_at_every_call(self):
        base = self.commit("Start")
        head = self.commit("neu")
        for command in ("cat-file", "rev-list", "log"):
            with self.subTest(command):
                patch, calls = self.failing_git(command, subprocess.TimeoutExpired("git", 60))
                with patch:
                    code, out = run_main(self.env(base, head), root=self.repo)
                self.assertEqual(code, 2, out)
                self.assertIn("git %s: keine Antwort nach 60 Sekunden" % command, out)
                self.assertEqual(calls[-1][0], command)
                self.assertEqual({t for _, t in calls}, {60})

    def test_git_that_cannot_start_is_red_and_keeps_text_hits(self):
        base = self.commit("Start")
        head = self.commit("neu")
        for error in (FileNotFoundError(2, "No such file", "git"), PermissionError(13, "denied", "git")):
            with self.subTest(type(error).__name__):
                patch, _ = self.failing_git("cat-file", error)
                with patch:
                    code, out = run_main(dict(self.env(base, head), SCRUB_TITLE=NAME), root=self.repo)
                self.assertEqual(code, 2, out)
                self.assertIn("git cat-file: nicht startbar (%s)" % type(error).__name__, out)
                self.assertIn("PR-Titel", out)

    def test_sha256_repo_is_checked(self):
        self.repo = tempfile.mkdtemp(prefix="scrub-texts-256-", dir=os.path.dirname(self.repo))
        self.addCleanup(shutil.rmtree, self.repo)
        self.git("init", "-q", "--object-format=sha256")
        base = self.commit("Start")
        bad = self.commit("für " + TICKET)
        self.assertEqual(len(bad), 64)
        self.assertEqual(cpt.scan_commits(self.repo, base, bad), [("Commit " + bad[:12], 1, TICKET_PATTERN)])

    def test_other_lengths_are_no_full_checksum(self):
        head = self.commit("Start")
        for length in (39, 41, 63, 65):
            with self.subTest(length):
                with self.assertRaisesRegex(cpt.RangeError, "keine volle Commit-Prüfsumme"):
                    cpt.commit_messages(self.repo, head, "a" * length)

    def test_invalid_range_still_reports_text_hits(self):
        code, out = run_main({"SCRUB_TITLE": NAME, "SCRUB_BASE": "", "SCRUB_HEAD": ""}, root=self.repo)
        self.assertEqual(code, 2, out)
        self.assertIn("PR-Titel", out)

    def test_not_a_git_repo_is_red(self):
        plain = tempfile.mkdtemp(prefix="scrub-texts-plain-", dir=os.path.dirname(self.repo))
        self.addCleanup(shutil.rmtree, plain)
        env = self.env("a" * 40, "b" * 40)
        with unittest.mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": os.path.dirname(plain)}):
            code, out = run_main(env, root=plain)
        self.assertEqual(code, 2, out)


class WorkflowTest(unittest.TestCase):
    """.github/workflows/public-scrub.yml als Text: Auslöser, Rechte, Zeitlimit, Eingaben nur über env."""

    PATH = os.path.join(ROOT, ".github", "workflows", "public-scrub.yml")

    def setUp(self):
        self.assertTrue(os.path.isfile(self.PATH), "fehlt: .github/workflows/public-scrub.yml")
        with open(self.PATH, encoding="utf-8") as f:
            self.text = f.read()

    def test_triggers_pull_request_incl_edited_and_push_to_main(self):
        on = top_level_block(self.text, "on")
        self.assertEqual(sorted(re.findall(r"^  ([a-z_]+):", on, re.M)), ["pull_request", "push"], on)
        m = re.search(r"\n  pull_request:\n    types: \[([^\]]*)\]", on)
        self.assertIsNotNone(m, on)
        types = {t.strip() for t in m.group(1).split(",")}
        self.assertEqual(types, {"opened", "edited", "synchronize", "reopened"})
        self.assertRegex(on, r"\n  push:\n    branches: \[main\]")
        self.assertNotIn("pull_request_target", self.text)

    def test_read_only_permissions(self):
        perms = top_level_block(self.text, "permissions")
        self.assertEqual(perms.strip().splitlines(), ["permissions:", "  contents: read"])
        self.assertNotRegex(self.text, r"\n[ ]+permissions:")

    def test_has_short_timeout(self):
        m = re.search(r"\n    timeout-minutes: (\d+)\n", self.text)
        self.assertIsNotNone(m, self.text)
        self.assertTrue(1 <= int(m.group(1)) <= 10, m.group(1))

    def test_shallow_checkout_without_stored_credentials(self):
        # fetch-depth: 0 holt alle Branches und druckt jeden Namen ins öffentliche Log.
        self.assertRegex(self.text, r"uses: actions/checkout@\S+\n\s+with:\n\s+fetch-depth: 1( #.*)?\n\s+persist-credentials: false")
        self.assertNotIn("fetch-depth: 0", self.text)

    def test_untrusted_values_only_via_env(self):
        cmds = run_lines(self.text)
        self.assertEqual(cmds[-1], "python3 -I tests/check_public_texts.py")
        self.assertFalse([c for c in cmds if "${{" in c], cmds)
        expected = {
            "SCRUB_BASE": "${{ github.event.pull_request.base.sha || github.event.before }}",
            "SCRUB_HEAD": "${{ github.event.pull_request.head.sha || github.sha }}",
        }
        for key, value in expected.items():
            with self.subTest(key):
                # Zweimal: im Schritt, der die Historie holt, und im Prüfschritt.
                self.assertEqual(self.text.count("          %s: %s\n" % (key, value)), 2)
        # Jeder ${{ }}-Ausdruck steht in einer env-Zuweisung eines der beiden Schritte oder in concurrency.
        for line in self.text.splitlines():
            if "${{" in line and not line.lstrip().startswith("#"):
                self.assertRegex(line, r"^          SCRUB_(BASE|HEAD): |^  group: |^  cancel-in-progress: ", line)

    def test_pr_texts_never_in_step_env(self):
        # GitHub zeigt die env-Werte eines Schritts im Log; PR-Texte liest das Skript aus GITHUB_EVENT_PATH.
        code = "\n".join(l for l in self.text.splitlines() if not l.lstrip().startswith("#"))
        for expr in ("pull_request.title", "pull_request.body", "head_ref", "head.ref"):
            with self.subTest(expr):
                self.assertNotIn(expr, code)

    def test_push_runs_are_never_cancelled(self):
        # Jeder Push prüft nur before..sha; ein abgebrochener Lauf würde von keinem späteren nachgeholt.
        conc = top_level_block(self.text, "concurrency")
        self.assertIn("  group: public-scrub-${{ github.event_name == 'push' && github.sha || github.ref }}", conc)
        self.assertIn("  cancel-in-progress: ${{ github.event_name == 'pull_request' }}", conc)

    def test_runner_and_checkout_match_other_workflows(self):
        self.assertEqual(re.findall(r"^\s*runs-on:\s*(\S+)", self.text, re.M), ["ubuntu-24.04"])
        with open(os.path.join(ROOT, ".github", "workflows", "test.yml"), encoding="utf-8") as f:
            other = f.read()
        for action in re.findall(r"uses: (actions/checkout@\S+)", self.text):
            self.assertIn(action, other)


class FetchStepTest(unittest.TestCase):
    """Der Schritt vor der Prüfung holt base und head nach; hier läuft er gegen ein eigenes origin."""

    BRANCH = "geheimer-branchname"

    def setUp(self):
        with open(WorkflowTest.PATH, encoding="utf-8") as f:
            self.script = "\n".join(run_lines(f.read())[:-1])
        self.assertIn("git fetch", self.script, "kein Schritt, der die Historie holt")
        self.dir = tempfile.mkdtemp(prefix="scrub-fetch-")
        self.addCleanup(shutil.rmtree, self.dir)
        self.origin = os.path.join(self.dir, "origin")
        self.clone = os.path.join(self.dir, "clone")
        git(self.dir, "init", "-q", self.origin)
        git(self.origin, "checkout", "-q", "-b", "main")
        git(self.origin, "config", "uploadpack.allowAnySHA1InWant", "true")  # wie GitHub
        self.commits = [self.commit("c%d" % i) for i in range(4)]

    def commit(self, message):
        git(self.origin, "commit", "-q", "--allow-empty", "-m", message)
        return git(self.origin, "rev-parse", "HEAD")

    def fetch(self, checked_out, base, head):
        """Flacher Stand wie nach actions/checkout, dann der Schritt aus dem Workflow."""
        git(self.dir, "init", "-q", self.clone)
        git(self.clone, "remote", "add", "origin", "file://" + self.origin)
        git(self.clone, "fetch", "-q", "--no-tags", "--depth=1", "origin", checked_out)
        git(self.clone, "checkout", "-q", "--detach", checked_out)
        return subprocess.run(["bash", "-e", "-c", self.script], cwd=self.clone, capture_output=True, text=True,
                              timeout=30, env=dict(os.environ, SCRUB_BASE=base, SCRUB_HEAD=head))

    def shas(self, base, head):
        return [s for s, _ in cpt.commit_messages(self.clone, base, head)]

    def test_pull_request_gets_the_whole_range_and_prints_no_branch_name(self):
        git(self.origin, "checkout", "-q", "-b", self.BRANCH, self.commits[1])
        own = [self.commit("p%d" % i) for i in range(3)]
        git(self.origin, "checkout", "-q", "--detach", "main")
        git(self.origin, "merge", "-q", "--no-ff", "-m", "Merge", own[-1])
        merge = git(self.origin, "rev-parse", "HEAD")
        r = self.fetch(merge, self.commits[-1], own[-1])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout + r.stderr, "")
        self.assertEqual(self.shas(self.commits[-1], own[-1]), own[::-1])
        self.assertNotIn(self.BRANCH, git(self.clone, "for-each-ref"))

    def test_push_of_several_commits_gets_all_of_them(self):
        # Beim Push ist head selbst der flache Commit; ohne --unshallow fehlten seine Vorgänger still.
        r = self.fetch(self.commits[-1], self.commits[0], self.commits[-1])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.shas(self.commits[0], self.commits[-1]), self.commits[:0:-1])

    def test_all_zero_base_fetches_only_head(self):
        r = self.fetch(self.commits[-1], "0" * 40, self.commits[-1])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.shas("0" * 40, self.commits[-1]), [self.commits[-1]])

    def test_unknown_base_is_red(self):
        self.assertNotEqual(self.fetch(self.commits[-1], "1" * 40, self.commits[-1]).returncode, 0)


if __name__ == "__main__":
    unittest.main()
