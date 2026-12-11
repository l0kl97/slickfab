"""Kosten je Rolle und Ticket, Kostendeckel je Projekt (decide und tick).

decide() bekommt die gebuchten Kosten je Ticket (`costs`: Terminal -> USD oder None für
„Kosten unbekannt“) und den Deckel des Projekts (`max_cost_per_ticket`: Größe -> USD).
Der tick liest die Kosten aus der Statuszeilen-Datei des Rollen-Terminals und bucht sie in
der Buchführung. Form: docs/features/slickfab-dispatch.md.
"""
import json
import os
import unittest

from dispatch_fakes import Env, issue, marker, planned, pr, repo_data, term
from test_dispatch import BOT, decide, kinds, project, state, terminal, ticket
from test_dispatch import pr as state_pr

B = 1700000000000


def in_review(id="EX-1", labels=("M",), **kw):
    """Umsetzer fertig, PR offen: ohne Deckel plant decide() den Reviewer."""
    return ticket(id, status="In Progress", labels=list(labels), pr=state_pr(), **kw)


def done_impl(id="t1", issue="EX-1"):
    return terminal(id, issue, status="done", report="Bericht.\n\nSLICKFAB-STATUS: DONE")


class Characterize(unittest.TestCase):
    """Verhalten vor dem Kostendeckel, das gleich bleiben muss (AK 3)."""

    def test_without_cap_finished_implementer_gets_reviewer(self):
        acts = decide(state([in_review()], [done_impl()]))
        self.assertEqual(kinds(acts), ["start_reviewer"])

    def test_without_cap_todo_ticket_starts(self):
        acts = decide(state([ticket("EX-1")]))
        self.assertEqual(kinds(acts), ["start_implementer"])


def cost_env(test, labels=("M",), cap=None, statusline=None, status="done"):
    """Ein Ticket mit fertigem Umsetzer und offenem PR; optional Deckel und Statuszeilen-Datei."""
    e = Env(test)
    e.linear.issues["Alpha"] = [issue("EX-3", "In Progress", "started", labels=labels, files=["a3.py"],
                                      comments=[(marker("DONE"), B + 2)])]
    head = e.make_pr_head(3)
    e.gh["repos"]["o/alpha"] = repo_data(prs=[pr(3, "ex-3", head=head)])
    e.hc["terminals"] = [term("t1", "EX-3", status=status, seq=B + 1, cwd=e.repo)]
    if cap is not None:
        e.config["projects"]["alpha"]["max_cost_per_ticket"] = cap
    if statusline is not None:
        folder = os.path.join(e.tmp, ".config", "studio-board", "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "t1.json"), "w", encoding="utf-8") as f:
            f.write(statusline if isinstance(statusline, str) else json.dumps(statusline))
    return e


def book_of(e):
    with open(os.path.join(e.state_dir, "bookkeeping.json"), encoding="utf-8") as f:
        return json.load(f)["alpha"]


class CharacterizeTick(unittest.TestCase):
    def test_finished_implementer_gets_reviewer_planned(self):
        e = cost_env(self)
        r = e.run("tick", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([a["action"] for a in planned(r.stdout) if a.get("ticket") == "EX-3"],
                         ["start_reviewer"])

    def test_bookkeeping_holds_no_costs(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("costs", book_of(e))


if __name__ == "__main__":
    unittest.main()
