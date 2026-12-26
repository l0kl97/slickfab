"""Erst maskieren, dann kürzen: Kein Stück des Linear-Schlüssels in Log, stdout, stderr oder Kommentar.

Wer vor dem Maskieren kürzt, lässt einen angeschnittenen Schlüssel stehen, den keine Maskierung mehr
findet. Jede Stelle, die fremden Text kürzt, bekommt hier einen Schlüssel genau über ihre Grenze und
wird am ganzen Wortlaut geprüft (tests/dispatch_fakes.py spielt Linear, Herdr und GitHub).
"""
import contextlib
import importlib.util
import io
import os
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock

from dispatch_fakes import KEY, SCRIPT, Env, issue, term


def dots(n):
    return "." * n


# Meldung von Linear -> was nach Maskieren und Kürzen auf 200 Zeichen davon stehen darf
ECHOES = (
    ("Schlüssel endet an der Grenze", dots(200 - len(KEY)) + "{auth} ungültig",
     dots(200 - len(KEY)) + "*** ungültig"),
    ("halb vor der Grenze", dots(184) + "{auth} ungültig", dots(184) + "*** ungültig"),
    ("fünf Zeichen vor der Grenze", dots(195) + "{auth} ungültig", dots(195) + "*** u"),
    ("ein Zeichen vor der Grenze", dots(199) + "{auth} ungültig", dots(199) + "*"),
    ("zweimal, der zweite über der Grenze", dots(170) + "{auth} {auth}", dots(170) + "*** ***"),
)

# Fehlerausgabe eines Befehls, deren letzte n Zeichen mitten im Schlüssel beginnen (10 Zeichen davon)
def noisy(n):
    return "a" * 10 + KEY + "b" * (n - 10)


def masked(n):
    return "a" * 7 + "***" + "b" * (n - 10)


class LinearErrors(unittest.TestCase):
    """tick und status: Linear spiegelt den Schlüssel über die 200-Zeichen-Grenze."""

    def check(self, command, lead, code):
        for name, message, shown in ECHOES:
            with self.subTest(name):
                e = Env(self)
                e.linear.issues["Alpha"] = [issue("EX-1")]
                e.linear.mode, e.linear.echo_message = "echo_at", message
                r = e.run(command)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(e.linear.requests[0]["auth"], KEY)
                self.assertTrue(r.stderr.rstrip("\n").endswith(lead + "Linear meldet Fehler: " + shown), r.stderr)
                for text in (r.stdout, r.stderr, e.log()):
                    self.assertNotIn(KEY[:5], text)
                if command == "tick":
                    self.assertTrue(e.log().rstrip("\n").endswith("Linear meldet Fehler: " + shown), e.log())

    def test_tick_masks_before_it_cuts(self):
        self.check("tick", "keine Aktion ausgeführt: ", 1)

    def test_status_masks_before_it_cuts(self):
        self.check("status", "nichts angezeigt: ", 1)


class MarkerLine(unittest.TestCase):
    """Ein kaputter Marker wird auf 80 Zeichen gekürzt in Grund, Plan, Log und Ticket-Kommentar zitiert."""

    def test_key_across_the_80_character_cut_is_masked(self):
        e = Env(self)
        line = "SLICKFAB-STATUS: " + dots(50) + KEY
        e.linear.issues["Alpha"] = [issue("EX-1", "In Progress", "started", comments=((line, 2000),))]
        e.hc["terminals"] = [term("t1", "EX-1", seq=1000, cwd=e.repo)]
        r = e.run("tick")
        self.assertEqual(r.returncode, 0, r.stderr)
        reason = "unbekannter oder fehlender Marker in der letzten Zeile: 'SLICKFAB-STATUS: " + dots(50) + "***'"
        self.assertIn(reason, r.stdout)
        self.assertEqual(e.linear.comments("EX-1"), ["slickfab-dispatch: `slickfab:needs-human` — " + reason])
        for text in [r.stdout, r.stderr, e.log()] + e.linear.comments():
            self.assertNotIn(KEY[:5], text)


class CommandOutput(unittest.TestCase):
    """Ausgaben von git, hc und den Helfern: Sie werden vom Ende her gekürzt."""

    def setUp(self):
        self.e = Env(self)
        self.e.write_state()
        loader = SourceFileLoader("slickfab_dispatch_mask", SCRIPT)
        self.mod = mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(mod)
        env = mock.patch.dict(os.environ, self.e.env())
        env.start()
        self.addCleanup(env.stop)
        self.cfg = mod.load_config(self.e.config_path)
        self.cfg["_key"] = mod.read_key(self.cfg)
        self.lines = []
        self.ctx = mod.Ctx(self.cfg, self.lines.append, {}, [])
        self.p = self.cfg["projects"]["alpha"]

    def patch(self, name, *results):
        patcher = mock.patch.object(self.mod, name, side_effect=list(results))
        patcher.start()
        self.addCleanup(patcher.stop)

    def raised(self, fn, *args):
        with self.assertRaises(self.mod.ActionError) as c:
            fn(*args)
        return str(c.exception)

    def test_failed_command(self):
        for out, err in (("", noisy(300)), (noisy(300), "")):
            self.patch("call", (1, out, err))
            self.assertEqual(self.raised(self.mod.call_ok, ["x"], 1, "x"), "x endete mit 1: " + masked(300))

    def test_worktree_add(self):
        self.patch("worktree", (1, "", noisy(300)))
        self.assertEqual(self.raised(self.mod.worktree_add, self.ctx, self.p, "n", "EX-1"),
                         "slickfab-worktree add n endete mit 1: " + masked(300))

    def test_worktree_rm(self):
        os.makedirs(self.mod.wt_path(self.ctx, self.p, "n"))
        self.patch("worktree", (1, "", noisy(200)))
        self.assertFalse(self.mod.worktree_rm(self.ctx, self.p, "n"))
        self.assertEqual(self.lines, ["Worktree n nicht entfernt: " + masked(200)])

    def test_slickfab_run(self):
        self.patch("call", (1, "", noisy(300)))
        self.assertEqual(self.raised(self.mod.start_role, self.ctx, self.p, "implementer", "EX-1", "/x", "t", "EX-1"),
                         "slickfab-run implementer endete mit 1: " + masked(300))

    def test_review_worktree(self):
        self.patch("worktree", (1, "", noisy(300)))
        a = {"project": "alpha", "ticket": "EX-1", "pr": 7}
        self.assertEqual(self.raised(self.mod.do_start_reviewer, self.ctx, a),
                         "slickfab-worktree review 7 endete mit 1: " + masked(300))

    def test_post_merge_add(self):
        self.patch("worktree", (1, "", noisy(300)))
        self.assertEqual(self.raised(self.mod.do_post_merge_check, self.ctx, {"project": "alpha", "sha": "abcdef012"}),
                         "Post-Merge-Prüfung ohne Ergebnis: slickfab-worktree add check-abcdef0 endete mit 1: "
                         + masked(300))

    def test_post_merge_rm(self):
        os.makedirs(self.cfg["state_dir"], exist_ok=True)
        self.patch("worktree", (0, self.e.repo + "\n", ""), (1, "", noisy(200)))
        self.patch("call_ok", "abcdef012\n")
        with contextlib.redirect_stderr(io.StringIO()):
            self.mod.do_post_merge_check(self.ctx, {"project": "alpha", "sha": "abcdef012"})
        self.assertIn("Prüf-Worktree check-abcdef0 nicht entfernt: " + masked(200), self.lines)

    def lane(self, code, out, err):
        self.patch("call", (code, out, err))
        return self.mod.lane_note(self.ctx, self.p, {"ticket": "EX-1", "pr": 7, "labels": ["lane:fast"]})

    def test_lane_failure(self):
        note = self.lane(2, "", noisy(300))
        self.assertIn("(slickfab-lane endete mit 2: %s)" % masked(300), note)
        self.assertNotIn(KEY[-10:], note + " ".join(self.lines))

    def test_lane_line_is_cut_at_the_front_limit(self):
        # Grenze: 1000 Zeichen samt " [gekürzt]", also 990 aus der Zeile
        note = self.lane(0, "passt (" + dots(978) + KEY + dots(40), "")
        self.assertEqual(note, " Bahn-Messung: passt (" + dots(978) + "***.. [gekürzt]")
        self.assertNotIn(KEY[:5], " ".join(self.lines))


if __name__ == "__main__":
    unittest.main()
