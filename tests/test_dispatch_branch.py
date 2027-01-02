"""Branchname und PR-Zuordnung des Dispatchers in öffentlichen und privaten Repos.

Im öffentlichen Repo steht keine Ticket-ID im Branch, in Commits, PR-Titel und PR-Text. Der
Dispatcher vergibt dort einen neutralen Namen und rechnet ihn bei der Zuordnung nach.
"""
import hashlib
import os
import re
import unittest

from dispatch_fakes import RUN_WT, Env, issue, marker, planned, pr, repo_data, term
from test_dispatch import decide
from test_public_scrub import COMPILED

B = 1700000000000
# Von Hand nachgerechnet: sha256 über Projektname und Ticket-ID ohne Trennzeichen, erste 10 Zeichen
NEW = "fab-" + hashlib.sha256(b"alphaEX-1").hexdigest()[:10]
OLD = "ex-1"


class BranchCase(unittest.TestCase):
    def state(self, private=False, prs=(), status="In Progress", comments=(), terms=(), labels=("S",)):
        e = Env(self)
        stype = "unstarted" if status == "Todo" else "started"
        e.linear.issues["Alpha"] = [issue("EX-1", status, stype, labels=labels, files=["a.py"], comments=comments)]
        repo = repo_data(prs=prs)
        repo["isPrivate"] = private
        if private == "absent":
            del repo["isPrivate"]
        e.gh["repos"]["o/alpha"] = repo
        e.hc["terminals"] = list(terms)
        return e

    def done(self, private, prs):
        """Umsetzer fertig: Findet der Dispatcher den PR, startet er den Reviewer."""
        return self.state(private, prs, comments=[(marker("DONE"), B + 2)], terms=[term("t1", "EX-1", seq=B + 1)])

    def rework(self, private, prs, rounds=3, **kw):
        old = [(marker("DONE", "REWORK"), B - 10 + n) for n in range(rounds - 1)]
        return self.state(private, prs, "In Review", old + [(marker("DONE", "REWORK"), B + 4)],
                          [term("t1", "EX-1", seq=B + 1, cwd=None),
                           term("t2", "EX-1", "reviewer", seq=B + 3, labels={"slickfab.head": "h1"})], **kw)

    def plan(self, e):
        r = e.run("tick", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [a for a in planned(r.stdout) if a.get("ticket") == "EX-1"]

    def tick(self, e):
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [t for t in e.hc_now()["terminals"] if t["address"] == "t50"]


class Assignment(BranchCase):
    def test_pr_is_found_by_either_name_in_public_and_private_repos(self):
        # Alter Name im öffentlichen Repo = Übergang; neuer Name im privaten = wurde mittendrin privat
        for private in (True, False, None, "absent"):
            for branch in (OLD, NEW, NEW.upper()):
                with self.subTest(private=private, branch=branch):
                    [a] = self.plan(self.done(private, [pr(7, branch)]))
                    self.assertEqual((a["action"], a.get("pr")), ("start_reviewer", 7))

    def test_name_belongs_to_exactly_one_project_and_ticket(self):
        for text in ("betaEX-1", "alphaEX-2", "AlphaEX-1", "EX-1"):
            other = "fab-" + hashlib.sha256(text.encode()).hexdigest()[:10]
            with self.subTest(text=text):
                [a] = self.plan(self.done(False, [pr(7, other)]))
                self.assertEqual(a["action"], "needs_human")

    def test_fork_pr_or_foreign_base_with_the_new_name_is_not_assigned(self):
        for kw in ({"cross": True}, {"base": "release"}):
            with self.subTest(**kw):
                [a] = self.plan(self.done(False, [pr(7, NEW, **kw)]))
                self.assertEqual(a["action"], "needs_human")
                self.assertIn("kein offener Pull Request", a["reason"])
        [a] = self.plan(self.done(False, [pr(8, NEW, cross=True), pr(7, OLD)]))   # kein Konflikt durch den Fork
        self.assertEqual((a["action"], a.get("pr")), ("start_reviewer", 7))

    def test_open_pr_wins_over_merged_one_under_the_other_name(self):
        for opened, merged in ((OLD, NEW), (NEW, OLD)):
            for private in (True, False):
                with self.subTest(opened=opened, private=private):
                    [a] = self.plan(self.done(private, [pr(9, merged, state="MERGED"), pr(7, opened)]))
                    self.assertEqual((a["action"], a.get("pr")), ("start_reviewer", 7))

    def test_newer_merged_pr_counts_when_both_are_merged(self):
        for first, second in ((OLD, NEW), (NEW, OLD)):
            prs = [pr(7, first, state="MERGED"), pr(9, second, state="MERGED")]
            prs[1]["mergedAt"] = "2026-01-01T00:00:00Z"   # lange her; am älteren PR fehlt die Angabe
            [a] = self.plan(self.done(False, prs))
            self.assertIn("PR gemergt", a["reason"])

    def test_two_open_prs_under_both_names_go_to_the_human(self):
        for private in (True, False):
            for status, labels in (("Todo", ("S",)), ("In Progress", ("S",)), ("In Review", ("S", "slickfab:ready"))):
                with self.subTest(private=private, status=status):
                    e = self.state(private, [pr(7, OLD), pr(8, NEW)], status, labels=labels)
                    [a] = self.plan(e)
                    self.assertEqual(a["action"], "needs_human")
                    self.assertIn("#7 und #8", a["reason"])
        for label in ("slickfab:needs-human", "slickfab:replan"):   # schon angehalten: nicht jeden tick neu
            e = self.state(False, [pr(7, OLD), pr(8, NEW)], labels=("S", label))
            self.assertEqual(self.plan(e), [])


class WorktreeName(BranchCase):
    def start(self, private):
        e = self.state(private, status="Todo")
        [t] = self.tick(e)
        return e, t

    def test_public_or_unreadable_visibility_starts_under_the_neutral_name(self):
        for private in (False, None, "absent", "true"):
            with self.subTest(private=private):
                e, t = self.start(private)
                self.assertEqual(e.worktrees(), [NEW])
                self.assertEqual(t["cwd"], os.path.join(e.wt_root, "alpha", NEW))

    def test_private_repo_stays_as_before(self):
        e, t = self.start(True)
        self.assertEqual(e.worktrees(), [OLD])
        self.assertIn("mit der Ticket-ID", t["argv"][-1])
        self.assertNotIn("öffentlich", t["argv"][-1])

    def test_visibility_change_keeps_the_one_worktree(self):
        for private, name in ((False, OLD), (True, NEW)):   # angelegt unter dem Namen von vorher
            for prs in ([], [pr(7, name)]):
                with self.subTest(private=private, prs=len(prs)):
                    e = self.rework(private, prs)
                    os.makedirs(os.path.join(e.wt_root, "alpha", name))
                    [t] = self.tick(e)
                    self.assertEqual(t["cwd"], os.path.join(e.wt_root, "alpha", name))
                    self.assertEqual(e.worktrees(), [name])

    def test_with_both_folders_the_open_pr_decides(self):
        for private in (True, False):
            for name in (OLD, NEW):
                with self.subTest(private=private, name=name):
                    e = self.rework(private, [pr(7, name)])
                    for n in (OLD, NEW):
                        os.makedirs(os.path.join(e.wt_root, "alpha", n))
                    [a] = self.plan(e)
                    self.assertEqual(a["worktree"], name)

    def test_merge_removes_the_worktree_under_either_name(self):
        for private, name in ((False, NEW), (False, OLD), (True, NEW)):
            with self.subTest(private=private, name=name):
                e = self.state(private, [pr(7, name, head="h1")], "In Review", [(marker("DONE", "MERGE"), B + 4)],
                               [term("t2", "EX-1", "reviewer", seq=B + 3, labels={"slickfab.head": "h1"})])
                e.config["projects"]["alpha"]["auto_merge"] = True
                e.write_state()
                RUN_WT(e, "add", name)
                self.assertEqual(e.run("tick").returncode, 0)
                self.assertIn(["pr", "merge"], [c[:2] for c in e.calls("gh")])
                self.assertEqual(e.worktrees(), [])


class TaskText(BranchCase):
    def assert_public(self, text):
        self.assertIn("Das Repo ist öffentlich: Die Ticket-ID steht nicht in Branch, Commits, PR-Titel und PR-Text",
                      text)
        self.assertNotIn("mit der Ticket-ID", text)
        # Der Umsetzer braucht die ID, um das Ticket zu lesen: Sie steht nur als Verweis auf Linear da.
        rest = re.sub(r"Linear(-Issue)? EX-1\b", "", text)
        self.assertNotRegex(rest, r"(?i)ex-1\b")

    def test_start_task_asks_for_no_id_in_public_texts(self):
        [t] = self.tick(self.state(False, status="Todo"))
        self.assert_public(t["argv"][-1])
        self.assertIn(NEW, t["argv"][-1])

    def test_rework_and_fallback_tasks_say_so_too(self):
        e = self.rework(False, [pr(7, NEW)], rounds=1)
        self.assertEqual(self.tick(e), [])
        [send] = [c for c in e.calls("hc") if c[0] == "send"]
        self.assert_public(send[-1])
        fresh = self.rework(False, [pr(7, NEW)])
        lane = self.state(False, comments=[(marker("BLOCKED"), B + 2)], terms=[term("t1", "EX-1", seq=B + 1)],
                          labels=("S", "lane:fast"))
        for e in (fresh, lane):
            os.makedirs(os.path.join(e.wt_root, "alpha", NEW))
            [t] = self.tick(e)
            self.assert_public(t["argv"][-1])

    def test_debug_task_says_so_only_in_a_public_repo(self):
        for private in (False, None, True):
            with self.subTest(private=private):
                e = self.state(private)
                e.gh["repos"]["o/alpha"]["defaultBranchRef"]["target"]["statusCheckRollup"] = {"state": "FAILURE"}
                [t] = self.tick(e)
                self.assertEqual(t["labels"]["studio.role"], "debug")
                if private:
                    self.assertNotIn("öffentlich", t["argv"][-1])
                else:
                    self.assert_public(t["argv"][-1])

    def test_private_rework_stays_without_the_note(self):
        e = self.rework(True, [pr(7, OLD)], rounds=1)
        self.tick(e)
        [send] = [c for c in e.calls("hc") if c[0] == "send"]
        self.assertNotIn("öffentlich", send[-1])

    def test_new_name_hits_no_scrub_pattern(self):
        private_id = "SL" + "I-"   # zusammengesetzt: diese Datei prüft der Scrub auch
        hit = [n for n, rx in COMPILED if rx.search((private_id + "1").lower())]
        self.assertTrue(hit)   # Gegenprobe: der alte Name träfe
        from slickfab_dispatch import branch_names
        for n in range(1, 2001):
            new, _ = branch_names("alpha", private_id + str(n), True)
            self.assertRegex(new, r"^fab-[0-9a-f]{10}$")
            self.assertEqual([p for p, rx in COMPILED if rx.search(new)], [])


class RoundProof(BranchCase):
    def test_round_comment_names_the_pull_request_it_belongs_to(self):
        # implement nimmt eine Runde ohne REWORK nur an, wenn die Buchung zum offenen PR passt
        e = self.state(True, [pr(7, OLD, head="h1", ci="FAILURE")], "In Review", [(marker("DONE", "MERGE"), B + 4)],
                       [term("t1", "EX-1", seq=B + 1),
                        term("t2", "EX-1", "reviewer", seq=B + 3, labels={"slickfab.head": "h1"})])
        self.tick(e)
        [body] = e.linear.comments("EX-1")
        self.assertIn("Nachbesserung Runde 1 an Pull Request #7 ohne Review-Urteil (ci).", body)
        self.assertEqual(body.splitlines()[-1], "SLICKFAB-ROUND: 1")


class DecideContract(unittest.TestCase):
    def test_wrong_types_go_to_the_human(self):
        for field, value in (("worktree", 7), ("pr_conflict", "7"), ("pr_conflict", [7])):
            t = {"id": "EX-1", "project": "p", "assignee": "b", "status": "Todo", "labels": ["S"], "files": [],
                 "blockers": [], "rework_rounds": 0, "spec": None, "pr": None, field: value}
            [a] = decide({"assignee": "b", "projects": {"p": {"enabled": True}}, "tickets": [t], "terminals": []})
            self.assertEqual(a["action"], "needs_human", field)
            self.assertIn(field, a["reason"])


if __name__ == "__main__":
    unittest.main()
