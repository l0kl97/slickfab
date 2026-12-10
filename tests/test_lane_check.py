"""Prüft `runtime/herdr/slickfab-lane` (Bahn-Messung eines PRs) über die Befehlszeile.

`gh` ist die Systemgrenze und wird durch ein kleines Skript im PATH ersetzt, das eine
vorbereitete Antwort von `gh pr view --json additions,deletions,files` bzw. der REST-Dateiliste
(`gh api …/files`, für den alten Pfad einer Umbenennung) ausgibt und seinen Aufruf protokolliert. Die erwarteten Grenzen (3 Dateien, 150 Zeilen, Größe S) kommen aus der
Spec „Fast Lane“, nicht aus dem Modul. Kein Netz, kein echtes gh.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "runtime", "herdr", "slickfab-lane")

FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_GH_LOG"
if [ "$1" = api ]; then
  [ "$FAKE_GH_MODE" = api-fail ] && { echo "HTTP 404: Not Found" >&2; exit 1; }
  cat "$FAKE_GH_API"; exit 0
fi
case "$FAKE_GH_MODE" in
  fail) echo "GraphQL: Could not resolve to a PullRequest with the number of 12." >&2; exit 1 ;;
  slow) sleep 5 ;;
esac
cat "$FAKE_GH_JSON"
"""


# Startet das Skript mit eingeschaltetem Schalter lane_mech: Modelltabelle laden, Schalter setzen,
# dann das Skript als __main__ ausführen. Es importiert dieselbe, schon geladene Tabelle.
MECH_ON = """import os, runpy, sys
script = sys.argv[1]
sys.path.insert(0, os.path.dirname(script))
import slickfab_models
slickfab_models.SWITCHES["lane_mech"] = True
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
"""


def pr(files, extra=None):
    """files: Liste (Pfad, Zugänge, Abgänge); Summen wie bei gh."""
    data = {"additions": sum(f[1] for f in files), "deletions": sum(f[2] for f in files),
            "files": [{"path": p, "additions": a, "deletions": d} for p, a, d in files]}
    data.update(extra or {})
    return data


class Env:
    def __init__(self, test, with_gh=True):
        self.tmp = tempfile.mkdtemp(prefix="slickfab-lane-")
        test.addCleanup(shutil.rmtree, self.tmp, True)
        self.bin = os.path.join(self.tmp, "bin")
        os.mkdir(self.bin)
        self.log = os.path.join(self.tmp, "gh.log")
        self.json = os.path.join(self.tmp, "pr.json")
        self.api = os.path.join(self.tmp, "files.json")
        self.rest([])
        if with_gh:
            path = os.path.join(self.bin, "gh")
            with open(path, "w") as f:
                f.write(FAKE_GH)
            os.chmod(path, 0o755)

    def answer(self, data):
        with open(self.json, "w") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def rest(self, data):
        with open(self.api, "w") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def run(self, *args, mode="ok", mech=False, only_fake_bin=False):
        # Das falsche gh braucht cat und sleep aus /usr/bin:/bin. Ohne falsches gh (only_fake_bin)
        # bleibt PATH beim leeren Fake-Verzeichnis: auf CI-Runnern liegt ein echtes gh in /usr/bin.
        path = self.bin if only_fake_bin else self.bin + os.pathsep + "/usr/bin:/bin"
        env = {"PATH": path, "HOME": self.tmp,
               "FAKE_GH_LOG": self.log, "FAKE_GH_JSON": self.json, "FAKE_GH_API": self.api,
               "FAKE_GH_MODE": mode}
        cmd = [sys.executable, "-c", MECH_ON, SCRIPT] if mech else [sys.executable, SCRIPT]
        return subprocess.run(cmd + list(args), env=env, cwd=self.tmp,
                              capture_output=True, text=True, timeout=60)

    def gh_calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()


SMALL = [("docs/a.md", 10, 2), ("README.md", 5, 0)]


class Case(unittest.TestCase):
    def measure(self, files_or_data, labels="S,lane:fast", mode="ok", pr_number="12", rest=None, mech=False):
        e = Env(self)
        e.answer(pr(files_or_data) if isinstance(files_or_data, list) else files_or_data)
        if rest is None and isinstance(files_or_data, list):
            rest = [{"filename": f[0], "status": "modified"} for f in files_or_data]
        e.rest(rest if rest is not None else [])
        res = e.run(pr_number, "--labels", labels, mode=mode, mech=mech)
        return e, res

    def assert_fits(self, res, line):
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout, line + "\n")

    def assert_fails(self, res, line):
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertEqual(res.stdout, line + "\n")


class Fits(Case):
    def test_small_pr_fits_and_asks_gh_for_counts_and_old_paths(self):
        e, res = self.measure(SMALL)
        self.assert_fits(res, "passt (lane:fast): 2 Dateien, 17 Zeilen, keine sensiblen Pfade")
        self.assertEqual(e.gh_calls(), ["pr view 12 --json additions,deletions,files",
                                        "api repos/{owner}/{repo}/pulls/12/files?per_page=100"])

    def test_label_order_and_spaces_do_not_matter(self):
        _, res = self.measure(SMALL, labels=" lane:fast , S ")
        self.assert_fits(res, "passt (lane:fast): 2 Dateien, 17 Zeilen, keine sensiblen Pfade")


class Files(Case):
    def test_three_files_fit(self):
        _, res = self.measure([("a.md", 1, 0), ("b.md", 1, 0), ("c.md", 1, 0)])
        self.assert_fits(res, "passt (lane:fast): 3 Dateien, 3 Zeilen, keine sensiblen Pfade")

    def test_four_files_do_not_fit(self):
        _, res = self.measure([("a.md", 1, 0), ("b.md", 1, 0), ("c.md", 1, 0), ("d.md", 1, 0)])
        self.assert_fails(res, "passt nicht (lane:fast): 4 Dateien (höchstens 3)")


class Lines(Case):
    def test_150_lines_fit_additions_and_deletions_count_together(self):
        _, res = self.measure([("a.py", 100, 50)])
        self.assert_fits(res, "passt (lane:fast): 1 Datei, 150 Zeilen, keine sensiblen Pfade")

    def test_151_lines_do_not_fit(self):
        _, res = self.measure([("a.py", 100, 51)])
        self.assert_fails(res, "passt nicht (lane:fast): 151 Zeilen (höchstens 150)")

    def test_deletions_alone_count(self):
        _, res = self.measure([("a.py", 0, 151)])
        self.assert_fails(res, "passt nicht (lane:fast): 151 Zeilen (höchstens 150)")


class SensitivePaths(Case):
    def test_sensitive_paths_of_the_dispatcher_do_not_fit(self):
        _, res = self.measure([("skills/review/SKILL.md", 1, 0), ("src/auth/login.ts", 1, 0)])
        self.assert_fails(res, "passt nicht (lane:fast): sensible Pfade: skills/review/SKILL.md, src/auth/login.ts")

    def test_model_table_itself_is_sensitive(self):
        _, res = self.measure([("runtime/herdr/slickfab_models.py", 1, 0)])
        self.assert_fails(res, "passt nicht (lane:fast): sensible Pfade: runtime/herdr/slickfab_models.py")

    def test_lane_script_itself_is_sensitive(self):
        # Das Mess-Skript entscheidet, ob ein PR seine Bahn behält: ein PR daran darf nie in die Fast Lane
        _, res = self.measure([("runtime/herdr/slickfab-lane", 1, 0)])
        self.assert_fails(res, "passt nicht (lane:fast): sensible Pfade: runtime/herdr/slickfab-lane")

    def test_rename_out_of_a_sensitive_path_counts_the_old_path(self):
        rest = [{"filename": "src/session.ts", "previous_filename": "src/auth/session.ts", "status": "renamed"}]
        _, res = self.measure([("src/session.ts", 0, 0)], rest=rest)
        self.assert_fails(res, "passt nicht (lane:fast): sensible Pfade: src/auth/session.ts")

    def test_rename_between_ordinary_paths_fits(self):
        rest = [{"filename": "docs/b.md", "previous_filename": "docs/a.md", "status": "renamed"}]
        _, res = self.measure([("docs/b.md", 1, 0)], rest=rest)
        self.assert_fits(res, "passt (lane:fast): 1 Datei, 1 Zeile, keine sensiblen Pfade")

    def test_rename_without_old_path_does_not_fit(self):
        for entry in ({"filename": "src/session.ts", "status": "renamed"},
                      {"filename": "src/session.ts", "previous_filename": "", "status": "renamed"}):
            with self.subTest(entry=entry):
                _, res = self.measure([("src/session.ts", 0, 0)], rest=[entry])
                self.assert_fails(res, "passt nicht (lane:fast): Dateiliste von gh unlesbar")

    def test_unreadable_file_list_does_not_fit(self):
        for rest in ("kein json", {"filename": "a.md"}, ["a.md"]):
            with self.subTest(rest=rest):
                _, res = self.measure(SMALL, rest=rest)
                self.assert_fails(res, "passt nicht (lane:fast): Dateiliste von gh unlesbar")

    def test_ordinary_test_file_is_not_sensitive(self):
        _, res = self.measure([("tests/test_models.py", 1, 0), ("skills/tickets/SKILL.md", 1, 0)])
        self.assert_fits(res, "passt (lane:fast): 2 Dateien, 2 Zeilen, keine sensiblen Pfade")


class TicketLabels(Case):
    def test_size_other_than_s_does_not_fit_fast(self):
        _, res = self.measure(SMALL, labels="M,lane:fast")
        self.assert_fails(res, "passt nicht (lane:fast): Größe M statt S")

    def test_missing_size_does_not_fit_fast(self):
        _, res = self.measure(SMALL, labels="lane:fast")
        self.assert_fails(res, "passt nicht (lane:fast): keine Größe (verlangt: S)")

    def test_one_way_door_does_not_fit(self):
        _, res = self.measure(SMALL, labels="S,lane:fast,door:one-way")
        self.assert_fails(res, "passt nicht (lane:fast): door:one-way")

    def test_all_reasons_are_named_together(self):
        files = [("a.md", 40, 0), ("b.md", 40, 0), ("c.md", 40, 0), (".github/workflows/ci.yml", 40, 0)]
        _, res = self.measure(files, labels="M,lane:fast,door:one-way")
        self.assert_fails(res, "passt nicht (lane:fast): Größe M statt S; door:one-way; 4 Dateien (höchstens 3); "
                               "160 Zeilen (höchstens 150); sensible Pfade: .github/workflows/ci.yml")


class NoLane(Case):
    def test_missing_lane_label_does_not_fit_and_asks_no_gh(self):
        e, res = self.measure(SMALL, labels="S")
        self.assert_fails(res, "passt nicht: kein Bahn-Label (lane:fast oder lane:mech)")
        self.assertEqual(e.gh_calls(), [])

    def test_empty_labels(self):
        e, res = self.measure(SMALL, labels="")
        self.assert_fails(res, "passt nicht: kein Bahn-Label (lane:fast oder lane:mech)")
        self.assertEqual(e.gh_calls(), [])

    def test_two_lane_labels_do_not_fit(self):
        e, res = self.measure(SMALL, labels="S,lane:mech,lane:fast")
        self.assert_fails(res, "passt nicht: mehrere Bahn-Labels: lane:fast, lane:mech")
        self.assertEqual(e.gh_calls(), [])

    def test_mech_lane_is_not_enabled_yet(self):
        e, res = self.measure(SMALL, labels="S,lane:mech")
        self.assert_fails(res, "passt nicht: lane:mech ist noch nicht freigeschaltet (Schalter lane_mech)")
        self.assertEqual(e.gh_calls(), [])


class MechLane(Case):
    """lane:mech mit eingeschaltetem Schalter: gleiche Grenzen wie fast (Ruling), aber keine Größe."""

    def measure_mech(self, files, labels="lane:mech"):
        return self.measure(files, labels=labels, mech=True)

    def test_switch_on_mech_fits_without_size(self):
        e, res = self.measure_mech(SMALL)
        self.assert_fits(res, "passt (lane:mech): 2 Dateien, 17 Zeilen, keine sensiblen Pfade")
        self.assertEqual(e.gh_calls(), ["pr view 12 --json additions,deletions,files",
                                        "api repos/{owner}/{repo}/pulls/12/files?per_page=100"])

    def test_mech_fits_with_any_size(self):
        for size in ("S", "M", "L"):
            with self.subTest(size=size):
                _, res = self.measure_mech(SMALL, labels=size + ",lane:mech")
                self.assert_fits(res, "passt (lane:mech): 2 Dateien, 17 Zeilen, keine sensiblen Pfade")

    def test_mech_three_files_and_150_lines_fit(self):
        _, res = self.measure_mech([("a.md", 50, 0), ("b.md", 50, 0), ("c.md", 0, 50)])
        self.assert_fits(res, "passt (lane:mech): 3 Dateien, 150 Zeilen, keine sensiblen Pfade")

    def test_mech_four_files_do_not_fit(self):
        _, res = self.measure_mech([("a.md", 1, 0), ("b.md", 1, 0), ("c.md", 1, 0), ("d.md", 1, 0)])
        self.assert_fails(res, "passt nicht (lane:mech): 4 Dateien (höchstens 3)")

    def test_mech_151_lines_do_not_fit(self):
        _, res = self.measure_mech([("a.md", 100, 51)])
        self.assert_fails(res, "passt nicht (lane:mech): 151 Zeilen (höchstens 150)")

    def test_mech_sensitive_path_does_not_fit(self):
        _, res = self.measure_mech([("skills/review/SKILL.md", 1, 1)])
        self.assert_fails(res, "passt nicht (lane:mech): sensible Pfade: skills/review/SKILL.md")

    def test_mech_one_way_door_does_not_fit(self):
        _, res = self.measure_mech(SMALL, labels="lane:mech,door:one-way")
        self.assert_fails(res, "passt nicht (lane:mech): door:one-way")

    def test_mech_and_fast_together_still_do_not_fit(self):
        e, res = self.measure_mech(SMALL, labels="S,lane:mech,lane:fast")
        self.assert_fails(res, "passt nicht: mehrere Bahn-Labels: lane:fast, lane:mech")
        self.assertEqual(e.gh_calls(), [])


class GhErrors(Case):
    def test_gh_exit_code_does_not_fit(self):
        _, res = self.measure(SMALL, mode="fail")
        self.assert_fails(res, "passt nicht (lane:fast): gh pr view 12 scheiterte (Exit 1): "
                               "GraphQL: Could not resolve to a PullRequest with the number of 12.")

    def test_file_list_error_does_not_fit(self):
        _, res = self.measure(SMALL, mode="api-fail")
        self.assert_fails(res, "passt nicht (lane:fast): gh api Dateiliste PR 12 scheiterte (Exit 1): HTTP 404: Not Found")

    def test_gh_missing_does_not_fit(self):
        e = Env(self, with_gh=False)
        res = e.run("12", "--labels", "S,lane:fast", only_fake_bin=True)
        self.assert_fails(res, "passt nicht (lane:fast): gh nicht gefunden")

    def test_gh_too_slow_does_not_fit(self):
        e = Env(self)
        e.answer(pr(SMALL))
        res = e.run("12", "--labels", "S,lane:fast", "--timeout", "1", mode="slow")
        self.assert_fails(res, "passt nicht (lane:fast): gh pr view 12 antwortete nicht in 1 s")

    def test_unreadable_answer_does_not_fit(self):
        _, res = self.measure("kein json")
        self.assert_fails(res, "passt nicht (lane:fast): Antwort von gh unlesbar")

    def test_answer_without_fields_does_not_fit(self):
        for data in ({"additions": 1, "deletions": 0}, {"additions": "1", "deletions": 0, "files": []},
                     {"additions": 1, "deletions": 0, "files": [{"additions": 1}]}, "[]", "null"):
            with self.subTest(data=data):
                _, res = self.measure(data)
                self.assert_fails(res, "passt nicht (lane:fast): Antwort von gh unlesbar")


class Usage(unittest.TestCase):
    def assert_usage(self, *args):
        e = Env(self)
        res = e.run(*args)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertIn("Aufruf: slickfab-lane <pr-nummer> --labels <label,label,...> [--timeout <sek>]", res.stderr)
        self.assertEqual(e.gh_calls(), [])

    def test_wrong_calls_are_refused(self):
        for args in ((), ("12",), ("--labels", "S,lane:fast"), ("abc", "--labels", "S,lane:fast"),
                     ("0", "--labels", "S"), ("-1", "--labels", "S"), ("12", "--labels"),
                     ("12", "--labels", "S", "--timeout", "0"), ("12", "--labels", "S", "--timeout", "x"),
                     ("12", "13", "--labels", "S"), ("12", "--labels", "S", "--labels", "M"),
                     ("12", "--labels", "S", "--other")):
            with self.subTest(args=args):
                self.assert_usage(*args)


if __name__ == "__main__":
    unittest.main()
