"""Risk labels through the dispatcher, with GitHub and tracker calls mocked."""
import importlib.util
from importlib.machinery import SourceFileLoader
import unittest
from unittest import mock

from dispatch_fakes import SCRIPT, pr, repo_data
from test_dispatch import reviewed


class RiskLabelsTest(unittest.TestCase):
    def setUp(self):
        loader = SourceFileLoader("dispatch_risk_cli", SCRIPT)
        self.cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(self.cli)
        self.ctx = mock.Mock(cfg={"timeout": 1})
        self.ctx.project.return_value = {"github": "o/r", "auto_merge": True}

    def plan(self, labels, verdict="MERGE", review_head="abc123", **report_fields):
        pull = pr(7, "ex-1", head="abc123")
        pull["labels"] = {"nodes": [{"name": label} for label in labels]}
        repo = repo_data()
        repo.update(open={"nodes": [pull]})
        with mock.patch.object(self.cli, "call_json", return_value={"data": {"repository": repo}}):
            _, _, prs = self.cli.read_github(self.ctx.cfg, "o/r")
        return reviewed(verdict, pr_=prs["ex-1"], head=review_head, **report_fields)

    def execute(self, actions, error=None):
        with mock.patch.multiple(self.cli, worktree_rm=mock.DEFAULT, do_needs_human=mock.DEFAULT,
                                 linear_comment=mock.DEFAULT, linear_label=mock.DEFAULT) as stubs, \
                mock.patch.object(self.cli, "call_ok", side_effect=error) as call:
            failures = self.cli.execute(self.ctx, actions)
        return failures, [c.args[0] for c in call.call_args_list], stubs["do_needs_human"]

    def test_swaps_opposite_label_and_edits_before_merge(self):
        for risk, opposite in (("low", "high"), ("high", "low")):
            with self.subTest(risk=risk):
                actions = self.plan(["risk:" + opposite], risk="SLICKFAB-RISK: %s\n" % risk.upper())
                failures, commands, _ = self.execute(actions)
                expected = [["gh", "pr", "edit", "7", "--repo", "o/r", "--add-label", "risk:" + risk,
                             "--remove-label", "risk:" + opposite]]
                if risk == "low":
                    expected.append(["gh", "pr", "merge", "7", "--repo", "o/r",
                                     "--squash", "--match-head-commit", "abc123"])
                self.assertEqual((failures, commands), (0, expected))

    def test_label_without_merge_verdict_comes_from_report_section(self):
        actions = self.plan([], verdict="REPLAN", text="### Risiko\n\n`braucht Engineer` — Unsicher.")
        failures, commands, _ = self.execute(actions)
        self.assertEqual((failures, commands),
                         (0, [["gh", "pr", "edit", "7", "--repo", "o/r", "--add-label", "risk:high"]]))

    def test_does_not_edit_for_a_stale_review_or_an_already_matching_label(self):
        for labels, head in (([], "old"), (["risk:high"], "abc123")):
            with self.subTest(head=head):
                actions = self.plan(labels, review_head=head, risk="")
                self.assertEqual(self.execute(actions)[:2], (0, []))

    def test_failed_edit_prevents_merge_and_calls_for_a_human(self):
        actions = self.plan(["risk:high"])
        failures, commands, needs_human = self.execute(actions, self.cli.ActionError("write rejected"))
        self.assertEqual(failures, 1)
        self.assertEqual([cmd[:3] for cmd in commands], [["gh", "pr", "edit"]])
        self.assertIn("write rejected", needs_human.call_args.args[1]["reason"])
