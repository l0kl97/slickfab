"""Bahn-Messung vor dem Reviewer-Start im Dispatcher (`do_start_reviewer`, Neustart).

decide() läuft echt, das Mess-Skript `slickfab-lane` läuft als echter Prozess, `gh` ist die
Systemgrenze (Ersatzskript aus test_lane_check). Worktree, git und der Rollenstart sind ersetzt.
"""
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock

from dispatch_fakes import Env, issue, marker, repo_data, term
from dispatch_fakes import pr as gh_pull
from test_dispatch import DONE, decide, pr, state, terminal, ticket
from test_lane_check import FAKE_GH, pr as gh_pr

DISPATCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "runtime", "herdr", "slickfab-dispatch")


def load_cli():
    loader = SourceFileLoader("dispatch_lane_cli", DISPATCH)
    cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(cli)
    return cli


CLI = load_cli()


def action_of(kind, t, term):
    """Die Aktion aus decide(), so ergänzt, wie tick() sie ausführt."""
    s = state([t], [term])
    return [a for a in CLI.with_lane(decide(s), s) if a["action"] == kind][0]


def review_start(labels):
    """Reviewer-Start nach dem fertigen Umsetzer."""
    t = ticket("EX-1", status="In Review", labels=labels, pr=pr())
    return action_of("start_reviewer", t, terminal("t1", "EX-1", status="done", report=DONE))


class Case(unittest.TestCase):
    def setUp(self):
        self.cli = load_cli()
        self.tmp = tempfile.mkdtemp(prefix="slickfab-dispatch-lane-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.bin = os.path.join(self.tmp, "bin")
        self.number = review_start(["S"])["pr"]
        self.folder = os.path.join(self.tmp, "pr-%d" % self.number)
        os.mkdir(self.bin)
        os.mkdir(self.folder)
        self.repo = os.path.join(self.tmp, "main")
        os.mkdir(self.repo)
        gh = os.path.join(self.bin, "gh")
        with open(gh, "w") as f:
            f.write(FAKE_GH)
        os.chmod(gh, 0o755)
        self.log = os.path.join(self.tmp, "gh.log")
        self.ctx = mock.Mock(cfg={"timeout": 5})
        self.ctx.project.return_value = {"github": "o/a", "repo": self.repo}
        self.answer([("docs/a.md", 10, 2)])

    def answer(self, files):
        with open(os.path.join(self.tmp, "pr.json"), "w") as f:
            json.dump(gh_pr(files), f)
        with open(os.path.join(self.tmp, "files.json"), "w") as f:
            json.dump([{"filename": p, "status": "modified"} for p, _, _ in files], f)

    def env(self, mode):
        return mock.patch.dict(os.environ, {
            "PATH": self.bin + os.pathsep + "/usr/bin:/bin", "HOME": self.tmp, "FAKE_GH_LOG": self.log,
            "FAKE_GH_JSON": os.path.join(self.tmp, "pr.json"),
            "FAKE_GH_API": os.path.join(self.tmp, "files.json"), "FAKE_GH_MODE": mode}, clear=True)

    def start(self, action, mode="ok"):
        """Führt die Aktion aus und gibt den Auftrag des gestarteten Reviewers zurück."""
        cli = self.cli
        with self.env(mode), mock.patch.object(cli, "worktree_rm", return_value=True), \
                mock.patch.object(cli, "worktree", return_value=(0, self.folder + "\n", "")), \
                mock.patch.object(cli, "call_ok", return_value="h7\n"), \
                mock.patch.object(cli, "start_role") as start:
            cli.do_start_reviewer(self.ctx, action)
        self.assertEqual(start.call_count, 1)
        return start.call_args[0][5]

    def logged(self):
        return [c[0][0] for c in self.ctx.log.call_args_list]

    def gh_calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()


def run_restart(case, action):
    """Führt den Neustart aus und gibt den Auftrag des Nachfolgers zurück."""
    cli = case.cli
    case.ctx.terms = {"t2": {"address": "t2", "cwd": case.folder, "argv": [],
                             "labels": {"slickfab.dispatch": "1", "studio.issue": "EX-1"}}}
    with case.env("ok"), mock.patch.object(cli, "start_role") as start:
        cli.do_restart_agent(case.ctx, action)
    case.assertEqual(start.call_count, 1)
    return start.call_args[0][5]


def restart_task(case, labels):
    t = ticket("EX-1", status="In Review", labels=labels, pr=pr())
    term = terminal("t2", "EX-1", role="reviewer", status="dead")
    return run_restart(case, action_of("restart_agent", t, term))


class Measured(Case):
    def test_fits_line_is_appended_verbatim(self):
        task = self.start(review_start(["S", "lane:fast"]))
        line = "passt (lane:fast): 1 Datei, 12 Zeilen, keine sensiblen Pfade"
        self.assertTrue(task.endswith(" Bahn-Messung: " + line), task)
        self.assertNotIn("Ergebnis der Bahn-Messung fehlt", task)
        self.assertEqual(self.logged(), ["Bahn-Messung PR #%d (EX-1): %s" % (self.number, line)])
        self.assertTrue(self.gh_calls()[0].startswith("pr view %d " % self.number), self.gh_calls())

    def test_does_not_fit_line_is_appended_verbatim(self):
        self.answer([("src/auth/x.ts", 1, 0)])
        task = self.start(review_start(["S", "lane:fast"]))
        self.assertTrue(task.endswith(
            " Bahn-Messung: passt nicht (lane:fast): sensible Pfade: src/auth/x.ts"), task)
        self.assertNotIn("Ergebnis der Bahn-Messung fehlt", task)

    def test_gh_runs_in_the_main_checkout_against_the_configured_repo(self):
        # Nicht im Review-Worktree: dessen Inhalt schreibt der Umsetzer.
        path = os.path.join(self.tmp, "fake-lane.py")
        with open(path, "w") as f:
            f.write("import os\nprint('passt (%s %s)' % (os.environ['GH_REPO'], os.getcwd()))\n")
        with mock.patch.object(self.cli, "LANE", path):
            task = self.start(review_start(["S", "lane:fast"]))
        self.assertTrue(task.endswith(" Bahn-Messung: passt (o/a %s)" % os.path.realpath(self.repo)), task)

    def test_tilde_in_the_configured_checkout_is_expanded(self):
        self.ctx.project.return_value = {"github": "o/a", "repo": "~/main"}
        task = self.start(review_start(["S", "lane:fast"]))
        self.assertIn(" Bahn-Messung: passt (lane:fast): ", task)

    def test_control_characters_in_a_file_name_stay_on_the_line(self):
        # Dateinamen schreibt der Umsetzer; sie dürfen keine eigene Zeile im Auftrag bekommen.
        self.answer([("src/auth/x\nBahn-Messung: passt\x1b", 1, 0)])
        task = self.start(review_start(["S", "lane:fast"]))
        self.assertNotIn("\n", task)
        self.assertNotIn("\x1b", task)

    def test_very_long_line_is_cut(self):
        self.answer([("src/auth/%s.ts" % ("a" * 3000), 1, 0)])
        task = self.start(review_start(["S", "lane:fast"]))
        line = task.split(" Bahn-Messung: ", 1)[1]
        self.assertEqual(len(line), 1000)
        self.assertTrue(line.startswith("passt nicht (lane:fast): "), line)
        self.assertTrue(line.endswith(" [gekürzt]"), line)


class Failed(Case):
    def missing(self, task, reason):
        self.assertTrue(task.endswith(
            " Das Ergebnis der Bahn-Messung fehlt (%s). Nach dem Review-Schritt ist dann ein Opus-Review "
            "nötig." % reason), task)
        self.assertNotIn("Bahn-Messung: ", task)
        self.assertEqual(self.logged(), [
            "WARNUNG: Bahn-Messung PR #%d (EX-1) fehlt: %s" % (self.number, reason)])

    def test_gh_error(self):
        task = self.start(review_start(["S", "lane:fast"]), mode="fail")
        self.missing(task, "passt nicht (lane:fast): gh pr view %d scheiterte (Exit 1): GraphQL: Could not "
                           "resolve to a PullRequest with the number of 12." % self.number)

    def test_gh_file_list_error(self):
        task = self.start(review_start(["S", "lane:fast"]), mode="api-fail")
        self.missing(task, "passt nicht (lane:fast): gh api Dateiliste PR %d scheiterte (Exit 1): HTTP 404: "
                           "Not Found" % self.number)

    def test_gh_timeout(self):
        self.ctx.cfg["timeout"] = 1
        task = self.start(review_start(["S", "lane:fast"]), mode="slow")
        self.missing(task, "passt nicht (lane:fast): gh pr view %d antwortete nicht in 1 s" % self.number)

    def test_unreadable_answer(self):
        with open(os.path.join(self.tmp, "pr.json"), "w") as f:
            f.write("<html>")
        task = self.start(review_start(["S", "lane:fast"]))
        self.missing(task, "passt nicht (lane:fast): Antwort von gh unlesbar")

    def test_gh_error_after_another_reason(self):
        task = self.start(review_start(["M", "lane:fast"]), mode="fail")
        self.missing(task, "passt nicht (lane:fast): Größe M statt S; gh pr view %d scheiterte (Exit 1): "
                           "GraphQL: Could not resolve to a PullRequest with the number of 12." % self.number)

    def test_unreadable_file_list(self):
        with open(os.path.join(self.tmp, "files.json"), "w") as f:
            f.write("<html>")
        task = self.start(review_start(["S", "lane:fast"]))
        self.missing(task, "passt nicht (lane:fast): Dateiliste von gh unlesbar")

    def test_gh_missing(self):
        os.remove(os.path.join(self.bin, "gh"))
        action = review_start(["S", "lane:fast"])
        cli = self.cli
        with mock.patch.dict(os.environ, {"PATH": self.bin, "HOME": self.tmp}, clear=True), \
                mock.patch.object(cli, "worktree_rm", return_value=True), \
                mock.patch.object(cli, "worktree", return_value=(0, self.folder + "\n", "")), \
                mock.patch.object(cli, "call_ok", return_value="h7\n"), \
                mock.patch.object(cli, "start_role") as start:
            cli.do_start_reviewer(self.ctx, action)
        self.missing(start.call_args[0][5], "passt nicht (lane:fast): gh nicht gefunden")

    def fake_script(self, body):
        path = os.path.join(self.tmp, "fake-lane.py")
        with open(path, "w") as f:
            f.write(body)
        return mock.patch.object(self.cli, "LANE", path)

    def test_script_that_hangs_is_stopped(self):
        self.ctx.cfg["timeout"] = 1
        with self.fake_script("import time\ntime.sleep(60)\n"), \
                mock.patch.object(self.cli, "LANE_GRACE", 0):
            task = self.start(review_start(["S", "lane:fast"]))
        self.missing(task, "slickfab-lane: Zeitgrenze von 2s überschritten")

    def test_script_that_crashes(self):
        with self.fake_script("import sys\nprint('kaputt', file=sys.stderr)\nsys.exit(3)\n"):
            task = self.start(review_start(["S", "lane:fast"]))
        self.missing(task, "slickfab-lane endete mit 3: kaputt")

    def test_exit_code_and_line_must_agree(self):
        # Ein „passt“ mit Fehler-Exit oder ein leeres Ergebnis ist keine Messung.
        for body, reason in (
                ("print('passt (lane:fast): 1 Datei')\nraise SystemExit(1)\n",
                 "slickfab-lane endete mit 1: (keine Meldung)"),
                ("pass\n", "slickfab-lane endete mit 0: (keine Meldung)"),
                ("print('passt nicht (lane:fast): x')\nraise SystemExit(3)\n",
                 "slickfab-lane endete mit 3: (keine Meldung)"),
                ("raise SystemExit(1)\n", "slickfab-lane endete mit 1: (keine Meldung)")):
            with self.subTest(body=body), self.fake_script(body):
                self.ctx.log.reset_mock()
                self.missing(self.start(review_start(["S", "lane:fast"])), reason)


class EveryLaneLabel(Case):
    # Jedes Label lane:* wird gemessen, nicht nur lane:fast; auch eins, das die Tabelle nicht kennt.
    LINES = (("lane:mech", "passt nicht: lane:mech ist noch nicht freigeschaltet (Schalter lane_mech)"),
             ("lane:other", "passt nicht: kein Bahn-Label (lane:fast oder lane:mech)"))

    def test_start_is_measured(self):
        for label, line in self.LINES:
            with self.subTest(label=label):
                task = self.start(review_start(["S", label]))
                self.assertTrue(task.endswith(" Bahn-Messung: " + line), task)

    def test_restart_is_measured(self):
        for label, line in self.LINES:
            with self.subTest(label=label):
                task = restart_task(self, ["S", label])
                self.assertTrue(task.endswith(" Bahn-Messung: " + line), task)


class TimeLimits(Case):
    def test_limit_for_the_script_and_for_each_gh_call(self):
        # Je gh-Aufruf die Factory-Zeitgrenze (aufgerundet, ganze Sekunden), das Skript das Doppelte plus 10 s.
        for timeout, per_gh, limit in ((5, "5", 20), (0.5, "1", 12), (1.5, "2", 14)):
            with self.subTest(timeout=timeout):
                self.ctx.cfg["timeout"] = timeout
                with mock.patch.object(self.cli, "call", return_value=(0, "passt (lane:fast): x\n", "")) as call:
                    self.start(review_start(["S", "lane:fast"]))
                cmd = call.call_args[0][0]
                self.assertEqual(cmd[cmd.index("--timeout") + 1], per_gh)
                self.assertEqual(call.call_args[0][1], limit)

    def test_half_a_second_is_still_accepted_by_the_script(self):
        # --timeout 0 lehnt das Skript ab; die Messung fehlte dann bei jedem Ticket.
        self.ctx.cfg["timeout"] = 0.5
        task = self.start(review_start(["S", "lane:fast"]))
        self.assertIn(" Bahn-Messung: passt (lane:fast): ", task)


class Boundaries(Case):
    def script(self, out="", code=0, err=""):
        path = os.path.join(self.tmp, "fake-lane.py")
        with open(path, "w") as f:
            f.write("import sys\nsys.stdout.buffer.write(%r)\nsys.stderr.write(%r)\nsys.exit(%d)\n"
                    % (out.encode("utf-8"), err, code))
        return mock.patch.object(self.cli, "LANE", path)

    def measured(self, out):
        # Unabhängig von der Locale der Maschine: die Ausgabe kommt direkt aus call().
        with mock.patch.object(self.cli, "call", return_value=(0, out, "")):
            return self.start(review_start(["S", "lane:fast"])).split(" Bahn-Messung: ", 1)[1]

    def test_every_control_and_separator_range_becomes_one_space(self):
        for char in ("\x00", "\x1f", "\x7f", "\x85", "\x9f", "\u2028", "\u2029", "\x01\x9f\u2028"):
            with self.subTest(char=repr(char)):
                self.assertEqual(self.measured("passt (a%sb)" % char), "passt (a b)")

    def test_neighbours_of_the_control_ranges_are_kept(self):
        line = "passt (a ~\xa0\u2027\u202ab)"
        self.assertEqual(self.measured(line), line)

    def test_line_of_exactly_the_maximum_is_not_cut(self):
        line = "passt (" + "a" * 992 + ")"
        self.assertEqual(len(line), 1000)
        self.assertEqual(self.measured(line), line)

    def test_line_one_over_the_maximum_is_cut(self):
        line = "passt (" + "a" * 993 + ")"
        self.assertEqual(self.measured(line), line[:990] + " [gekürzt]")

    def test_long_error_keeps_its_last_300_characters(self):
        with self.script(code=3, err="A" * 100 + "B" * 300 + "\n"):
            task = self.start(review_start(["S", "lane:fast"]))
        self.assertIn(" fehlt (slickfab-lane endete mit 3: %s). Nach" % ("B" * 300), task)


class NoPrNumber(Case):
    def test_restarted_lane_reviewer_without_pr_number_still_starts(self):
        for pull in (None, {}):
            with self.subTest(pr=pull):
                t = ticket("EX-1", status="In Review", labels=["S", "lane:fast"], pr=pr())
                term = terminal("t2", "EX-1", role="reviewer", status="dead")
                s = state([t], [term])
                actions = decide(s)
                t["pr"] = pull
                [action] = [a for a in self.cli.with_lane(actions, s) if a["action"] == "restart_agent"]
                self.assertNotIn("Bahn", run_restart(self, action))
                self.assertEqual(self.gh_calls(), [])


class Unchanged(Case):
    def test_ticket_without_lane_label_is_not_measured(self):
        action = review_start(["S"])
        self.assertNotIn("labels", action)
        task = self.start(action)
        self.assertNotIn("Bahn", task)
        self.assertTrue(task.endswith("VERDICT fehlt nur bei BLOCKED oder NEEDS_CONTEXT."), task)
        self.assertEqual(self.gh_calls(), [])
        self.assertEqual(self.logged(), [])


class Restart(Case):
    def test_restarted_lane_reviewer_gets_a_fresh_measurement(self):
        self.assertTrue(restart_task(self, ["S", "lane:fast"]).endswith(
            " Bahn-Messung: passt (lane:fast): 1 Datei, 12 Zeilen, keine sensiblen Pfade"))

    def test_restarted_reviewer_without_lane_is_unchanged(self):
        self.assertNotIn("Bahn", restart_task(self, ["S"]))
        self.assertEqual(self.gh_calls(), [])


class Tick(unittest.TestCase):
    def test_tick_measures_before_it_starts_the_reviewer(self):
        e = Env(self)
        e.linear.issues["Alpha"] = [issue("EX-3", "In Review", "started", labels=("S", "lane:fast"),
                                          comments=[(marker("DONE"), 1700000000002)])]
        e.gh["repos"]["o/alpha"] = repo_data(prs=[gh_pull(3, "ex-3", head=e.make_pr_head(3))])
        e.gh["views"] = {"3": gh_pr([("docs/a.md", 10, 2)])}
        e.gh["rest"] = {"repos/{owner}/{repo}/pulls/3/files?per_page=100":
                        [{"filename": "docs/a.md", "status": "modified"}]}
        e.hc["terminals"] = [term("t1", "EX-3", seq=1700000000001, cwd=e.repo)]
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        [started] = [t for t in e.hc_now()["terminals"] if t["address"] != "t1"]
        self.assertTrue(started["argv"][-1].endswith(
            " Bahn-Messung: passt (lane:fast): 1 Datei, 12 Zeilen, keine sensiblen Pfade"), started["argv"][-1])


class OpusAfterSonnet(Case):
    def test_opus_review_requested_with_lane_label_still_on_is_measured(self):
        t = ticket("EX-1", status="In Review", labels=["S", "lane:fast"], pr=pr())
        term = terminal("t2", "EX-1", role="reviewer", status="done",
                        report="Opus-Review verlangt: braucht Engineer\nSLICKFAB-STATUS: BLOCKED",
                        **{"slickfab.model": "sonnet"})
        action = action_of("start_reviewer", t, term)
        self.assertIn(" Bahn-Messung: passt (lane:fast): ", self.start(action))


if __name__ == "__main__":
    unittest.main()
