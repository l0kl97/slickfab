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
from slickfab_dispatch import cost_text  # noqa: E402  (Pfad setzt test_dispatch)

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


CAP = {"S": 5, "M": 15, "L": 15}


def capped(**kw):
    return {"slickfab": project(max_cost_per_ticket=dict(CAP, **kw))}


def reasons(acts):
    return [a["reason"] for a in acts if a["action"] == "needs_human"]


class CostCap(unittest.TestCase):
    """AK 2: über dem Deckel keine neue Rolle, sondern needs_human mit Begründung."""

    def test_over_cap_gets_needs_human_instead_of_reviewer(self):
        acts = decide(state([in_review(costs={"t1": 16.0})], [done_impl()], projects=capped()))
        self.assertEqual(kinds(acts), ["needs_human"])
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 16.00 USD über 15.00 USD (Größe M)"])

    def test_costs_of_all_roles_add_up(self):
        t = in_review(costs={"t0": 9.5, "t1": 5.75})
        acts = decide(state([t], [done_impl()], projects=capped()))
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 15.25 USD über 15.00 USD (Größe M)"])

    def test_exactly_at_cap_still_runs(self):
        acts = decide(state([in_review(costs={"t1": 15.0})], [done_impl()], projects=capped()))
        self.assertEqual(kinds(acts), ["start_reviewer"])

    def test_cap_follows_the_size(self):
        t = in_review(labels=("S",), costs={"t1": 5.01})
        acts = decide(state([t], [done_impl()], projects=capped()))
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 5.01 USD über 5.00 USD (Größe S)"])

    def test_todo_ticket_over_cap_does_not_start(self):
        acts = decide(state([ticket("EX-1", costs={"t1": 6.0})], projects=capped()))
        self.assertEqual(kinds(acts), ["needs_human"])

    def test_rework_over_cap_goes_to_human(self):
        t = in_review(costs={"t1": 20.0}, rework_rounds=1)
        rev = terminal("t2", "EX-1", "reviewer", status="done", seq=2,
                       report="Bericht.\n\nSLICKFAB-VERDICT: REWORK\nSLICKFAB-STATUS: DONE")
        acts = decide(state([t], [done_impl(), rev], projects=capped()))
        self.assertEqual(kinds(acts), ["needs_human"])

    def test_merge_verdict_over_cap_goes_to_human_not_ready(self):
        merge = "Bericht.\n\nSLICKFAB-RISK: HIGH\nSLICKFAB-VERDICT: MERGE\nSLICKFAB-STATUS: DONE"
        rev = terminal("t2", "EX-1", "reviewer", status="done", seq=2, report=merge)
        t = ticket("EX-1", status="In Review", labels=["M"], pr=state_pr(), costs={"t1": 10.0, "t2": 6.0})
        acts = decide(state([t], [done_impl(), rev], projects=capped()))
        self.assertEqual(kinds(acts), ["needs_human"])
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 16.00 USD über 15.00 USD (Größe M)"])

    def test_ready_ticket_over_cap_waits_for_the_human_until_a_comment_would_start_a_role(self):
        p = dict(state_pr(), comments=[{"author": "lokl97", "at": 5, "url": "u#c1", "body": "Bitte anders."}])
        merge = "Bericht.\n\nSLICKFAB-RISK: LOW\nSLICKFAB-VERDICT: MERGE\nSLICKFAB-STATUS: DONE"
        terms = [done_impl(), terminal("t2", "EX-1", "reviewer", status="done", seq=2, report=merge)]
        projects = {"slickfab": project(max_cost_per_ticket=CAP, comment_authors=["lokl97"])}
        quiet = ticket("EX-1", status="In Review", labels=["M", "slickfab:ready"], pr=state_pr(),
                       costs={"t1": 20.0})
        self.assertEqual(decide(state([quiet], terms, projects=projects)), [])
        asked = dict(quiet, pr=p)
        acts = decide(state([asked], terms, projects=projects))
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 20.00 USD über 15.00 USD (Größe M)"])
        self.assertEqual(kinds(acts), ["needs_human"])

    def test_ticket_already_with_human_gets_no_second_note(self):
        t = in_review(labels=("M", "slickfab:needs-human"), costs={"t1": 99.0})
        self.assertEqual(decide(state([t], [done_impl()], projects=capped())), [])


class UnknownCost(unittest.TestCase):
    """AK 4: eine fehlende Kostenangabe gilt nicht als 0, sondern als „Kosten unbekannt“."""

    def test_text_shows_unknown_and_never_zero(self):
        self.assertEqual(cost_text({"t1": 3.2}), "3.20 USD")
        self.assertEqual(cost_text({"t1": 1.0, "t2": 2.255}), "3.25 USD")
        self.assertEqual(cost_text({}), "0.00 USD")
        self.assertEqual(cost_text({"t1": None}), "Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)")
        self.assertEqual(cost_text({"t1": 3.2, "t2": None, "t3": None}),
                         "Kosten unbekannt (bekannt: 3.20 USD, Läufe ohne Angabe: 2)")

    def test_unknown_cost_under_cap_stops_instead_of_counting_zero(self):
        acts = decide(state([in_review(costs={"t0": 2.0, "t1": None})], [done_impl()], projects=capped()))
        self.assertEqual(kinds(acts), ["needs_human"])
        self.assertEqual(reasons(acts), ["Kosten unbekannt (bekannt: 2.00 USD, Läufe ohne Angabe: 1); "
                                         "Kostendeckel 15.00 USD (Größe M) nicht prüfbar"])

    def test_known_part_already_over_cap_says_so(self):
        acts = decide(state([in_review(costs={"t0": 16.0, "t1": None})], [done_impl()], projects=capped()))
        self.assertEqual(reasons(acts), ["Kostendeckel überschritten: 16.00 USD über 15.00 USD (Größe M)"])


class Unreadable(unittest.TestCase):
    """Fehlerfälle: falsche Typen werden needs_human mit Grund, nie geraten."""

    def test_bad_costs_make_the_ticket_unreadable(self):
        for costs in ([1.0], {"t1": "3"}, {"t1": -1.0}, {"t1": True}, {"t1": float("nan")},
                      {"t1": float("inf")}, {1: 2.0}):
            with self.subTest(costs=costs):
                acts = decide(state([in_review(costs=costs)], [done_impl()], projects=capped()))
                self.assertEqual(reasons(acts), ["Ticket unlesbar: costs ist kein Objekt aus Terminal -> USD "
                                                 "(Zahl ab 0) oder None"])

    def test_bad_cap_stops_only_its_project(self):
        for cap in (5, {"XL": 5}, {"S": 0}, {"S": -1}, {"S": "5"}, {"S": True}, {"S": None},
                    {"S": float("nan")}, [5]):
            with self.subTest(cap=cap):
                acts = decide(state([in_review()], [done_impl()],
                                    projects={"slickfab": project(max_cost_per_ticket=cap)}))
                self.assertEqual(acts, [{"action": "needs_human", "ticket": None, "project": "slickfab",
                                         "reason": "Zustand unlesbar: max_cost_per_ticket ist kein Objekt aus "
                                                   "Größe (S, M, L) -> USD über 0"}])

    def test_costs_on_ticket_without_cap_are_still_checked(self):
        acts = decide(state([in_review(costs={"t1": "viel"})], [done_impl()]))
        self.assertEqual(kinds(acts), ["needs_human"])


class NoCap(unittest.TestCase):
    """AK 3: ohne gesetzten Deckel ändert sich nichts, auch bei hohen oder unbekannten Kosten."""

    def test_without_cap_high_and_unknown_costs_change_nothing(self):
        for costs in ({"t1": 1000.0}, {"t1": None}, {"t0": 3.0, "t1": None}):
            for projects in (None, {"slickfab": project(max_cost_per_ticket={})},
                             {"slickfab": project(max_cost_per_ticket={"S": 1})}):
                with self.subTest(costs=costs, projects=projects):
                    acts = decide(state([in_review(costs=costs)], [done_impl()], projects=projects))
                    self.assertEqual(kinds(acts), ["start_reviewer"])

    def test_without_cap_todo_with_costs_still_starts(self):
        acts = decide(state([ticket("EX-1", costs={"t1": 1000.0})]))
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


def ex3(r):
    return [(a["action"], a.get("reason")) for a in planned(r.stdout) if a.get("ticket") == "EX-3"]


OVER = "Kostendeckel überschritten: %s USD über 15.00 USD (Größe M)"
UNKNOWN = "Kosten unbekannt (bekannt: %s USD, Läufe ohne Angabe: 1); Kostendeckel 15.00 USD (Größe M) nicht prüfbar"


def booked(e, costs):
    os.makedirs(e.state_dir, exist_ok=True)
    with open(os.path.join(e.state_dir, "bookkeeping.json"), "w") as f:
        json.dump({"alpha": {"retro_at": 0, "costs": costs}}, f)


class TickCosts(unittest.TestCase):
    """Der tick liest die Kosten aus der Statuszeilen-Datei des Terminals und bucht sie je Ticket."""

    def test_cost_from_statusline_over_cap_stops_the_ticket(self):
        e = cost_env(self, cap=CAP, statusline={"cost": {"total_cost_usd": 16.5}})
        r = e.run("tick", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(ex3(r), [("needs_human", OVER % "16.50")])

    def test_cost_is_booked_before_any_action_and_logged(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 1.5}})
        self.assertIn("Kosten EX-3: t1 (implementer) 1.50 USD; Ticket: 1.50 USD", e.log())

    def test_booked_cost_of_a_vanished_terminal_still_counts(self):
        e = cost_env(self, cap=CAP, statusline={"cost": {"total_cost_usd": 1.5}})
        booked(e, {"EX-3": {"t0": 14.0}})
        r = e.run("tick", "--dry-run")
        self.assertEqual(ex3(r), [("needs_human", OVER % "15.50")])

    def test_booked_cost_stays_when_the_file_is_gone(self):
        e = cost_env(self, cap=CAP)
        booked(e, {"EX-3": {"t1": 1.5}})
        r = e.run("tick", "--dry-run")
        self.assertEqual([a for a, _ in ex3(r)], ["start_reviewer"])

    def test_finished_terminal_without_readable_cost_is_unknown_not_zero(self):
        for content in (None, "kaputt{", {"cost": {}}, {"cost": {"total_cost_usd": "1"}},
                        {"cost": {"total_cost_usd": -1}}, {"cost": {"total_cost_usd": True}}, [1]):
            with self.subTest(content=content):
                e = cost_env(self, cap=CAP, statusline=content)
                r = e.run("tick")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": None}})
                self.assertIn("Kosten EX-3: t1 (implementer) Kosten unbekannt (keine lesbare Statuszeilen-Datei); "
                              "Ticket: Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)", e.log())
                self.assertIn(("uuid-EX-3", "L-needs-human"), e.linear.labels_set())
                self.assertIn(UNKNOWN % "0.00", e.linear.comments("EX-3")[-1])

    def _assert_unknown_booked(self, e):
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e).get("costs"), {"EX-3": {"t1": None}})
        self.assertIn("Kosten EX-3: t1 (implementer) Kosten unbekannt (keine lesbare Statuszeilen-Datei); "
                      "Ticket: Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)", e.log())

    def test_dead_terminal_without_readable_cost_is_unknown_not_zero(self):
        e = cost_env(self, cap=CAP)
        e.hc["terminals"][0].update(state="finished", status=None)   # Prozess weg: term_status "dead"
        self._assert_unknown_booked(e)

    def test_idle_terminal_without_readable_cost_is_unknown_not_zero(self):
        e = cost_env(self, cap=CAP, status="idle")
        self._assert_unknown_booked(e)

    def test_smaller_read_value_never_lowers_a_booked_cost(self):
        e = cost_env(self, cap=CAP, statusline={"cost": {"total_cost_usd": 1.0}})
        booked(e, {"EX-3": {"t1": 16.0}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 16.0}})
        self.assertNotIn("Kosten EX-3: t1", e.log())
        self.assertIn(OVER % "16.00", e.linear.comments("EX-3")[-1])

    def test_larger_read_value_replaces_a_booked_cost(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 2.5}})
        booked(e, {"EX-3": {"t1": 1.0}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 2.5}})
        self.assertIn("Kosten EX-3: t1 (implementer) 2.50 USD; Ticket: 2.50 USD", e.log())

    def test_readable_value_replaces_a_booked_unknown(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 2.5}})
        booked(e, {"EX-3": {"t1": None}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 2.5}})

    def test_same_value_again_is_not_booked_or_logged_again(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
        booked(e, {"EX-3": {"t1": 1.5}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 1.5}})
        self.assertNotIn("Kosten EX-3: t1", e.log())

    def test_booked_value_of_wrong_type_is_replaced_not_compared(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 2.5}})
        booked(e, {"EX-3": {"t1": "x"}})
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"t1": 2.5}})

    def test_working_terminal_without_file_is_not_booked_yet(self):
        e = cost_env(self, cap=CAP, status="working")
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("costs", book_of(e))
        self.assertEqual(ex3(r), [])

    def test_foreign_terminals_are_not_booked(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
        e.hc["terminals"][0]["labels"].pop("slickfab.dispatch")
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("costs", book_of(e))

    def test_terminal_address_never_becomes_a_path(self):
        e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
        e.hc["terminals"][0]["address"] = "x/../t1"   # würde ohne Prüfung genau t1.json treffen
        os.makedirs(os.path.join(e.tmp, ".config", "studio-board", "sessions", "x"))
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(book_of(e)["costs"], {"EX-3": {"x/../t1": None}})

    def test_broken_cost_bookkeeping_ends_the_tick_before_any_action(self):
        for costs in ([1], {"EX-3": 2.0}):
            with self.subTest(costs=costs):
                e = cost_env(self, statusline={"cost": {"total_cost_usd": 1.5}})
                booked(e, costs)
                r = e.run("tick")
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn("Buchführung unlesbar: costs ist kein Objekt aus Ticket -> {Terminal: USD}", e.log())
                self.assertEqual(e.linear.writes(), [])

    def test_invalid_cap_in_factory_config_is_refused(self):
        e = cost_env(self, cap={"S": 0})
        r = e.run("tick", "--dry-run")
        self.assertEqual(r.returncode, 2)
        self.assertIn("projects.alpha.max_cost_per_ticket ist kein Objekt aus Größe (S, M, L) -> USD über 0",
                      e.log() + r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
