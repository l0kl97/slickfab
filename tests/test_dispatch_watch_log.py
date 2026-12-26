"""`slickfab-dispatch watch`: eigene Meldungen von watch landen auch in dispatch.log.

Als Dienst (launchd) geht stderr nach /dev/null. Damit ein Betreiber sieht, dass ein tick
unerwartet abbrach, dass `hc events` fehlt oder endete oder dass watch selbst abstürzte, schreibt
watch diese Zeilen zusätzlich in dieselbe dispatch.log wie die ticks; stderr bleibt.
Form: docs/features/slickfab-dispatch.md, docs/autopilot.md.
"""
import contextlib
import importlib.util
import io
import os
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock

from dispatch_fakes import KEY, SCRIPT, Env, issue
from test_dispatch_tick import run_watch

UNEXPECTED = "tick mit unerwartetem Fehler beendet: RuntimeError: kaputt"
CRASHED = "watch abgestürzt: OSError: select kaputt"


def load():
    loader = SourceFileLoader("slickfab_dispatch_watch_log", SCRIPT)
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(mod)
    return mod


def stop_after(n):
    """Ersatz für _wait: kehrt n-mal zurück, dann beendet es watch wie SIGTERM."""
    calls = []

    def wait(events, interval, log):
        calls.append(1)
        if len(calls) > n:
            raise SystemExit(0)
        return None
    return wait


class WatchLog(unittest.TestCase):

    def watch(self, e, tick, wait, config=None):
        """watch im selben Prozess, mit nachgestelltem tick und _wait. Gibt (stderr, Ausnahme) zurück."""
        e.write_state()
        mod = load()
        err, raised = io.StringIO(), None
        with mock.patch.dict(os.environ, e.env()), contextlib.redirect_stderr(err), \
                mock.patch.object(mod, "tick", side_effect=tick), \
                mock.patch.object(mod, "_wait", side_effect=wait), \
                mock.patch.object(mod.signal, "signal"):
            try:
                mod.watch({"config": config or e.config_path, "dry": False, "interval": 0.01})
            except BaseException as x:   # SystemExit und Absturz gleichermaßen festhalten
                raised = x
        return err.getvalue(), raised

    def test_unexpected_tick_error_goes_to_log_and_stderr(self):
        e = Env(self)
        err, raised = self.watch(e, RuntimeError("kaputt"), stop_after(1))
        self.assertIsInstance(raised, SystemExit)
        self.assertIn(UNEXPECTED, e.log())
        self.assertIn(UNEXPECTED, err)

    def test_key_in_an_unexpected_error_is_masked_in_the_log(self):
        e = Env(self)
        err, _ = self.watch(e, RuntimeError("kaputt " + KEY), stop_after(1))
        self.assertIn("RuntimeError: kaputt ***", e.log())
        for text in (e.log(), err):
            self.assertNotIn(KEY, text)

    def test_crash_of_watch_itself_leaves_a_line_and_still_raises(self):
        e = Env(self)
        err, raised = self.watch(e, lambda *a: 0, OSError("select kaputt"))
        self.assertIsInstance(raised, OSError)
        self.assertIn(CRASHED, e.log())
        self.assertIn(CRASHED, err)

    def test_normal_stop_is_no_crash(self):
        e = Env(self)
        _, raised = self.watch(e, lambda *a: 0, stop_after(0))
        self.assertIsInstance(raised, SystemExit)
        self.assertNotIn("abgestürzt", e.log())

    def test_unreadable_config_keeps_the_message_on_stderr_and_watch_running(self):
        # Ohne Konfiguration gibt es keinen state_dir: die Zeile bleibt auf stderr, watch läuft weiter
        e = Env(self)
        missing = os.path.join(e.tmp, "fehlt.json")
        err, raised = self.watch(e, RuntimeError("kaputt"), stop_after(2), config=missing)
        self.assertIsInstance(raised, SystemExit)
        self.assertEqual(err.count(UNEXPECTED), 3)
        self.assertEqual(e.log(), "")

    def test_config_that_breaks_while_running_resets_the_log_path_until_it_is_readable_again(self):
        e = Env(self)
        ticks = []

        def tick(*a):   # Durchlauf 1 lesbar, 2 kaputt, 3 wieder lesbar
            ticks.append(1)
            if len(ticks) == 2:
                e.write_state()
            else:
                with open(e.config_path, "w", encoding="utf-8") as f:
                    f.write("{kaputt")
            raise RuntimeError("Durchlauf %d" % len(ticks))
        err, raised = self.watch(e, tick, stop_after(2))
        self.assertIsInstance(raised, SystemExit)
        line = "tick mit unerwartetem Fehler beendet: RuntimeError: Durchlauf %d"
        self.assertEqual([line % n in err for n in (1, 2, 3)], [True, True, True])
        self.assertEqual([line % n in e.log() for n in (1, 2, 3)], [True, False, True])

    def test_unreadable_key_still_logs(self):
        e = Env(self)
        os.remove(e.key_file)
        self.watch(e, RuntimeError("kaputt"), stop_after(1))
        self.assertIn(UNEXPECTED, e.log())

    def test_hc_events_not_startable_goes_to_log(self):
        e = Env(self)
        e.write_state()
        mod = load()
        ticks = []

        def tick(*a):
            ticks.append(1)
            if len(ticks) > 1:
                raise SystemExit(0)
            return 0
        with mock.patch.dict(os.environ, e.env()), contextlib.redirect_stderr(io.StringIO()) as err, \
                mock.patch.object(mod, "tick", side_effect=tick), \
                mock.patch.object(mod.subprocess, "Popen", side_effect=OSError("hc fehlt")), \
                mock.patch.object(mod.signal, "signal"), self.assertRaises(SystemExit):
            mod.watch({"config": e.config_path, "dry": False, "interval": 0.01})
        line = "hc events nicht startbar (hc fehlt); nur Ersatz-tick"
        self.assertIn(line, e.log())
        self.assertIn(line, err.getvalue())

    def test_hc_events_ended_goes_to_log(self):
        e = Env(self)
        e.linear.issues["Alpha"] = [issue("EX-1", files=["EX-1.py"])]
        e.hc["events"], e.hc["events_sleep"] = 0, 0   # hc events endet sofort
        line = "hc events beendet; bis zum Ersatz-tick ohne Ereignisse"
        times, err, code = run_watch(self, e, 1, interval=60, limit=30, needle=line)
        self.assertEqual(code, 0, err)
        self.assertGreaterEqual(len(times), 1, "Zeile fehlt in dispatch.log")
        self.assertIn(line, err)


if __name__ == "__main__":
    unittest.main()
