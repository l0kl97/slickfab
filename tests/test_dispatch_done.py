"""Öffentliches Repo: Der Dispatcher setzt das Ticket nach dem Merge selbst auf Done.

Dort trägt der PR keine Ticket-ID, also kann die Linear-GitHub-Automatik ihn nicht zuordnen. Im privaten
Repo bleibt es bei „nie Done“.
"""
import json
import os
import unittest

from dispatch_fakes import REPO_ROOT, issue, marker, planned, pr, term
from test_dispatch import decide
from test_dispatch_branch import B, NEW, OLD, BranchCase

DONE = [("uuid-EX-1", "S-done")]


def merged(number=7, branch=NEW, at="2026-01-01T00:00:00Z", **kw):
    return dict(pr(number, branch, state="MERGED", **kw), mergedAt=at)


class DoneCase(BranchCase):
    def ready(self, private=False, prs=None, status="In Review", labels=("S", "slickfab:ready"), **kw):
        """Der übliche Fall: Das Ticket wartet als ready, der Mensch hat gemergt."""
        return self.state(private, [merged()] if prs is None else prs, status, labels=labels, **kw)

    def kinds(self, e):
        return [a["action"] for a in self.plan(e)]

    def run_tick(self, e, code=0, **kw):
        r = e.run("tick", **kw)
        self.assertEqual(r.returncode, code, r.stderr)
        return r


class SetsDone(DoneCase):
    def test_public_or_unreadable_visibility_sets_done(self):
        for private in (False, None, "absent", "true"):
            with self.subTest(private=private):
                e = self.ready(private)
                self.run_tick(e)
                self.assertEqual(e.linear.states_set(), DONE)
                self.assertEqual((e.linear.comments("EX-1"), e.linear.labels_set()), ([], []))
                self.assertIn("EX-1 auf Done gesetzt (PR #7 gemergt)", e.log())

    def test_private_repo_never_sets_done(self):
        for branch in (OLD, NEW):
            e = self.ready(True, [merged(branch=branch)])
            self.run_tick(e)
            self.assertEqual(e.linear.writes(), [])
        e = self.ready(True, [merged(branch=OLD)], labels=("S",), terms=[term("t1", "EX-1")])
        self.assertNotIn("set_done", self.kinds(e))

    def test_labels_and_terminals_do_not_matter(self):
        # Der Merge ist die Entscheidung des Menschen; so hält es auch die Automatik im privaten Repo.
        for labels in (("S",), (), ("S", "slickfab:needs-human"), ("S", "slickfab:replan")):
            for terms in ([], [term("t1", "EX-1")]):
                with self.subTest(labels=labels, terms=len(terms)):
                    self.assertEqual(self.kinds(self.ready(labels=labels, terms=terms)), ["set_done"])

    def test_done_despite_a_label_is_logged_and_the_label_stays(self):
        # Eine offene Frage muss sichtbar bleiben: Der einzige Schreibzugriff ist das Done.
        for label in ("slickfab:needs-human", "slickfab:replan", "slickfab:rework"):
            with self.subTest(label):
                e = self.ready(labels=("S", label))
                self.run_tick(e)
                self.assertEqual((e.linear.states_set(), len(e.linear.writes())), (DONE, 1))
                self.assertIn("EX-1 auf Done gesetzt (PR #7 gemergt) trotz Label %s, es bleibt stehen\n" % label,
                              e.log())
        for labels in (("S", "slickfab:ready"), ("S",)):   # ready wartet genau auf diesen Merge
            e = self.ready(labels=labels)
            self.run_tick(e)
            self.assertIn("EX-1 auf Done gesetzt (PR #7 gemergt)\n", e.log())

    def test_only_the_assigned_pr_merged_into_the_default_branch_counts(self):
        cases = {"fork": [merged(cross=True)], "anderer Zielzweig": [merged(base="release")],
                 "anderes Ticket": [merged(branch="fab-0123456789")], "offen": [pr(7, NEW)], "keiner": []}
        for name, prs in cases.items():
            with self.subTest(name):
                e = self.ready(prs=prs)
                self.run_tick(e)
                self.assertEqual(e.linear.writes(), [])

    def test_waits_until_the_merge_has_settled(self):
        for at in (None, "2999-01-01T00:00:00Z"):
            e = self.ready(prs=[merged(at=at)])
            self.run_tick(e)
            self.assertEqual(e.linear.writes(), [], at)

    def test_old_branch_name_in_a_public_repo_counts_too(self):
        self.assertEqual(self.kinds(self.ready(prs=[merged(branch=OLD)])), ["set_done"])


class HumanChangedTheStatus(DoneCase):
    def test_only_from_in_review(self):
        for status, stype in (("Backlog", "backlog"), ("In Progress", "started"), ("Canceled", "canceled"),
                              ("Duplicate", "duplicate"), ("Done", "completed")):
            with self.subTest(status):
                e = self.ready(status=status)
                e.linear.issues["Alpha"][0]["state"]["type"] = stype
                self.run_tick(e)
                self.assertEqual(e.linear.writes(), [])

    def test_todo_is_never_closed(self):
        self.assertEqual(self.kinds(self.ready(status="Todo")), [])

    def test_reason_for_the_human_fits_the_visibility(self):
        # Im öffentlichen Repo führt der Hinweis auf die Linear-GitHub-Automatik in die Irre.
        for private, branch in ((False, NEW), (True, OLD)):
            for role, verdict in (("implementer", None), ("reviewer", "MERGE")):
                with self.subTest(private=private, role=role):
                    [a] = self.plan(self.state(
                        private, [merged(branch=branch)], comments=[(marker("DONE", verdict), B + 2)],
                        terms=[term("t1", "EX-1", role, seq=B + 1, labels={"slickfab.head": "h1"})]))
                    self.assertEqual(a["action"], "needs_human")
                    self.assertEqual("Linear-GitHub-Automatik" in a["reason"], private)
                    self.assertEqual("PR gemergt (#7), Ticket steht auf In Progress" in a["reason"], not private)

    def test_status_changed_since_reading_is_left_alone(self):
        for now in ("In Progress", "Canceled", "Done"):
            with self.subTest(now):
                e = self.ready()
                e.linear.issue_now = {"state": {"name": now}}
                self.run_tick(e)
                self.assertEqual(e.linear.writes(), [])
                self.assertIn("EX-1 steht inzwischen auf %s" % now, e.log())

    def test_reopened_ticket_is_not_closed_again_for_the_same_pr(self):
        e = self.ready(labels=("S",), terms=[term("t1", "EX-1")])
        self.run_tick(e)
        e.linear.issues["Alpha"][0]["state"] = {"name": "In Review", "type": "started"}   # Mensch öffnet wieder
        self.run_tick(e)
        self.assertEqual(e.linear.states_set(), DONE)
        self.assertEqual(len(e.linear.writes()), 1)   # auch kein Label und kein Kommentar
        e.gh["repos"]["o/alpha"]["pullRequests"]["nodes"].append(merged(9, OLD))   # der nächste PR zählt wieder
        self.run_tick(e)
        self.assertEqual(e.linear.states_set(), DONE * 2)


class AnotherPrIsOpen(DoneCase):
    def test_open_pr_of_the_ticket_prevents_done(self):
        for extra in (pr(8, NEW), pr(8, OLD), pr(8, OLD.upper(), base="release"), pr(8, NEW, base="release")):
            with self.subTest(branch=extra["headRefName"], base=extra["baseRefName"]):
                e = self.ready(prs=[extra, merged()])
                self.run_tick(e)
                self.assertEqual(e.linear.states_set(), [])

    def test_open_pr_against_another_branch_is_reported_once(self):
        prs = [pr(8, NEW, base="release"), merged()]
        [a] = self.plan(self.ready(prs=prs))
        self.assertEqual(a["action"], "needs_human")
        self.assertIn("PR #7 gemergt, aber zum Ticket ist noch ein Pull Request offen", a["reason"])
        self.assertEqual(self.kinds(self.ready(prs=prs, labels=("S", "slickfab:needs-human"))), [])

    def test_fork_or_foreign_branch_does_not_prevent_done(self):
        # Sonst hielte ein Fremder mit einem Fork-PR jedes Ticket offen.
        e = self.ready(prs=[pr(8, NEW, cross=True), pr(9, "other"), merged()])
        self.assertEqual(self.kinds(e), ["set_done"])

    def test_truncated_list_of_open_prs_is_not_guessed(self):
        for count, expected in ((100, "set_done"), (101, "needs_human")):
            e = self.ready(prs=[pr(100 + n, "other-%d" % n) for n in range(count)] + [merged()])
            self.assertEqual(self.kinds(e), [expected], count)

    def test_missing_page_info_is_not_read_as_complete(self):
        for info in ({}, None, {"hasNextPage": None}, "absent"):
            with self.subTest(info=info):
                e = self.ready()
                e.gh["open_page_info"] = info
                e.linear.issues["Alpha"].append(issue("EX-2"))
                self.run_tick(e)
                self.assertEqual(e.linear.states_set(), [])
                self.assertIn("noch ein Pull Request offen", e.linear.comments("EX-1")[0])
                self.assertEqual([t["labels"]["studio.issue"] for t in e.hc_now()["terminals"]], ["EX-2"])


class IdempotentAndDry(DoneCase):
    def test_second_tick_does_nothing_more(self):
        e = self.ready()
        self.run_tick(e)
        self.run_tick(e)
        self.assertEqual(e.linear.states_set(), DONE)

    def test_dry_run_only_shows_it(self):
        e = self.ready()
        r = e.run("tick", "--dry-run")
        self.assertEqual([(a["action"], a["pr"]) for a in planned(r.stdout) if a.get("ticket") == "EX-1"],
                         [("set_done", 7)])
        self.assertEqual(e.linear.writes(), [])
        self.assertFalse(os.path.exists(os.path.join(e.state_dir, "bookkeeping.json")))


class Failure(DoneCase):
    def test_failure_is_reported_once_and_retried_every_tick(self):
        e = self.ready(labels=("S",))
        e.linear.mode = "refuse_update"
        r = self.run_tick(e, 3)
        self.assertIn("MENSCH: EX-1: Aktion set_done gescheitert: Status Done an EX-1 nicht gesetzt", r.stdout)
        self.assertIn("MENSCH: EX-1: Aktion set_done gescheitert", e.log())
        self.assertEqual(e.linear.labels_set(), [("uuid-EX-1", "L-needs-human")])
        self.assertEqual(len(e.linear.comments("EX-1")), 1)
        # Linear zeigt jetzt das Label; der nächste Versuch meldet sich ohne weiteren Kommentar.
        e.linear.issues["Alpha"][0]["labels"]["nodes"].append({"name": "needs-human", "parent": {"name": "slickfab"}})
        self.assertIn("MENSCH: EX-1: Aktion set_done gescheitert", self.run_tick(e, 3).stdout)
        self.assertEqual((len(e.linear.labels_set()), len(e.linear.comments("EX-1"))), (1, 1))
        e.linear.mode = "ok"
        self.assertNotIn("MENSCH", self.run_tick(e).stdout)
        self.assertEqual(e.linear.states_set()[-1:], DONE)
        self.assertEqual(e.linear.issues["Alpha"][0]["state"]["name"], "Done")

    def test_linear_refusing_every_write_still_shows_the_line(self):
        e = self.ready()
        e.linear.mode = "fail_writes"
        self.assertIn("MENSCH: EX-1: Aktion set_done gescheitert: Linear meldet Fehler", self.run_tick(e, 3).stdout)

    def test_missing_done_status_is_an_error_not_a_guess(self):
        for states in ([], [{"id": "S-x", "name": "Shipped", "type": "completed"}],
                       [{"id": "S-x", "name": "Done", "type": "started"}]):
            with self.subTest(states=states):
                e = self.ready()
                e.linear.states = states
                self.assertIn("kein Status Done", self.run_tick(e, 3).stdout)
                self.assertEqual(e.linear.states_set(), [])


    def test_unreadable_issue_is_an_error(self):
        for gone in ({"id": None}, {"state": None}):
            with self.subTest(gone=gone):
                e = self.ready()
                e.linear.issue_now = gone
                self.assertIn("Linear-Issue EX-1 nicht lesbar", self.run_tick(e, 3).stdout)
                self.assertEqual(e.linear.states_set(), [])


class SeveralTickets(DoneCase):
    def test_booking_one_ticket_keeps_the_others(self):
        e = self.ready(prs=[merged(7, OLD), merged(8, "ex-2")])
        e.linear.issues["Alpha"].append(issue("EX-2", "In Review", "started"))
        self.run_tick(e)
        both = DONE + [("uuid-EX-2", "S-done")]
        self.assertEqual(e.linear.states_set(), both)
        for i in e.linear.issues["Alpha"]:
            i["state"] = {"name": "In Review", "type": "started"}
        self.run_tick(e)
        self.assertEqual(e.linear.states_set(), both)


class VerifyAfterDone(DoneCase):
    def test_verify_starts_only_after_done_was_set_and_read(self):
        e = self.ready()
        e.linear.issues["Alpha"].append(issue("EX-2", "Done", "completed"))

        def verifiers():
            return [t for t in e.hc_now()["terminals"] if t["labels"].get("studio.role") == "verify"]

        first = self.run_tick(e)
        self.assertEqual(e.linear.states_set(), DONE)
        self.assertNotIn("start_verify", [a["action"] for a in planned(first.stdout)])
        self.assertEqual(verifiers(), [])
        second = self.run_tick(e, write=False)
        [a] = [a for a in planned(second.stdout) if a["action"] == "start_verify"]
        self.assertEqual((a["spec"], a["tickets"]), ("EX-100", ["EX-1", "EX-2"]))
        self.assertEqual(len(verifiers()), 1)
        self.run_tick(e, write=False)
        self.assertEqual(len(verifiers()), 1)

    def test_failed_done_starts_no_verify(self):
        e = self.ready()
        e.linear.mode = "refuse_update"
        for _ in range(2):
            self.assertNotIn("start_verify", self.run_tick(e, 3).stdout)


class Wording(unittest.TestCase):
    def test_contract_skills_and_docs_name_the_exception(self):
        row = ("| `In Review` → `Done` | after the merge: the Linear-GitHub automation; in a public repository the "
               "dispatcher, because the pull request names no ticket there (without the dispatcher: the human) |")
        for path in ("tracker/linear.md", "skills/implement/SKILL.md", "skills/tickets/SKILL.md"):
            with open(os.path.join(REPO_ROOT, path), encoding="utf-8") as f:
                self.assertIn(row, f.read(), path)
        with open(os.path.join(REPO_ROOT, "docs", "autopilot.md"), encoding="utf-8") as f:
            self.assertIn("The dispatcher never sets `Done` itself, with one exception: in a public repository", f.read())


class DecideContract(unittest.TestCase):
    def test_settled_alone_is_no_merge(self):
        for is_merged, expected in ((True, ["set_done"]), (False, [])):
            t = {"id": "EX-1", "project": "p", "assignee": "b", "status": "In Review", "labels": ["S"], "files": [],
                 "blockers": [], "rework_rounds": 0, "spec": None,
                 "pr": {"number": 7, "merged": is_merged, "merged_settled": True}}
            acts = decide({"assignee": "b", "projects": {"p": {"enabled": True, "private": False}}, "tickets": [t],
                           "terminals": []})
            self.assertEqual([a["action"] for a in acts], expected)

    def test_wrong_types_go_to_the_human(self):
        for field, value in (("pr_open", "ja"), ("done_pr", "7")):
            t = {"id": "EX-1", "project": "p", "assignee": "b", "status": "In Review", "labels": ["S"], "files": [],
                 "blockers": [], "rework_rounds": 0, "spec": None, "pr": None, field: value}
            [a] = decide({"assignee": "b", "projects": {"p": {"enabled": True}}, "tickets": [t], "terminals": []})
            self.assertEqual(a["action"], "needs_human", field)
            self.assertIn(field, json.dumps(a))


if __name__ == "__main__":
    unittest.main()
