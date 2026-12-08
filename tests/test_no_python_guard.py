"""Wächter ohne python3: In den geschützten Rollen wird abgelehnt, sonst greift nichts ein.

Startet alle Hooks einer Wächter-Gruppe aus hooks/hooks.json so, wie Claude Code sie per Shell
startet, aber mit einem PATH, in dem nur sh, cat und sed liegen (kein python3), oder mit
einem python3, das zu alt ist. Claude Code führt die Hooks einer Gruppe parallel aus; eine
einzige Ablehnung genügt.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Wächter-Datei → (Rollen, die er schützt, Werkzeuge im Matcher)
GROUPS = {"role_bash_guard.py": (("slickfab:reviewer", "slickfab:verifier", "slickfab:retro"), ("Bash",)),
          "docs_lookup_guard.py": (("slickfab:docs-reader",), ("Bash", "Write", "Edit", "NotebookEdit"))}
OUTSIDE = (None, "slickfab:implementer", "general-purpose", "slickfab:reviewer-x", "reviewer", "*")


def group(guard):
    with open(os.path.join(ROOT, "hooks", "hooks.json"), encoding="utf-8") as f:
        hooks = json.load(f)["hooks"]["PreToolUse"]
    found = [h for h in hooks if any(guard in c["command"] for c in h["hooks"])]
    assert len(found) == 1, found
    return found[0]


def bin_dir(tc, python3=None, tools=("sh", "cat", "sed")):
    """Ordner mit sh, cat und sed (oder `tools`); python3 nur, wenn als Skriptinhalt angegeben."""
    d = tempfile.mkdtemp()
    tc.addCleanup(shutil.rmtree, d)
    for tool in tools:
        os.symlink(shutil.which(tool), os.path.join(d, tool))
    if python3 is not None:
        p = os.path.join(d, "python3")
        with open(p, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n" + python3)
        os.chmod(p, 0o755)
    return d


def event(agent_type, tool="Bash"):
    e = {"session_id": "s", "hook_event_name": "PreToolUse", "tool_name": tool,
         "tool_input": {"command": "git push"}, "cwd": ROOT}
    if agent_type is not None:
        e.update(agent_id="a1", agent_type=agent_type)
    return json.dumps(e)


def run_group(tc, guard, payload, path):
    """Alle Hooks der Gruppe starten; Liste von (Exit, stdout)."""
    out = []
    for c in group(guard)["hooks"]:
        r = subprocess.run(["/bin/sh", "-c", c["command"]], input=payload, capture_output=True,
                           text=True, timeout=30,
                           env={"PATH": path, "CLAUDE_PLUGIN_ROOT": ROOT, "CLAUDE_PROJECT_DIR": ROOT,
                                "HOME": os.environ.get("HOME", "/")})
        out.append((r.returncode, r.stdout))
    return out


def denied(results):
    for code, stdout in results:
        if code != 0 or not stdout.strip():
            continue
        out = json.loads(stdout)["hookSpecificOutput"]
        if (out["hookEventName"], out["permissionDecision"]) == ("PreToolUse", "deny"):
            return True
    return False


class WithoutPython(unittest.TestCase):
    def test_role_is_denied_without_python3(self):
        path = bin_dir(self)
        for guard, (roles, tools) in GROUPS.items():
            for role in roles:
                for tool in tools:
                    with self.subTest(guard=guard, role=role, tool=tool):
                        results = run_group(self, guard, event(role, tool), path)
                        self.assertTrue(all(code == 0 for code, _ in results), results)
                        self.assertTrue(denied(results), results)

    def test_compact_json_is_read_too(self):
        path = bin_dir(self)
        payload = '{"tool_name":"Bash","agent_type":"slickfab:reviewer","tool_input":{"command":"ls"}}'
        self.assertTrue(denied(run_group(self, "role_bash_guard.py", payload, path)))

    def test_key_and_value_on_separate_lines_are_read(self):
        # Gültiges JSON darf Zeilenumbrüche zwischen Schlüssel, Doppelpunkt und Wert haben.
        path = bin_dir(self)
        for payload in ('{"tool_name": "Bash",\n "agent_type":\n   "slickfab:reviewer"}',
                        '{"tool_name": "Bash", "agent_type"\n : "slickfab:reviewer"}',
                        json.dumps(json.loads(event("slickfab:reviewer")), indent=2)):
            with self.subTest(payload=payload):
                self.assertTrue(denied(run_group(self, "role_bash_guard.py", payload, path)))

    def test_first_agent_type_counts(self):
        # Der erste Treffer zählt, nicht der letzte (z. B. ein gleichnamiges Feld weiter hinten).
        path = bin_dir(self)
        payload = ('{"agent_type": "slickfab:reviewer", "tool_name": "Bash", '
                   '"tool_input": {"command": "ls", "extra": {"agent_type": "general-purpose"}}}')
        self.assertTrue(denied(run_group(self, "role_bash_guard.py", payload, path)))
        payload = ('{"agent_type": "general-purpose", "tool_name": "Bash", '
                   '"tool_input": {"command": "ls", "extra": {"agent_type": "slickfab:reviewer"}}}')
        results = run_group(self, "role_bash_guard.py", payload, path)
        self.assertEqual(results, [(0, "")] * len(results))

    def test_text_value_agent_type_does_not_hide_the_key(self):
        # Erster Treffer ist der erste Schlüssel, nicht das erste Vorkommen des Worts: Ein
        # Befehl, der genau "agent_type" lautet, darf den Wächter nicht umgehen.
        path = bin_dir(self)
        payload = ('{"tool_name": "Bash", "tool_input": {"command": "agent_type"}, '
                   '"agent_type": "slickfab:reviewer"}')
        self.assertTrue(denied(run_group(self, "role_bash_guard.py", payload, path)))

    def test_no_intervention_outside_the_roles(self):
        path = bin_dir(self)
        for guard in GROUPS:
            for agent_type in OUTSIDE + tuple(r for g, (rs, _) in GROUPS.items() if g != guard for r in rs):
                with self.subTest(guard=guard, agent_type=agent_type):
                    results = run_group(self, guard, event(agent_type), path)
                    self.assertEqual(results, [(0, "")] * len(results))

    def test_role_named_only_inside_a_text_field_is_not_a_role(self):
        path = bin_dir(self)
        payload = json.dumps({"tool_name": "Bash", "tool_input": {
            "command": 'echo \'{"agent_type": "slickfab:reviewer"}\''}})
        results = run_group(self, "role_bash_guard.py", payload, path)
        self.assertEqual(results, [(0, "")] * len(results))

    def test_unreadable_input_is_left_alone(self):
        path = bin_dir(self)
        for guard in GROUPS:
            for payload in ("", "kein json"):
                with self.subTest(guard=guard, payload=payload):
                    results = run_group(self, guard, payload, path)
                    self.assertEqual(results, [(0, "")] * len(results))


class OldOrBrokenPython(unittest.TestCase):
    def test_too_old_python3_is_denied_in_the_role(self):
        # Ein python3, das für jeden Aufruf scheitert, wie ein zu altes oder der macOS-Platzhalter.
        path = bin_dir(self, python3="exit 1\n")
        for guard, (roles, _) in GROUPS.items():
            with self.subTest(guard=guard):
                self.assertTrue(denied(run_group(self, guard, event(roles[0]), path)))

    def test_hanging_python3_is_denied_before_the_hook_timeout(self):
        # Ein python3, das beim Start hängt (z. B. ein Versionsmanager-Shim): Der Rückfall wartet
        # höchstens 5 s und lehnt dann ab, statt in den Hook-Timeout von 10 s zu laufen.
        path = bin_dir(self, python3="sleep 20\n", tools=("sh", "cat", "sed", "sleep"))
        self.assertEqual(group("role_bash_guard.py")["hooks"][1]["timeout"], 10)
        for guard, (roles, _) in GROUPS.items():
            with self.subTest(guard=guard):
                start = time.monotonic()
                code, out = fallback(self, guard, event(roles[0]), path)
                elapsed = time.monotonic() - start
                self.assertTrue(denied([(code, out)]), out)
                self.assertLess(elapsed, 8, "Rückfall wartete %.1f s" % elapsed)

    def test_python3_with_sleep_available_is_not_cut_off(self):
        # Mit dem Wachhund (sleep im PATH): ein schnelles python3 bleibt ohne Ablehnung,
        # und der Hook endet sofort, ohne auf den Wachhund zu warten.
        path = bin_dir(self, python3="cat >/dev/null\nexit 0\n", tools=("sh", "cat", "sed", "sleep"))
        for guard, (roles, _) in GROUPS.items():
            with self.subTest(guard=guard):
                start = time.monotonic()
                self.assertEqual(fallback(self, guard, event(roles[0]), path), (0, ""))
                self.assertLess(time.monotonic() - start, 3)

    def test_working_python3_leaves_the_decision_to_the_guard(self):
        # Ein python3, das die Versionsprüfung besteht und sonst nichts tut: kein deny vom Rückfall.
        path = bin_dir(self, python3="cat >/dev/null\nexit 0\n")
        for guard, (roles, _) in GROUPS.items():
            with self.subTest(guard=guard):
                results = run_group(self, guard, event(roles[0]), path)
                self.assertEqual(results, [(0, "")] * len(results))


def fallback(tc, guard, payload, path):
    """Nur den Rückfall-Hook der Gruppe starten (der Wächter selbst darf mit echtem python3
    eigene Entscheidungen treffen); gibt (Exit, stdout)."""
    c, = [c for c in group(guard)["hooks"] if "no_python_guard.sh" in c["command"]]
    r = subprocess.run(["/bin/sh", "-c", c["command"]], input=payload, capture_output=True,
                       text=True, timeout=30,
                       env={"PATH": path, "CLAUDE_PLUGIN_ROOT": ROOT, "HOME": os.environ.get("HOME", "/")})
    return r.returncode, r.stdout


class RealPython(unittest.TestCase):
    """Die Versionsprüfung läuft mit einem echten Interpreter (Pre-Push-Review): eine falsche
    Grenze oder ein Syntaxfehler im Prüfcode würde sonst jede Rolle sperren, ohne dass ein
    Test es merkt."""

    def python3(self, sitecustomize=None):
        """python3 im PATH-Ordner, das den laufenden Interpreter startet; mit `sitecustomize`
        wird dessen Code vor dem Aufruf geladen."""
        site = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, site)
        env = ""
        if sitecustomize is not None:
            with open(os.path.join(site, "sitecustomize.py"), "w", encoding="utf-8") as f:
                f.write(sitecustomize)
            env = "PYTHONPATH='%s' " % site
        return bin_dir(self, python3="%sexec '%s' \"$@\"\n" % (env, sys.executable))

    def test_current_python3_passes_the_check(self):
        self.assertGreaterEqual(sys.version_info, (3, 9))
        path = self.python3()
        for guard, (roles, _) in GROUPS.items():
            with self.subTest(guard=guard):
                self.assertEqual(fallback(self, guard, event(roles[0]), path), (0, ""))

    def test_python3_older_than_3_9_is_denied(self):
        for version, deny in (((3, 8, 18), True), ((3, 9, 0), False), ((2, 7, 18), True)):
            path = self.python3("import sys\nsys.version_info = %r\n" % (version + ("final", 0),))
            for guard, (roles, _) in GROUPS.items():
                with self.subTest(guard=guard, version=version):
                    code, out = fallback(self, guard, event(roles[0]), path)
                    self.assertEqual(code, 0)
                    self.assertEqual(denied([(code, out)]), deny, out)


if __name__ == "__main__":
    unittest.main()
