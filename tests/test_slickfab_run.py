"""Prüft `runtime/herdr/slickfab-run` über die Befehlszeile.

`hc` ist die Systemgrenze zu Herdr und wird durch ein kleines Skript im PATH
ersetzt, das seinen Aufruf als JSON ablegt. Kein Test startet ein echtes
Terminal oder einen Agent. Ordner liegen unter `<repo>/.test-tmp/`.
"""
import importlib.util
from importlib.machinery import SourceFileLoader
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCRIPT = os.path.join(REPO, "runtime", "herdr", "slickfab-run")
DISPATCH = os.path.join(REPO, "runtime", "herdr", "slickfab-dispatch")
AGENTS = os.path.join(REPO, "agents")

# `hc` ist ein Shell-Wrapper: Er schreibt im Modus hang seine PID (atomar), bevor der
# Python-Interpreter startet; `exec` behält die PID. So hängt der Test nicht davon ab, wie
# schnell Python unter Last startet (Review A2). PATH enthält nur bin/, darum /bin/mv.
FAKE_HC_SH = """#!/bin/sh
if [ "$FAKE_HC_MODE" = hang ]; then
  echo $$ > "$FAKE_HC_LOG.pid.tmp" && /bin/mv "$FAKE_HC_LOG.pid.tmp" "$FAKE_HC_LOG.pid"
fi
exec "%s" "${0%%/*}/fake_hc.py" "$@"
"""

FAKE_HC = """import json, os, sys, time
mode = os.environ.get("FAKE_HC_MODE", "ok")
if mode == "hang":
    # hängt, bis es beendet wird; spätestens wenn der Test seinen Ordner aufräumt, endet es selbst
    tmp, end = os.path.dirname(os.environ["FAKE_HC_LOG"]), time.monotonic() + 600
    while os.path.isdir(tmp) and time.monotonic() < end:
        time.sleep(0.1)
    sys.exit(9)
with open(os.environ["FAKE_HC_LOG"], "w", encoding="utf-8") as f:
    json.dump(sys.argv[1:], f)
if mode == "fail":
    print("core nicht erreichbar", file=sys.stderr)
    sys.exit(3)
print("t42")
"""


class Env:
    def __init__(self, test, with_hc=True):
        base = os.path.join(REPO, ".test-tmp")
        os.makedirs(base, exist_ok=True)
        self.tmp = tempfile.mkdtemp(prefix="run-", dir=base)
        test.addCleanup(shutil.rmtree, self.tmp, True)
        self.bin = os.path.join(self.tmp, "bin")
        self.work = os.path.join(self.tmp, "work")
        os.makedirs(self.bin)
        os.makedirs(self.work)
        self.log = os.path.join(self.tmp, "hc.json")
        if with_hc:
            with open(os.path.join(self.bin, "fake_hc.py"), "w", encoding="utf-8") as f:
                f.write(FAKE_HC)
            hc = os.path.join(self.bin, "hc")
            with open(hc, "w", encoding="utf-8") as f:
                f.write(FAKE_HC_SH % sys.executable)
            os.chmod(hc, 0o755)

    def review_dir(self, number):
        """Ordner mit dem Namen, den `slickfab-worktree review <nummer>` vergibt."""
        path = os.path.join(self.tmp, "wt", "pr-%s" % number)
        os.makedirs(path, exist_ok=True)
        return path

    def env(self, mode="ok"):
        return {"PATH": self.bin, "HOME": self.tmp, "FAKE_HC_LOG": self.log, "FAKE_HC_MODE": mode}

    def run(self, args, mode="ok", timeout=60, extra=None):
        env = self.env(mode)
        env.update(extra or {})
        return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True,
                              env=env, timeout=timeout)

    def call(self):
        with open(self.log, encoding="utf-8") as f:
            return json.load(f)


def wait_for(cond, limit=60):
    """Wartet auf einen Zustand statt eine feste Zeit; die Obergrenze greift nur, wenn er nie kommt."""
    deadline = time.monotonic() + limit
    while not cond():
        if time.monotonic() > deadline:
            return False
        time.sleep(0.05)
    return True


def read_pid(path):
    with open(path) as f:
        return int(f.read())


def gone(pid):
    """True, sobald der Prozess nicht mehr existiert; lebt er nach der Obergrenze noch, wird er
    beendet (kein Rest für die nächsten Tests) und das Ergebnis ist False."""
    def dead():
        try:
            os.kill(pid, 0)
            return False
        except ProcessLookupError:
            return True
    if wait_for(dead, limit=30):
        return True
    os.kill(pid, signal.SIGKILL)
    return False


NO_SIZE = "slickfab-run: keine Größe für den Umsetzer (--size S|M|L fehlt), falle auf Opus zurück"
MECH_OFF = "slickfab-run: Bahn mech ist aus (Schalter lane_mech), Modell nach Größe"


def labels(argv):
    return [argv[i + 1] for i, a in enumerate(argv) if a == "--label"]


class SlickfabRun(unittest.TestCase):
    def test_starts_role_with_task_and_labels(self):
        e = Env(self)
        res = e.run(["implementer", "impl-126", e.work, "sp1", "Baue EX-126.", "EX-126"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("t42", res.stdout)
        argv = e.call()
        self.assertEqual(argv[:2], ["run", "--bg"])
        self.assertEqual(argv[argv.index("--name") + 1], "impl-126")
        self.assertEqual(argv[argv.index("--cwd") + 1], e.work)
        self.assertEqual(sorted(labels(argv)), sorted([
            "studio.role=implementer", "studio.issue=EX-126", "herdr.space=sp1", "slickfab.dispatch=1"]))
        self.assertEqual(argv[-6:-1], ["claude", "--agent", "slickfab:implementer", "--model", "opus"])
        self.assertEqual(argv[-1], "## Auftrag\nBaue EX-126.")
        # Umsetzer ohne Größe: startet trotzdem, mit Opus, und sagt warum (Entscheidung am Ticket)
        self.assertIn(NO_SIZE + "\n", res.stderr)

    def test_without_issue_and_space_only_role_and_dispatch(self):
        e = Env(self)
        res = e.run(["reviewer", "rev-1", e.review_dir(7), "-", "Prüfe PR 7."])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(sorted(labels(e.call())), ["slickfab.dispatch=1", "studio.role=reviewer"])

    def test_each_role_without_model_option_starts_on_opus(self):
        # Charakterisierung vor der Modelltabelle: ohne --model kommt jede startbare Rolle mit Opus.
        e = Env(self)
        for role in ("implementer", "reviewer", "planner", "challenger", "verifier", "debugger", "retro"):
            with self.subTest(role=role):
                res = e.run([role, "n1", e.work, "-", "Auftrag."])
                self.assertEqual(res.returncode, 0, res.stderr)
                argv = e.call()
                self.assertEqual(argv[argv.index("--model") + 1], "opus")
                self.assertEqual(argv.count("--model"), 1)

    def model_of(self, e, args, role="implementer"):
        res = e.run(args + [role, "n1", e.work, "-", "Auftrag.", "EX-1"])
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = e.call()
        self.assertEqual(argv.count("--model"), 1)
        return argv[argv.index("--model") + 1], res.stderr

    def test_size_picks_implementer_model_from_table(self):
        e = Env(self)
        for size, model in (("S", "sonnet"), ("M", "opus"), ("L", "opus")):
            with self.subTest(size=size):
                got, err = self.model_of(e, ["--size", size])
                self.assertEqual(got, model)
                self.assertNotIn(NO_SIZE, err)
                self.assertIn("starte implementer als n1 (Modell %s)" % model, err)

    def test_fast_lane_picks_sonnet_for_implementer_and_opus_for_reviewer(self):
        e = Env(self)
        self.assertEqual(self.model_of(e, ["--size", "S", "--lane", "fast"])[0], "sonnet")
        self.assertEqual(self.model_of(e, ["--lane", "fast", "--size", "M"])[0], "sonnet")
        self.assertEqual(self.model_of(e, ["--size", "S", "--lane", "fast"], "reviewer")[0], "opus")

    def test_lane_without_size_starts_opus_and_says_so(self):
        # Review: --lane fast ohne --size warnte „Opus“, startete aber Sonnet
        e = Env(self)
        got, err = self.model_of(e, ["--lane", "fast"])
        self.assertEqual(got, "opus")
        self.assertIn(NO_SIZE + "\n", err)
        self.assertIn("starte implementer als n1 (Modell opus)", err)

    def test_own_role_outside_the_table_starts_on_opus_with_note(self):
        # Zweitmeinung: eine eigene Rolle über --agents brach mit Exit 2 ab; vorher startete sie
        e = Env(self)
        agents = os.path.join(e.tmp, "agents")
        shutil.copytree(AGENTS, agents)
        with open(os.path.join(agents, "scout.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: scout\ndescription: eigene Rolle\nmodel: haiku\nschritt: retro\n---\nText\n")
        for args, model in ((["--agents", agents], "opus"), (["--agents", agents, "--model", "haiku"], "haiku")):
            with self.subTest(args=args):
                res = e.run(args + ["scout", "s-1", e.work, "-", "x"])
                self.assertEqual(res.returncode, 0, res.stderr)
                argv = e.call()
                self.assertEqual(argv[argv.index("--model") + 1], model)
                note = "slickfab-run: Rolle 'scout' steht nicht in der Modelltabelle, falle auf Opus zurück\n"
                if model == "opus":
                    self.assertIn(note, res.stderr)
                else:
                    self.assertNotIn("Modelltabelle", res.stderr)

    def test_mech_lane_is_off_and_says_so(self):
        e = Env(self)
        got, err = self.model_of(e, ["--size", "S", "--lane", "mech"])
        self.assertEqual(got, "sonnet")
        self.assertIn(MECH_OFF + "\n", err)
        got, err = self.model_of(e, ["--size", "S", "--lane", "fast"])
        self.assertNotIn("lane_mech", err)

    def test_other_roles_ignore_size_and_lane(self):
        e = Env(self)
        for role in ("reviewer", "planner", "challenger", "verifier", "debugger", "retro"):
            with self.subTest(role=role):
                got, err = self.model_of(e, ["--size", "S", "--lane", "fast"], role)
                self.assertEqual(got, "opus")
                got, err = self.model_of(e, [], role)
                self.assertEqual(got, "opus")
                self.assertNotIn(NO_SIZE, err)

    def test_model_option_overrides_table_without_size_warning(self):
        e = Env(self)
        got, err = self.model_of(e, ["--model", "haiku", "--size", "M", "--lane", "fast"])
        self.assertEqual(got, "haiku")
        got, err = self.model_of(e, ["--model", "sonnet"])
        self.assertEqual(got, "sonnet")
        self.assertNotIn(NO_SIZE, err)

    def test_invalid_size_or_lane_is_refused_before_hc(self):
        e = Env(self)
        for args, reason in ((["--size", "XL"], "ungültige Größe 'XL' (erlaubt: S, M, L)"),
                             (["--size", "s"], "ungültige Größe 's' (erlaubt: S, M, L)"),
                             (["--size", ""], "ungültige Größe '' (erlaubt: S, M, L)"),
                             (["--lane", "lane:fast"], "ungültige Bahn 'lane:fast' (erlaubt: fast, mech)"),
                             (["--lane", "slow", "--size", "S"], "ungültige Bahn 'slow' (erlaubt: fast, mech)"),
                             (["--size"], "--size ohne Wert"), (["--lane"], "--lane ohne Wert")):
            with self.subTest(args=args):
                # Ohne Wert steht die Option als letztes Wort da; sonst folgt ein gültiger Aufruf
                res = e.run(args if len(args) == 1 else args + ["implementer", "n1", e.work, "-", "x"])
                self.assert_refused(e, res, 2, "slickfab-run: " + reason + "\n", "usage")
                self.assertFalse(os.path.exists(e.log), args)

    def test_size_or_lane_twice_is_refused(self):
        e = Env(self)
        for args in (["--size", "S", "--size", "M"], ["--lane", "fast", "--lane", "fast"]):
            res = e.run(args + ["implementer", "n1", e.work, "-", "x"])
            self.assert_refused(e, res, 2, "usage")
            self.assertFalse(os.path.exists(e.log), args)

    def test_model_option_overrides_role_model(self):
        e = Env(self)
        res = e.run(["--model", "sonnet", "implementer", "impl-1", e.work, "-", "Klein.", "EX-9"])
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = e.call()
        self.assertEqual(argv[-6:-1], ["claude", "--agent", "slickfab:implementer", "--model", "sonnet"])
        self.assertEqual(argv.count("--model"), 1)
        self.assertNotIn("opus", argv[:-1])

    def test_effort_option_reaches_claude(self):
        # Nachbessern Runde 3: frischer Umsetzer mit höherer Reasoning-Effort.
        e = Env(self)
        res = e.run(["--effort", "high", "--model", "opus", "implementer", "impl-1", e.work, "-", "R3.", "EX-9"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(e.call()[-8:-1], ["claude", "--agent", "slickfab:implementer", "--model", "opus",
                                           "--effort", "high"])
        res = e.run(["implementer", "impl-1", e.work, "-", "Ohne.", "EX-9"])
        self.assertNotIn("--effort", e.call())

    def test_invalid_effort_is_refused_before_hc(self):
        e = Env(self)
        for bad in ("extreme", "-p", "", "high; rm"):
            res = e.run(["--effort", bad, "implementer", "impl-1", e.work, "-", "x"])
            self.assertEqual(res.returncode, 2, bad)
            self.assertIn("effort", res.stderr, bad)
            self.assertFalse(os.path.exists(e.log), bad)

    def test_invalid_model_is_refused_before_hc(self):
        e = Env(self)
        for bad in ("opus; touch x", "-p", ""):
            res = e.run(["--model", bad, "implementer", "impl-1", e.work, "-", "x"])
            self.assertEqual(res.returncode, 2, bad)
            self.assertIn("model", res.stderr, bad)
            self.assertFalse(os.path.exists(e.log), bad)

    def assert_refused(self, e, res, code, *words):
        self.assertEqual(res.returncode, code, res.stderr)
        for w in words:
            self.assertIn(w, res.stderr)
        self.assertNotIn("Traceback", res.stderr)

    def test_unknown_role(self):
        e = Env(self)
        for role in ("foo", "docs-reader", "../agents/implementer", "Implementer", ""):
            res = e.run([role, "n1", e.work, "-", "x"])
            self.assert_refused(e, res, 2, "Rolle")
            self.assertFalse(os.path.exists(e.log), role)

    def test_empty_task(self):
        e = Env(self)
        for task in ("", "   ", "\n\t\n"):
            res = e.run(["implementer", "n1", e.work, "-", task, "EX-1"])
            self.assert_refused(e, res, 2, "Auftrag")
            self.assertFalse(os.path.exists(e.log), repr(task))

    def test_missing_folder(self):
        e = Env(self)
        res = e.run(["implementer", "n1", os.path.join(e.tmp, "gibtsnicht"), "-", "x"])
        self.assert_refused(e, res, 2, "Ordner", "gibtsnicht")
        self.assertFalse(os.path.exists(e.log))

    def test_wrong_number_of_arguments(self):
        e = Env(self)
        for args in ([], ["implementer", "n1", e.work, "-"], ["implementer", "n1", e.work, "-", "x", "EX-1", "zuviel"],
                     ["--model"], ["--model", "sonnet"], ["--model", "sonnet", "implementer"]):
            res = e.run(args)
            self.assert_refused(e, res, 2, "usage")
            self.assertFalse(os.path.exists(e.log), args)

    def test_invalid_name_issue_or_space(self):
        e = Env(self)
        for args in (["implementer", "-x", e.work, "-", "t"],
                     ["implementer", "Name mit Leer", e.work, "-", "t"],
                     ["implementer", "n" * 33, e.work, "-", "t"],
                     ["implementer", "n1", e.work, "a=b", "t"],
                     ["implementer", "n1", e.work, "-", "t", "SLI 1"],
                     ["implementer", "n1", e.work, "-", "t", "-x"]):
            res = e.run(args)
            self.assert_refused(e, res, 2)
            self.assertFalse(os.path.exists(e.log), args)

    def copy_agents(self, e, role, old, new):
        agents = os.path.join(e.tmp, "agents")
        shutil.copytree(AGENTS, agents)
        path = os.path.join(agents, role + ".md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new, 1))
        return agents

    def test_other_agents_folder(self):
        # Entscheidung am Ticket: Das Modell kommt nur aus der Modelltabelle, model in der Hülle zählt nicht.
        # Dass der fremde Ordner gelesen wird, belegt die Hülle, die nur dort liegt (nur dort kaputt).
        e = Env(self)
        agents = self.copy_agents(e, "debugger", "model: opus\n", "model: sonnet\n")
        for args in (["--agents", agents], ["--agents", agents, "--model", "haiku"], ["--model", "haiku", "--agents", agents]):
            res = e.run(args + ["debugger", "dbg-1", e.work, "-", "x"])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(e.call()[-6:-1], ["claude", "--agent", "slickfab:debugger", "--model",
                                               "haiku" if "--model" in args else "opus"])
        with open(os.path.join(agents, "retro.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: retro\n---\nnur im fremden Ordner\n")
        os.remove(e.log)
        res = e.run(["--agents", agents, "retro", "r-1", e.work, "-", "x"])
        self.assert_refused(e, res, 1, "Hülle nicht lesbar: retro.md: Pflichtfeld fehlt")
        self.assertFalse(os.path.exists(e.log))
        res = e.run(["retro", "r-1", e.work, "-", "x"])   # Standardordner: dieselbe Rolle startet
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_broken_hull_fails_cleanly(self):
        e = Env(self)
        for old, new, word in (("model: opus\n", "model: opus; x\n", "model"),
                               ("model: opus\n", "model: opus\npermissionMode: plan\n", "permissionMode"),
                               # --agent nimmt name: Weicht er von der Datei ab, liefe die Rolle unter
                               # fremder Identität, ein Reviewer etwa ohne Bash-Wächter (Pre-Push-Review).
                               ("name: implementer\n", "name: debugger\n", "name")):
            agents = self.copy_agents(e, "implementer", old, new)
            res = e.run(["--agents", agents, "implementer", "n1", e.work, "-", "x"])
            self.assert_refused(e, res, 1, "Hülle nicht lesbar", "implementer.md", word)
            self.assertFalse(os.path.exists(e.log))
            shutil.rmtree(agents)

    def test_option_twice_is_refused(self):
        e = Env(self)
        for args in (["--model", "sonnet", "--model", "haiku"], ["--agents", AGENTS, "--agents", AGENTS]):
            res = e.run(args + ["implementer", "n1", e.work, "-", "x"])
            self.assert_refused(e, res, 2, "usage")
            self.assertFalse(os.path.exists(e.log), args)

    def test_missing_agents_folder(self):
        e = Env(self)
        for args in (["--agents", os.path.join(e.tmp, "gibtsnicht")], ["--agents"]):
            res = e.run(args + ["implementer", "n1", e.work, "-", "x"])
            self.assert_refused(e, res, 2, "agents")
            self.assertFalse(os.path.exists(e.log), args)

    def test_hc_missing(self):
        e = Env(self, with_hc=False)
        res = e.run(["implementer", "n1", e.work, "-", "x"])
        self.assert_refused(e, res, 1, "hc")

    def test_hc_fails(self):
        e = Env(self)
        res = e.run(["implementer", "n1", e.work, "-", "x"], mode="fail")
        self.assert_refused(e, res, 1, "hc", "core nicht erreichbar")

    def test_invalid_hc_timeout_is_refused_before_hc(self):
        e = Env(self)
        for bad in ("0", "-1", "abc", "", "nan", "inf", "-inf"):
            res = e.run(["implementer", "n1", e.work, "-", "x"], extra={"SLICKFAB_HC_TIMEOUT": bad})
            self.assert_refused(e, res, 2, "SLICKFAB_HC_TIMEOUT")
            self.assertFalse(os.path.exists(e.log), bad)

    def test_hc_hangs(self):
        e = Env(self)
        # hc hängt; endet der Aufruf vor der großzügigen Obergrenze, hat die Zeitgrenze gegriffen.
        # 5 s decken den Start der Shell bis zur PID-Datei auch unter Last ab (Review A2).
        res = e.run(["implementer", "n1", e.work, "-", "x"], mode="hang", timeout=120,
                    extra={"SLICKFAB_HC_TIMEOUT": "5"})
        self.assert_refused(e, res, 1, "hc", "Zeitgrenze")
        pidfile = e.log + ".pid"
        self.assertTrue(os.path.exists(pidfile), "hc startete nicht vor der Zeitgrenze")
        self.assertTrue(gone(read_pid(pidfile)), "hc läuft nach der Zeitgrenze weiter")

    def test_task_with_quotes_newlines_and_dollar_arrives_unchanged(self):
        e = Env(self)
        task = ('Sag "hallo" und \'tschüss\'\nZeile 2: $HOME ${PATH} `touch pwned1` $(touch pwned2)\n'
                '; touch pwned3 && echo \\n --label studio.role=reviewer\n')
        res = e.run(["implementer", "n1", e.work, "-", task, "EX-1"])
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = e.call()
        self.assertEqual(argv[-1], "## Auftrag\n" + task)
        self.assertEqual(labels(argv).count("studio.role=implementer"), 1)
        self.assertNotIn("studio.role=reviewer", labels(argv))
        for root, _, files in os.walk(e.tmp):
            self.assertFalse([f for f in files if f.startswith("pwned")], root)

    def test_task_that_looks_like_an_option(self):
        e = Env(self)
        res = e.run(["implementer", "n1", e.work, "-", "--model"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(e.call()[-1].endswith("## Auftrag\n--model"))

    def test_tool_boundary_of_role_reaches_claude(self):
        e = Env(self)
        res = e.run(["--model", "sonnet", "reviewer", "rev-2", e.review_dir(8), "-", "Prüfe PR 8.", "EX-8"])
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = e.call()
        self.assertEqual(argv[-10:-1], ["claude", "--agent", "slickfab:reviewer", "--disallowedTools",
                                        "Write,NotebookEdit,Agent,Task", "--allowedTools",
                                        "Bash(git -c core.hooksPath=/dev/null:*)", "--model", "sonnet"])
        self.assertEqual(argv[-1], "## Auftrag\nPrüfe PR 8.")

    def test_role_starts_as_plugin_agent(self):
        # Ohne --agent sieht der Bash-Wächter kein agent_type und lässt einen Reviewer alles tun.
        # Die Hülle kommt aus der Agent-Definition; der Prompt trägt nur noch den Auftrag.
        e = Env(self)
        res = e.run(["reviewer", "rev-3", e.review_dir(9), "-", "Prüfe PR 9."])
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = e.call()
        claude = argv[argv.index("claude"):]
        self.assertEqual(claude[1:3], ["--agent", "slickfab:reviewer"])
        self.assertEqual(argv[-1], "## Auftrag\nPrüfe PR 9.")

    def test_ctrl_c_also_stops_hc(self):
        e = Env(self)
        env = {"PATH": e.bin, "HOME": e.tmp, "FAKE_HC_LOG": e.log, "FAKE_HC_MODE": "hang"}
        # SIGINT auf Standard: läuft die Suite als Hintergrundjob, käme Strg-C sonst nie an.
        proc = subprocess.Popen([sys.executable, SCRIPT, "implementer", "n1", e.work, "-", "x"], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        pidfile = e.log + ".pid"
        self.assertTrue(wait_for(lambda: os.path.exists(pidfile)), "hc startete nicht")
        hc_pid = read_pid(pidfile)
        proc.send_signal(signal.SIGINT)
        proc.communicate(timeout=60)
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(gone(hc_pid), "hc läuft nach Strg-C weiter")


class DispatcherStartTest(unittest.TestCase):
    def test_only_review_roles_get_git_allow_rule(self):
        loader = SourceFileLoader("dispatch_start_cli", DISPATCH)
        cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(cli)
        for role, allowed in (("reviewer", True), ("verify", True), ("retro", True),
                              ("implementer", False), ("debug", False)):
            with self.subTest(role=role):
                e = Env(self)
                ctx = mock.Mock(cfg={"timeout": 5})
                with mock.patch.dict(os.environ, e.env()), mock.patch.object(cli, "call_ok"):
                    cli.start_role(ctx, {}, role, "start", e.work, "Check the change.", "")
                argv = e.call()
                claude = argv[argv.index("claude"):]
                if allowed:
                    flag = claude.index("--model") - 2
                    self.assertEqual(claude[flag:flag + 2],
                                     ["--allowedTools", "Bash(git -c core.hooksPath=/dev/null:*)"])
                else:
                    self.assertNotIn("--allowedTools", claude)


    def test_reviewer_gets_model_of_the_action(self):
        # decide() gibt dem Reviewer einer Bahn das Modell aus der Tabelle mit; ohne Feld kein --model
        loader = SourceFileLoader("dispatch_start_cli2", DISPATCH)
        cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(cli)
        ctx = mock.Mock(cfg={"timeout": 5})
        ctx.project.return_value = {"github": "o/a"}
        for action, model in (({"model": "sonnet"}, "sonnet"), ({}, None)):
            with self.subTest(model=model), mock.patch.object(cli, "worktree_rm", return_value=True), \
                    mock.patch.object(cli, "worktree", return_value=(0, "/wt/pr-7\n", "")), \
                    mock.patch.object(cli, "call_ok", return_value="h7\n"), \
                    mock.patch.object(cli, "start_role") as start:
                cli.do_start_reviewer(ctx, dict({"ticket": "EX-1", "pr": 7}, **action))
                self.assertEqual(start.call_args[0][:2], (ctx, ctx.project.return_value))
                self.assertEqual(start.call_args[0][2], "reviewer")
                self.assertEqual(start.call_args[0][7], model)
                # Das Modell steht als Merker am Terminal: Der Dispatcher erkennt daran ein Sonnet-Review
                want = {"slickfab.head": "h7"}
                if model:
                    want["slickfab.model"] = model
                self.assertEqual(start.call_args[1], {"labels": want, "pr": 7})

    def test_restart_carries_model_and_head_markers(self):
        # Ein neu gestarteter Sonnet-Reviewer gilt weiter als Sonnet, sonst ginge „Opus-Review verlangt“
        # an den Menschen statt an einen Opus-Review; ohne Merker am Vorgänger kommt keiner dazu.
        loader = SourceFileLoader("dispatch_start_cli3", DISPATCH)
        cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(cli)
        ctx = mock.Mock(cfg={"timeout": 5})
        ctx.project.return_value = {"github": "o/a"}
        for old_labels, want in (
                ({"slickfab.head": "h7", "slickfab.model": "sonnet"},
                 {"slickfab.restarts": "2", "slickfab.head": "h7", "slickfab.model": "sonnet"}),
                ({"slickfab.model": "opus"}, {"slickfab.restarts": "2", "slickfab.model": "opus"}),
                ({}, {"slickfab.restarts": "2"})):
            with self.subTest(old=old_labels), mock.patch.object(cli, "start_role") as start, \
                    mock.patch.object(cli, "own_terminal",
                                      return_value={"cwd": self.id_dir(), "address": "t1", "argv": [],
                                                    "labels": dict({"studio.issue": "EX-1"}, **old_labels)}):
                cli.do_restart_agent(ctx, {"ticket": "EX-1", "terminal": "t1", "role": "reviewer",
                                           "restarts": 2, "reason": "tot"})
                self.assertEqual(start.call_args[0][-1], want)

    def id_dir(self):
        return os.path.dirname(os.path.abspath(__file__))


WRONG_FOLDER = ("slickfab-run: Abbruch: --pr nennt Pull Request #%s, aber %s ist nicht dessen "
                "Review-Worktree (erwartet: ein Ordner pr-%s, angelegt mit `slickfab-worktree review %s`). "
                "Dort liefen Tests und Mutationsprobe nicht, ein Urteil käme nur aus dem Lesen.")
NO_PR_NOTE = ("slickfab-run: kein --pr: der Ordner wird nicht gegen einen Review-Worktree geprüft "
              "(erwartet: --pr <nummer> und ein Ordner pr-<nummer>)")
BAD_PR = "slickfab-run: ungültiges --pr %r (erwartet eine ganze Zahl ab 1)"
PR_OTHER_ROLE = "slickfab-run: --pr gilt nur für reviewer und verifier, nicht für %s"
# Schreibweisen, die die frühere Regex-Erkennung nicht oder falsch traf: der Text zählt nicht mehr.
SPELLINGS = ("/slickfab:review 52", "Prüfe #52.", "PR-52", "Pull-Request 52", "PR Nr. 52",
             "Prüfe Pull Request #52 (o/r) zu EX-1.", "https://github.com/o/r/pull/52",
             "Ziel-Prüfung nach PRs 49 bis 53, vor dem pull 3 Tests")


class ReviewWorktreeStart(unittest.TestCase):
    """Reviewer und Verifier starten mit --pr nur im Review-Worktree dieses PR, sonst gar nicht."""

    def test_right_folder_starts_in_it(self):
        e = Env(self)
        for role in ("reviewer", "verifier"):
            with self.subTest(role=role):
                folder = e.review_dir(52)
                res = e.run(["--pr", "52", role, "n1", folder, "-", "Prüfe Pull Request #52 (o/r) zu EX-1."])
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertNotIn("kein --pr", res.stderr)
                argv = e.call()
                self.assertEqual(argv[argv.index("--cwd") + 1], folder)
                self.assertNotIn("--pr", argv)   # die Option gehört slickfab-run, nicht hc oder claude

    def test_wrong_folder_aborts_with_reason_and_starts_nothing(self):
        e = Env(self)
        for role in ("reviewer", "verifier"):
            with self.subTest(role=role):
                res = e.run(["--pr", "52", role, "n1", e.work, "-", "Prüfe Pull Request #52 (o/r) zu EX-1."])
                self.assertEqual(res.returncode, 2)
                self.assertIn(WRONG_FOLDER % ("52", e.work, "52", "52") + "\n", res.stderr)
                self.assertFalse(os.path.exists(e.log))   # hc lief nicht

    def test_review_worktree_of_another_pr_is_wrong(self):
        e = Env(self)
        folder = e.review_dir(51)
        res = e.run(["--pr", "52", "reviewer", "n1", folder, "-", "Prüfe Pull Request #52."])
        self.assertEqual(res.returncode, 2)
        self.assertIn(WRONG_FOLDER % ("52", folder, "52", "52") + "\n", res.stderr)
        self.assertFalse(os.path.exists(e.log))

    def test_similar_folder_names_are_wrong(self):
        e = Env(self)
        for name in ("pr-52-old", "pr-520", "xpr-52", "pr-5"):
            with self.subTest(name=name):
                folder = os.path.join(e.tmp, "wt", name)
                os.makedirs(folder, exist_ok=True)
                res = e.run(["--pr", "52", "reviewer", "n1", folder, "-", "Prüfe PR 52."])
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn(WRONG_FOLDER % ("52", folder, "52", "52") + "\n", res.stderr)

    def test_number_is_taken_from_the_option_in_any_spelling_of_the_task(self):
        e = Env(self)
        for text in SPELLINGS:
            with self.subTest(text=text):
                res = e.run(["--pr", "52", "reviewer", "n1", e.work, "-", text])
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn(WRONG_FOLDER % ("52", e.work, "52", "52") + "\n", res.stderr)
                res = e.run(["--pr", "52", "reviewer", "n1", e.review_dir(52), "-", text])
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_other_pr_named_first_in_the_task_does_not_matter(self):
        e = Env(self)
        text = "/slickfab:review 53 EX-1 — Überschneidung mit offenem PR 52, Vorgänger war PR 49."
        res = e.run(["--pr", "53", "reviewer", "n1", e.review_dir(53), "-", text])
        self.assertEqual(res.returncode, 0, res.stderr)
        res = e.run(["--pr", "53", "reviewer", "n1", e.review_dir(52), "-", text])
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn(WRONG_FOLDER % ("53", e.review_dir(52), "53", "53") + "\n", res.stderr)

    def test_task_text_alone_checks_nothing(self):
        e = Env(self)
        res = e.run(["reviewer", "n1", e.work, "-", "Prüfe PR 52."])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(NO_PR_NOTE + "\n", res.stderr)

    def test_verifier_without_pr_starts_on_the_main_branch_without_a_note(self):
        e = Env(self)
        res = e.run(["verifier", "n1", e.work, "-", "Ziel-Prüfung nach PRs 49 bis 53, vor dem pull 3 Tests."])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("kein --pr", res.stderr)

    def test_invalid_pr_is_refused_before_hc(self):
        e = Env(self)
        for bad in ("0", "-1", "abc", "5x", "", "1.5", " 52", "052"):
            with self.subTest(pr=bad):
                res = e.run(["--pr", bad, "reviewer", "n1", e.work, "-", "Prüfe PR 52."])
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn(BAD_PR % bad + "\n", res.stderr)
                self.assertFalse(os.path.exists(e.log))

    def test_pr_without_value_or_twice_is_refused(self):
        e = Env(self)
        res = e.run(["--pr"])
        self.assertEqual(res.returncode, 2)
        self.assertIn("slickfab-run: --pr ohne Wert\n", res.stderr)
        res = e.run(["--pr", "52", "--pr", "52", "reviewer", "n1", e.review_dir(52), "-", "x"])
        self.assertEqual(res.returncode, 2)
        self.assertFalse(os.path.exists(e.log))

    def test_pr_is_only_for_review_roles(self):
        e = Env(self)
        res = e.run(["--size", "S", "--pr", "52", "implementer", "n1", e.work, "-", "Rework.", "EX-1"])
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn(PR_OTHER_ROLE % "implementer" + "\n", res.stderr)
        self.assertFalse(os.path.exists(e.log))

    def test_other_roles_are_not_bound_to_a_review_worktree(self):
        e = Env(self)
        res = e.run(["--size", "S", "implementer", "n1", e.work, "-", "Rework für PR 52.", "EX-1"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("kein --pr", res.stderr)


class DispatcherReviewFolder(unittest.TestCase):
    def test_start_role_hands_the_pr_number_to_slickfab_run(self):
        cli = self.cli()
        ctx = mock.Mock(cfg={"timeout": 5})
        with mock.patch.object(cli, "call", return_value=(0, "", "")) as call, \
                mock.patch.object(cli, "call_ok", return_value=""):
            cli.start_role(ctx, {}, "reviewer", "EX-1", "/wt/pr-7", "Prüfe.", "EX-1", pr=7)
            cli.start_role(ctx, {}, "verify", "EX-2", "/repo", "Prüfe.", "EX-2")
        with_pr, without = call.call_args_list[0][0][0], call.call_args_list[1][0][0]
        self.assertEqual(with_pr[with_pr.index("--pr") + 1], "7")
        self.assertLess(with_pr.index("--pr"), with_pr.index("reviewer"))   # Optionen vor den Positionsargumenten
        self.assertNotIn("--pr", without)

    def cli(self):
        loader = SourceFileLoader("dispatch_start_cli3", DISPATCH)
        cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(cli)
        return cli

    def test_dispatcher_refuses_a_folder_that_is_not_the_review_worktree(self):
        cli = self.cli()
        ctx = mock.Mock(cfg={"timeout": 5})
        ctx.project.return_value = {"github": "o/a"}
        with mock.patch.object(cli, "worktree_rm", return_value=True), \
                mock.patch.object(cli, "worktree", return_value=(0, "/wt/main-checkout\n", "")), \
                mock.patch.object(cli, "call_ok", return_value="h7\n"), \
                mock.patch.object(cli, "start_role") as start:
            with self.assertRaises(cli.ActionError) as err:
                cli.do_start_reviewer(ctx, {"ticket": "EX-1", "pr": 7})
        self.assertEqual(str(err.exception), "Review-Worktree von PR 7 ist /wt/main-checkout, erwartet ein Ordner pr-7; "
                         "der Reviewer startet nur dort")
        start.assert_not_called()


if __name__ == "__main__":
    unittest.main()
