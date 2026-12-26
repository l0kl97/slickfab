"""`slickfab-dispatch status`: ein Bildschirm je freigeschaltetem Projekt.

Zeigt laufende Rollen (Ticket, Laufzeit, Kosten des Tickets), hängende Rollen (Berechtigungsabfrage,
Agent weg ohne Bericht), Tickets mit `slickfab:needs-human` und `slickfab:rework`, die Kosten je
offenem Ticket und die letzte gescheiterte Aktion aus `dispatch.log`. Liest nur: keine Lockdatei,
keine Buchführung, kein Log, keine Aktion. Linear, Herdr und GitHub sind nachgestellt
(tests/dispatch_fakes.py). Form: docs/features/slickfab-dispatch.md.
"""
import fcntl
import json
import os
import time
import unittest

from dispatch_fakes import Env, issue, marker, term

B = 1700000000000
MIN = 60 * 1000
UNKNOWN_1 = "Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)"


def files(folder):
    out = {}
    for n in os.listdir(folder):
        with open(os.path.join(folder, n), "rb") as f:
            out[n] = f.read()
    return out


def now_ms():
    return int(time.time() * 1000)


def statusline(e, addr, usd):
    folder = os.path.join(e.tmp, ".config", "studio-board", "sessions")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, addr + ".json"), "w", encoding="utf-8") as f:
        json.dump({"cost": {"total_cost_usd": usd}}, f)


def booked(e, costs):
    os.makedirs(e.state_dir, exist_ok=True)
    with open(os.path.join(e.state_dir, "bookkeeping.json"), "w", encoding="utf-8") as f:
        json.dump({"alpha": {"retro_at": 0, "costs": costs}}, f)


def write_log(e, *lines):
    os.makedirs(e.state_dir, exist_ok=True)
    with open(os.path.join(e.state_dir, "dispatch.log"), "w", encoding="utf-8") as f:
        f.write("".join(l + "\n" for l in lines))


def failed(when, action, why, project="alpha", ticket=None):
    a = {"action": action, "project": project}
    if ticket:
        a["ticket"] = ticket
    return "%s gescheitert: %s: %s" % (when, json.dumps(a, ensure_ascii=False, sort_keys=True), why)


def started(t, ms_ago):
    """Terminal, das vor `ms_ago` Millisekunden gestartet wurde (Laufzeit)."""
    t["created_ms"] = now_ms() - ms_ago
    return t


def plain_env(test):
    e = Env(test)
    e.linear.issues["Alpha"] = []
    return e


def busy_env(test):
    """Laufend, hängend, blockiert, rework, fertig und fremd: jede Zeile des Bildschirms einmal."""
    e = Env(test)
    e.linear.issues["Alpha"] = [
        issue("EX-1", "In Progress", "started", labels=("M",)),
        issue("EX-2", "In Progress", "started"),
        issue("EX-3", "In Review", "started", labels=("M", "slickfab:needs-human")),
        issue("EX-4", "In Progress", "started", labels=("S", "slickfab:rework")),
        issue("EX-5", "In Progress", "started"),
        issue("EX-6", "Done", "completed", labels=("S", "slickfab:needs-human")),
        issue("EX-7", "Todo", "unstarted"),
        issue("EX-12", "Todo", "unstarted", labels=("S", "slickfab:needs-human")),
    ]
    e.hc["terminals"] = [
        started(term("t1", "EX-1", status="working", seq=B + 1, cwd=e.repo), 90 * MIN + 20000),
        started(term("t2", "EX-2", status="blocked", seq=B + 2, cwd=e.repo), 5 * MIN + 20000),
        term("t5", "EX-5", seq=B + 5, live=False, cwd=e.repo),
        term("t7", "EX-7", status="working", seq=B + 7, dispatch=False, cwd=e.repo),   # fremdes Terminal
    ]
    statusline(e, "t1", 1.5)
    booked(e, {"EX-2": {"t0": None}, "EX-3": {"t9": 2.0}, "EX-6": {"t8": 4.0}})
    write_log(e,
              failed("2026-12-11 16:00:00", "start_reviewer", "Terminal nicht gestartet", ticket="EX-8"),
              failed("2026-12-11 17:00:00", "label", "Linear: keine Rechte", ticket="EX-9"),
              failed("2026-12-11 18:00:00", "merge", "anderes Projekt", project="other", ticket="EX-10"),
              "2026-12-11 18:30:00 tick fertig: 0 von 0 Aktion(en) gescheitert")
    return e


SCREEN = """\
Projekt alpha
  Laufend:
    EX-1 · implementer · t1 · seit 1 h 30 min · 1.50 USD
  Hängt:
    EX-2 · implementer · t2 · wartet auf eine Berechtigung · seit 5 min · %(u)s
    EX-5 · implementer · t5 · Agent-Prozess weg, kein Bericht · %(u)s
  Beim Menschen (needs-human):
    EX-3 · In Review · 2.00 USD
    EX-12 · Todo · noch keine Kosten gebucht
  Nachbesserung (rework):
    EX-4 · In Progress · noch keine Kosten gebucht
  Kosten je offenem Ticket:
    EX-1 · 1.50 USD
    EX-2 · %(u)s
    EX-3 · 2.00 USD
    EX-5 · %(u)s
  Letzte Aktion mit Fehler:
    2026-12-11 17:00:00 · label EX-9 · Linear: keine Rechte
""" % {"u": UNKNOWN_1}


def section(out, title):
    """Die Zeilen eines Abschnitts (ohne Einrückung)."""
    lines = out.splitlines()
    i = lines.index("  %s:" % title)
    rest = []
    for l in lines[i + 1:]:
        if not l.startswith("    "):
            break
        rest.append(l.strip())
    return rest


class Screen(unittest.TestCase):
    """AK 1: laufende, hängende und blockierte Tickets richtig; kein Ticket mit needs-human fehlt."""

    def test_whole_screen(self):
        e = busy_env(self)
        r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, SCREEN)

    def test_every_open_needs_human_ticket_is_shown(self):
        e = busy_env(self)
        out = e.run("status").stdout
        self.assertEqual([l.split(" · ")[0] for l in section(out, "Beim Menschen (needs-human)")],
                         ["EX-3", "EX-12"])
        self.assertNotIn("EX-6", out)   # erledigt: nicht mehr beim Menschen, Kosten nicht mehr offen

    def test_empty_project_says_none_in_every_section(self):
        e = plain_env(self)
        r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "Projekt alpha\n" + "".join(
            "  %s:\n    keine\n" % s for s in ("Laufend", "Hängt", "Beim Menschen (needs-human)",
                                               "Nachbesserung (rework)", "Kosten je offenem Ticket",
                                               "Letzte Aktion mit Fehler")))

    def test_only_enabled_projects(self):
        e = plain_env(self)
        e.linear.issues["Beta"] = [issue("EX-20", labels=("S", "slickfab:needs-human"))]
        out = e.run("status").stdout
        self.assertNotIn("beta", out)
        self.assertNotIn("EX-20", out)
        self.assertNotIn("Beta", [r["variables"].get("project") for r in e.linear.requests])

    def test_two_projects_each_get_their_screen(self):
        e = plain_env(self)
        e.config["projects"]["gamma"] = dict(e.config["projects"]["alpha"], linear_project="Gamma", github="o/beta")
        e.linear.issues["Gamma"] = [issue("EX-30", labels=("S", "slickfab:needs-human"))]
        out = e.run("status").stdout
        self.assertEqual([l for l in out.splitlines() if l.startswith("Projekt")], ["Projekt alpha", "Projekt gamma"])
        self.assertEqual(section(out.split("Projekt gamma")[1], "Beim Menschen (needs-human)"),
                         ["EX-30 · Todo · noch keine Kosten gebucht"])
        self.assertEqual(section(out.split("Projekt gamma")[0], "Beim Menschen (needs-human)"), ["keine"])


class Terminals(unittest.TestCase):
    def one(self, t, issues=None, report=None):
        e = plain_env(self)
        e.linear.issues["Alpha"] = issues or [issue("EX-1", "In Progress", "started",
                                                    comments=[(report, B + 9)] if report else ())]
        e.hc["terminals"] = t if isinstance(t, list) else [t]
        out = e.run("status").stdout
        return section(out, "Laufend"), section(out, "Hängt")

    def test_only_the_youngest_terminal_per_ticket_and_role_counts(self):
        old = term("t0", "EX-1", seq=B + 1, live=False)
        new = started(term("t1", "EX-1", status="working", seq=B + 2), 2 * MIN + 20000)
        running, hanging = self.one([old, new], report=marker("DONE"))
        # t0 ist tot und ohne Statuszeilen-Datei: zählt zu den Kosten (unbekannt), hängt aber nicht
        self.assertEqual(running, ["EX-1 · implementer · t1 · seit 2 min · " + UNKNOWN_1])
        self.assertEqual(hanging, ["keine"])

    def test_dead_terminal_with_report_is_finished_not_hanging(self):
        running, hanging = self.one(term("t1", "EX-1", seq=B + 1, live=False), report=marker("DONE"))
        self.assertEqual((running, hanging), (["keine"], ["keine"]))

    def test_unsent_first_message_counts_as_hanging(self):
        t = started(term("t1", "EX-1", status="working", seq=B + 1, first_sent=False), MIN)
        running, hanging = self.one(t)
        self.assertEqual(running, ["keine"])
        self.assertEqual(hanging, ["EX-1 · implementer · t1 · Agent-Prozess weg, kein Bericht · " + UNKNOWN_1])

    def test_done_and_idle_terminals_are_not_running(self):
        for status in ("done", "idle"):
            with self.subTest(status=status):
                running, hanging = self.one(term("t1", "EX-1", status=status, seq=B + 1), report=marker("DONE"))
                self.assertEqual((running, hanging), (["keine"], ["keine"]))

    def test_dead_terminal_of_a_closed_ticket_is_not_hanging(self):
        running, hanging = self.one(term("t1", "EX-1", seq=B + 1, live=False),
                                    issues=[issue("EX-1", "Done", "completed")])
        self.assertEqual(hanging, ["keine"])

    def test_working_terminal_of_a_closed_ticket_still_runs(self):
        t = started(term("t1", "EX-1", status="working", seq=B + 1), MIN + 20000)
        running, _ = self.one(t, issues=[issue("EX-1", "Done", "completed")])
        self.assertEqual(running, ["EX-1 · implementer · t1 · seit 1 min · noch keine Kosten gebucht"])

    def test_project_role_runs_without_ticket_cost(self):
        t = started(term("t3", "alpha", role="retro", status="working", seq=B + 1), 3 * MIN + 20000)
        running, _ = self.one(t)
        self.assertEqual(running, ["alpha · retro · t3 · seit 3 min"])

    def test_verify_role_on_a_spec_is_shown(self):
        # Eine Spec ist kein Ticket der Liste: Ihre Rolle erscheint trotzdem, ohne Kosten
        spec = [issue("EX-1", "Done", "completed", parent="EX-200")]
        running, hanging = self.one(started(term("t4", "EX-200", role="verify", status="working", seq=B + 1),
                                            7 * MIN + 20000), issues=spec)
        self.assertEqual((running, hanging), (["EX-200 · verify · t4 · seit 7 min"], ["keine"]))
        running, hanging = self.one(term("t4", "EX-200", role="verify", seq=B + 1, live=False), issues=spec)
        self.assertEqual((running, hanging), (["keine"], ["EX-200 · verify · t4 · Agent-Prozess weg, kein Bericht"]))

    def test_dead_project_roles_are_hanging(self):
        for role in ("retro", "debug"):
            with self.subTest(role=role):
                running, hanging = self.one(term("t3", "alpha", role=role, seq=B + 1, live=False))
                self.assertEqual(running, ["keine"])
                self.assertEqual(hanging, ["alpha · %s · t3 · Agent-Prozess weg, kein Bericht" % role])

    def test_terminal_of_another_project_is_not_shown(self):
        t = started(term("t3", "EX-99", status="working", seq=B + 1), MIN)
        running, _ = self.one(t)
        self.assertEqual(running, ["keine"])

    def test_running_time_boundaries(self):
        for ago, text in ((20000, "seit 0 min"), (59 * MIN + 20000, "seit 59 min"),
                          (60 * MIN + 20000, "seit 1 h 0 min"), (24 * 60 * MIN + 20000, "seit 1 d 0 h"),
                          (50 * 60 * MIN + 20000, "seit 2 d 2 h")):
            with self.subTest(text=text):
                running, _ = self.one(started(term("t1", "EX-1", status="working", seq=B + 1), ago))
                self.assertEqual(running, ["EX-1 · implementer · t1 · %s · noch keine Kosten gebucht" % text])

    def test_running_time_unknown_without_start_or_from_the_future(self):
        for created in (None, "gestern", True, now_ms() + 10 * MIN):
            with self.subTest(created=created):
                t = term("t1", "EX-1", status="working", seq=B + 1)
                t["created_ms"] = created
                running, _ = self.one(t)
                self.assertEqual(running, ["EX-1 · implementer · t1 · Laufzeit unbekannt · noch keine Kosten gebucht"])


class Costs(unittest.TestCase):
    def test_unknown_cost_is_never_shown_as_zero(self):
        e = plain_env(self)
        e.linear.issues["Alpha"] = [issue("EX-1", "In Review", "started", labels=("S", "slickfab:needs-human"))]
        booked(e, {"EX-1": {"t0": 1.25, "t1": None}})
        out = e.run("status").stdout
        text = "Kosten unbekannt (bekannt: 1.25 USD, Läufe ohne Angabe: 1)"
        self.assertEqual(section(out, "Beim Menschen (needs-human)"), ["EX-1 · In Review · " + text])
        self.assertEqual(section(out, "Kosten je offenem Ticket"), ["EX-1 · " + text])

    def test_live_cost_of_a_running_role_is_added(self):
        e = plain_env(self)
        e.linear.issues["Alpha"] = [issue("EX-1", "In Progress", "started")]
        e.hc["terminals"] = [started(term("t1", "EX-1", status="working", seq=B + 1), MIN)]
        booked(e, {"EX-1": {"t0": 1.0}})
        statusline(e, "t1", 0.25)
        out = e.run("status").stdout
        self.assertEqual(section(out, "Kosten je offenem Ticket"), ["EX-1 · 1.25 USD"])


class LastFailure(unittest.TestCase):
    def last(self, *lines, raw=None):
        e = plain_env(self)
        if raw is not None:
            os.makedirs(e.state_dir, exist_ok=True)
            with open(os.path.join(e.state_dir, "dispatch.log"), "wb") as f:
                f.write(raw)
        elif lines:
            write_log(e, *lines)
        r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        return section(r.stdout, "Letzte Aktion mit Fehler")

    def test_no_log_means_none(self):
        self.assertEqual(self.last(), ["keine"])

    def test_project_action_without_ticket(self):
        self.assertEqual(self.last(failed("2026-12-11 17:00:00", "post_merge_check", "Prüfung rot")),
                         ["2026-12-11 17:00:00 · post_merge_check · Prüfung rot"])

    def test_dry_and_unreadable_lines_are_skipped(self):
        self.assertEqual(self.last(
            failed("2026-12-11 16:00:00", "label", "echt", ticket="EX-1"),
            "2026-12-11 17:00:00 gescheitert: {kaputt: nein",
            "2026-12-11 17:30:00 gescheitert: [1, 2]: kein Objekt",
            "2026-12-11 18:00:00 [dry] gescheitert: " + json.dumps({"action": "x", "project": "alpha"}) + ": nie",
            "2026-12-11 19:00:00 needs-human für EX-1 gescheitert: keine Rechte"),
            ["2026-12-11 16:00:00 · label EX-1 · echt"])

    def test_reason_with_colons_stays_whole(self):
        self.assertEqual(self.last(failed("2026-12-11 17:00:00", "merge", "gh: HTTP 502: später", ticket="EX-1")),
                         ["2026-12-11 17:00:00 · merge EX-1 · gh: HTTP 502: später"])

    def test_only_the_tail_of_a_long_log_is_read(self):
        head = failed("2026-12-11 01:00:00", "label", "alt", ticket="EX-1") + "\n"
        filler = ("2026-12-11 02:00:00 " + "x" * 200 + "\n") * 6000   # über 1 MiB
        self.assertEqual(self.last(raw=(head + filler).encode()), ["keine"])
        tail = failed("2026-12-11 03:00:00", "label", "neu", ticket="EX-2") + "\n"
        self.assertEqual(self.last(raw=(head + filler + tail).encode()), ["2026-12-11 03:00:00 · label EX-2 · neu"])

    def window(self, before, text):
        """Log, dessen letztes MiB genau mit `text` beginnt; `before` steht direkt davor."""
        rest = (text + "\n").encode()
        size = 1024 * 1024
        return before.encode() + rest + b"x" * (size - len(rest) - 1) + b"\n"

    def test_cut_first_line_of_the_tail_is_dropped(self):
        # Der Rest einer angeschnittenen Zeile sieht selbst wie eine Fehlerzeile aus (zitiert im Text).
        # Schnitt genau vor dem Zitat und ein Zeichen dahinter: Beides ist keine Zeile des Logs.
        # Dritter Fall: eine echte Fehlerzeile, die ein Byte vor dem Fenster beginnt, ist auch angeschnitten.
        line = failed("2026-12-11 01:00:00", "label", "zitiert", ticket="EX-1")
        for name, raw in (("davor", self.window("2026-12-11 02:00:00 Text: ", line)),
                          ("dahinter", self.window("2026-12-11 02:00:00 Text: " + line[0], line[1:])),
                          ("ein Byte vor dem Fenster",
                           self.window("2026-12-11 00:59:00 tick fertig\n" + line[0], line[1:]))):
            with self.subTest(cut=name):
                self.assertEqual(self.last(raw=raw), ["keine"])

    def test_whole_first_line_of_the_tail_is_kept(self):
        line = failed("2026-12-11 01:00:00", "label", "am Fensteranfang", ticket="EX-1")
        want = ["2026-12-11 01:00:00 · label EX-1 · am Fensteranfang"]
        for name, before in (("genau 1 MiB", ""), ("Zeilenende davor", "2026-12-11 00:59:00 tick fertig\n")):
            with self.subTest(case=name):
                raw = self.window(before, line)
                self.assertEqual(len(raw), 1024 * 1024 + len(before))
                self.assertEqual(self.last(raw=raw), want)

    def test_last_line_without_newline_in_a_long_log_stays_whole(self):
        filler = "2026-12-11 02:00:00 " + "x" * (1024 * 1024) + "\n"
        line = failed("2026-12-11 03:00:00", "label", "voller Grund", ticket="EX-1")
        self.assertEqual(self.last(raw=(filler + line).encode()),
                         ["2026-12-11 03:00:00 · label EX-1 · voller Grund"])

    def test_broken_bytes_do_not_break_the_screen(self):
        raw = b"\xff\xfe kaputt\n" + (failed("2026-12-11 03:00:00", "label", "ok", ticket="EX-2") + "\n").encode()
        self.assertEqual(self.last(raw=raw), ["2026-12-11 03:00:00 · label EX-2 · ok"])


class ReadOnly(unittest.TestCase):
    """status ändert nichts: kein Lock, keine Buchführung, kein Log, kein Schreiben nach außen."""

    def test_writes_nothing(self):
        e = busy_env(self)
        before = files(e.state_dir)
        r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        after = files(e.state_dir)
        self.assertEqual(after, before)
        self.assertEqual({c[0] for c in e.calls("hc")}, {"ls"})
        self.assertEqual(e.linear.writes(), [])
        self.assertTrue(all(c[:2] == ["api", "graphql"] for c in e.calls("gh")))
        self.assertNotIn("PLAN", r.stdout)

    def test_runs_while_a_tick_holds_the_lock(self):
        e = busy_env(self)
        with open(os.path.join(e.state_dir, "dispatch.lock"), "a+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, SCREEN)

    def test_missing_state_dir_is_not_created(self):
        e = plain_env(self)
        r = e.run("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(e.state_dir))


class Errors(unittest.TestCase):
    def test_read_error_shows_nothing_and_exits_1(self):
        e = busy_env(self)
        e.linear.mode = "500"
        r = e.run("status")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, "")
        self.assertIn("status: Zustand nicht lesbar, nichts angezeigt: ", r.stderr)

    def test_herdr_unreachable_exits_1(self):
        e = busy_env(self)
        e.hc["mode"]["ls"] = "fail"
        r = e.run("status")
        self.assertEqual((r.returncode, r.stdout), (1, ""))

    def test_broken_bookkeeping_exits_1(self):
        e = plain_env(self)
        os.makedirs(e.state_dir)
        with open(os.path.join(e.state_dir, "bookkeeping.json"), "w") as f:
            f.write("{kaputt")
        r = e.run("status")
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("Buchführung unlesbar", r.stderr)

    def test_missing_config_exits_2(self):
        e = plain_env(self)
        e.write_state()
        os.remove(e.config_path)
        r = e.run("status", write=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Factory-Konfiguration fehlt", r.stderr)

    def test_key_never_appears(self):
        from dispatch_fakes import KEY
        for mode in ("echo_key", "echo_key_200"):
            with self.subTest(mode=mode):
                e = busy_env(self)
                e.linear.mode = mode
                r = e.run("status")
                self.assertEqual(r.returncode, 1)
                self.assertEqual(e.linear.requests[0]["auth"], KEY)
                self.assertNotIn(KEY, r.stderr + r.stdout)
        # Die 200-Antwort mit errors landet im Fehlertext: Nur die Maskierung verdeckt den Schlüssel
        self.assertIn("Schlüssel *** ungültig", r.stderr)

    def test_tick_options_are_refused(self):
        e = plain_env(self)
        for extra in (["--dry-run"], ["--interval", "5"]):
            with self.subTest(extra=extra):
                r = e.run("status", *extra)
                self.assertEqual(r.returncode, 2)
                self.assertIn("nur bei", r.stderr)

    def test_usage_names_status(self):
        e = plain_env(self)
        r = e.run("wie-bitte")
        self.assertEqual(r.returncode, 2)
        self.assertIn("status [--config <datei>]", r.stderr)


AUTOPILOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "autopilot.md")


def doc():
    with open(AUTOPILOT, encoding="utf-8") as f:
        return f.read()


def block_after(text, heading, lang):
    part = text.split(heading, 1)[1]
    return part.split("```" + lang + "\n", 1)[1].split("```", 1)[0]


class ServiceDocs(unittest.TestCase):
    """Betrieb als Dienst (docs/autopilot.md): launchd-Beispiel, Neustart, Log-Rotation."""

    def test_launchd_example_is_a_valid_plist_that_keeps_watch_alive(self):
        import plistlib
        plist = plistlib.loads(block_after(doc(), "## Running watch as a service", "xml").encode())
        self.assertEqual(plist["ProgramArguments"][1:3], ["/Users/you/code/slickfab/runtime/herdr/slickfab-dispatch", "watch"])
        self.assertIs(plist["KeepAlive"], True)
        self.assertIs(plist["RunAtLoad"], True)
        self.assertEqual(plist["ThrottleInterval"], 60)
        self.assertEqual((plist["StandardOutPath"], plist["StandardErrorPath"]), ("/dev/null", "/dev/null"))
        for tool in ("/.local/bin", "/opt/homebrew/bin", "/usr/bin"):
            self.assertIn(tool, plist["EnvironmentVariables"]["PATH"])
        self.assertFalse(any("~" in a for a in plist["ProgramArguments"]))   # launchd expandiert ~ nicht

    def test_newsyslog_line_never_signals_the_system_log(self):
        lines = [l for l in block_after(doc(), "### Log rotation", "").splitlines() if not l.startswith("#")]
        self.assertEqual(len(lines), 1)
        fields = lines[0].split()
        self.assertTrue(fields[0].endswith("/dispatch.log"))
        self.assertIn("N", fields[-1])
        self.assertIn("The flag `N` is required: without it, newsyslog sends a signal to the system log daemon", doc())

    def test_restart_and_pause_are_explained(self):
        text = doc()
        for sentence in ("`KeepAlive` makes launchd start `watch` again whenever it ends",
                         "To pause the autopilot, use `bootout`: killing the process only makes launchd start it again.",
                         "never rotate or delete it, it holds the booked costs",
                         "It only reads: no lock file, no bookkeeping, no log line, no action, so it can run next to `watch`."):
            self.assertIn(sentence, text)

    def test_status_example_in_the_doc_matches_the_screen_form(self):
        example = block_after(doc(), "## Status screen", "")
        titles = [l.strip() for l in example.splitlines() if l.startswith("  ") and not l.startswith("    ")]
        self.assertEqual(titles, [l.strip() for l in SCREEN.splitlines() if l.startswith("  ") and not l.startswith("    ")])


if __name__ == "__main__":
    unittest.main()
