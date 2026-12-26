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

from test_dispatch import DONE, decide, pr, state, terminal, ticket
from test_lane_check import FAKE_GH, pr as gh_pr

DISPATCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "runtime", "herdr", "slickfab-dispatch")


def load_cli():
    loader = SourceFileLoader("dispatch_lane_cli", DISPATCH)
    cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(cli)
    return cli


def review_start(labels):
    """Die Aktion, die decide() nach dem fertigen Umsetzer liefert."""
    t = ticket("EX-1", status="In Review", labels=labels, pr=pr())
    acts = decide(state([t], [terminal("t1", "EX-1", status="done", report=DONE)]))
    return [a for a in acts if a["action"] == "start_reviewer"][0]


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
        gh = os.path.join(self.bin, "gh")
        with open(gh, "w") as f:
            f.write(FAKE_GH)
        os.chmod(gh, 0o755)
        self.log = os.path.join(self.tmp, "gh.log")
        self.ctx = mock.Mock(cfg={"timeout": 5})
        self.ctx.project.return_value = {"github": "o/a"}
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
    def restart_task(self, labels):
        t = ticket("EX-1", status="In Review", labels=labels, pr=pr())
        term = terminal("t2", "EX-1", role="reviewer", status="dead")
        action = [a for a in decide(state([t], [term])) if a["action"] == "restart_agent"][0]
        cli = self.cli
        self.ctx.terms = {"t2": {"address": "t2", "cwd": self.folder, "argv": [],
                                 "labels": {"slickfab.dispatch": "1", "studio.issue": "EX-1"}}}
        with self.env("ok"), mock.patch.object(cli, "start_role") as start:
            cli.do_restart_agent(self.ctx, action)
        return start.call_args[0][5]

    def test_restarted_reviewer_without_lane_is_unchanged(self):
        self.assertNotIn("Bahn", self.restart_task(["S"]))
        self.assertEqual(self.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
