"""Prüft die Warnung von `slickfab-run`, wenn das installierte Plugin älter ist als das Repo.

Claude Code legt eine Kopie des Plugins im Cache ab und vermerkt sie in
`~/.claude/plugins/installed_plugins.json`. Die Tests legen diese Datei synthetisch unter dem
Test-HOME an (`Env` setzt HOME auf einen Wegwerf-Ordner), dazu eine Kopie von `agents/`,
`skills/` und `hooks/` als installierten Stand. `hc` ist wie in test_slickfab_run ersetzt.
"""
import importlib.util
from importlib.machinery import SourceFileLoader
import json
import os
import shutil
import unittest
from unittest import mock

from test_slickfab_run import DISPATCH, REPO, Env

UPDATE = "claude plugin marketplace update slickfab"
UPDATE2 = "claude plugin update slickfab@slickfab"
START = ["implementer", "impl-1", None, "-", "Baue es."]


def repo_version():
    with open(os.path.join(REPO, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def older(version):
    """Eine Version, die sicher kleiner ist als `version` (Patch, sonst Minor, sonst Major runter)."""
    parts = [int(p) for p in version.split(".")]
    for i in (2, 1, 0):
        if parts[i] > 0:
            parts[i] -= 1
            parts[i + 1:] = [99] * (2 - i)
            return ".".join(map(str, parts))
    raise AssertionError("Repo-Version 0.0.0 hat keinen Vorgänger")


def newer(version):
    major, minor, _ = (int(p) for p in version.split("."))
    return "%d.%d.0" % (major, minor + 1)


class Base(unittest.TestCase):
    def setUp(self):
        self.e = Env(self)
        self.plugins = os.path.join(self.e.tmp, ".claude", "plugins")
        os.makedirs(self.plugins)
        self.index = os.path.join(self.plugins, "installed_plugins.json")

    # --- Hilfen -------------------------------------------------------------------------
    def install_copy(self, name="copy"):
        """Kopiert agents/, skills/ und hooks/ des Repos als installierten Plugin-Stand."""
        path = os.path.join(self.e.tmp, "cache", name)
        for d in ("agents", "skills", "hooks"):
            shutil.copytree(os.path.join(REPO, d), os.path.join(path, d),
                            ignore=shutil.ignore_patterns("__pycache__"))
        return path

    def write_index(self, version, install_path, scope="user", extra=None, key="slickfab@slickfab"):
        entry = {"scope": scope, "installPath": install_path, "version": version,
                 "gitCommitSha": "0123456789abcdef0123456789abcdef01234567"}
        entry.update(extra or {})
        self.write_raw(json.dumps({"version": 2, "plugins": {key: [entry]}}))

    def write_raw(self, text):
        with open(self.index, "w", encoding="utf-8") as f:
            f.write(text)

    def start(self, *opts, extra=None, folder=None):
        folder = folder or self.e.work
        args = list(opts) + [a if a is not None else folder for a in START]
        return self.e.run(args, extra=extra)

    def assert_started(self, res):
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(os.path.exists(self.e.log), "hc wurde nicht aufgerufen")
        self.assertNotIn("Traceback", res.stderr)

    def assert_no_warning(self, res):
        self.assertNotIn("veraltet", res.stderr)
        self.assertNotIn(UPDATE, res.stderr)

    def assert_stale_warning(self, res, *words):
        self.assertIn("WARNUNG", res.stderr)
        self.assertIn("veraltet", res.stderr)
        self.assertIn(UPDATE, res.stderr)
        self.assertIn(UPDATE2, res.stderr)
        for w in words:
            self.assertIn(w, res.stderr)

class PluginVersion(Base):
    # --- aktuell ------------------------------------------------------------------------
    def test_current_plugin_starts_without_warning(self):
        self.write_index(repo_version(), self.install_copy())
        for opts in ((), ("--strict",)):
            with self.subTest(opts=opts):
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                res = self.start(*opts)
                self.assert_started(res)
                self.assert_no_warning(res)

    def test_pycache_and_ds_store_do_not_count_as_content(self):
        path = self.install_copy()
        os.makedirs(os.path.join(path, "hooks", "__pycache__"))
        with open(os.path.join(path, "hooks", "__pycache__", "x.cpython-39.pyc"), "wb") as f:
            f.write(b"\0\1")
        with open(os.path.join(path, "skills", ".DS_Store"), "wb") as f:
            f.write(b"\0")
        self.write_index(repo_version(), path)
        res = self.start("--strict")
        self.assert_started(res)
        self.assert_no_warning(res)

    # --- veraltete Version --------------------------------------------------------------
    def test_older_version_warns_with_update_command_and_still_starts(self):
        old = older(repo_version())
        self.write_index(old, self.install_copy())
        res = self.start()
        self.assert_started(res)
        self.assert_stale_warning(res, old, repo_version(), "0123456")

    def test_older_version_with_strict_aborts_before_hc(self):
        old = older(repo_version())
        self.write_index(old, self.install_copy())
        res = self.start("--strict")
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assert_stale_warning(res, old)
        self.assertFalse(os.path.exists(self.e.log), "hc trotz --strict aufgerufen")
        self.assertNotIn("Traceback", res.stderr)

    def test_older_version_counts_even_without_cache_folder(self):
        # Die Version allein belegt den Altstand; der fehlende Cache-Ordner ändert daran nichts.
        self.write_index(older(repo_version()), os.path.join(self.e.tmp, "weg"))
        res = self.start("--strict")
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assertFalse(os.path.exists(self.e.log))

    def test_versions_compare_as_numbers_not_text(self):
        # "0.10.0" ist neuer als "0.9.0"; als Text wäre es kleiner.
        self.write_index("0.10.0", self.install_copy())
        with mock_repo_version(self, "0.9.0") as extra:
            res = self.start("--strict", extra=extra)
        self.assert_started(res)
        self.assert_no_warning(res)

    def test_newer_installed_version_is_only_a_note(self):
        self.write_index(newer(repo_version()), self.install_copy())
        res = self.start("--strict")
        self.assert_started(res)
        self.assert_no_warning(res)
        self.assertIn("neuer", res.stderr)

    # --- gleiche Version, anderer Inhalt -----------------------------------------------
    def test_same_version_other_content_warns(self):
        for d, name in (("agents", "implementer.md"), ("skills", os.path.join("implement", "SKILL.md")),
                        ("hooks", None)):
            with self.subTest(folder=d):
                path = self.install_copy(d)
                if name is None:
                    name = sorted(n for n in os.listdir(os.path.join(path, d))
                                  if os.path.isfile(os.path.join(path, d, n)))[0]
                with open(os.path.join(path, d, name), "a", encoding="utf-8") as f:
                    f.write("\n# alter Stand\n")
                self.write_index(repo_version(), path)
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                res = self.start()
                self.assert_started(res)
                self.assert_stale_warning(res, "Inhalt")
                res = self.start("--strict")
                self.assertEqual(res.returncode, 3, res.stderr)

    def test_missing_or_extra_file_in_cache_counts_as_other_content(self):
        path = self.install_copy()
        os.remove(os.path.join(path, "agents", "implementer.md"))
        self.write_index(repo_version(), path)
        self.assert_stale_warning(self.start(), "Inhalt")
        path = self.install_copy("extra")
        with open(os.path.join(path, "skills", "alt.md"), "w", encoding="utf-8") as f:
            f.write("weg\n")
        self.write_index(repo_version(), path)
        self.assert_stale_warning(self.start(), "Inhalt")

    def test_same_version_without_cache_folder_is_a_hint_not_an_abort(self):
        self.write_index(repo_version(), os.path.join(self.e.tmp, "weg"))
        res = self.start("--strict")
        self.assert_started(res)
        self.assertIn("nicht prüfbar", res.stderr)
        self.assertIn("Cache-Ordner", res.stderr)

    # --- fehlende oder kaputte Datei ---------------------------------------------------
    def test_missing_index_is_a_clear_hint_and_never_aborts(self):
        for opts in ((), ("--strict",)):
            with self.subTest(opts=opts):
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                res = self.start(*opts)
                self.assert_started(res)
                self.assertIn("nicht prüfbar", res.stderr)
                self.assertIn("installed_plugins.json fehlt", res.stderr)

    def test_broken_index_is_a_hint_and_never_aborts(self):
        # Je Eingabe der Grund, den die Meldung nennen muss; sonst fällt eine vertauschte oder
        # verschluckte Meldung nicht auf.
        cases = (
            ("{kaputt", "installed_plugins.json nicht lesbar"),
            ("", "installed_plugins.json nicht lesbar"),
            ("\udcff", "installed_plugins.json nicht lesbar"),
            ("[]", "hat kein Feld plugins"),
            ('{"plugins": []}', "hat kein Feld plugins"),
            ('{"plugins": {"slickfab@slickfab": {}}}', "Eintrag slickfab@slickfab ist keine Liste"),
            ('{"plugins": {"slickfab@slickfab": ["x"]}}', "Eintrag slickfab@slickfab ist kein Objekt"),
            ('{"plugins": {"slickfab@slickfab": [{"version": 3, "installPath": null}]}}',
             "Version 3 von slickfab@slickfab nicht lesbar"),
        )
        for text, reason in cases:
            with self.subTest(text=text):
                with open(self.index, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(text)
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                res = self.start("--strict")
                self.assert_started(res)
                self.assertIn("nicht prüfbar", res.stderr)
                self.assertIn(reason, res.stderr)

    def test_index_that_crashes_the_reader_is_a_hint_with_the_error_name(self):
        # Ein unerwarteter Fehler landet im Sammelfall und nennt den Fehlertyp, statt den Start zu
        # stoppen. Auslöser: "²" besteht isdigit(), aber int() wirft ValueError. Das ist in jeder
        # Python-Version gleich; tief verschachteltes JSON war es nicht (neuere Parser werfen dort
        # keinen RecursionError mehr, sondern einen gewöhnlichen Lesefehler).
        self.write_index("0.\u00b2.0", self.install_copy())
        res = self.start("--strict")
        self.assert_started(res)
        self.assertIn("Plugin-Stand nicht prüfbar: ValueError: invalid literal for int()", res.stderr)

    # --- Repo nicht lesbar ---------------------------------------------------------------
    def test_unreadable_repo_is_a_hint_with_its_reason(self):
        # Je kaputtem Repo (SLICKFAB_PLUGIN_REPO) der Grund, den die Meldung nennen muss.
        cases = (
            ("plugin.json fehlt", None, False, "plugin.json nicht lesbar ("),
            ("plugin.json kaputt", "{kaputt", False, "plugin.json nicht lesbar ("),
            ("Version unlesbar", '{"version": "vier"}', False, "plugin.json nicht lesbar: 'vier'"),
            ("kein Objekt", "[]", False, "plugin.json nicht lesbar: None"),
            ("Inhalt unlesbar", None, True, "agents/, skills/ oder hooks/ in "),
        )
        self.write_index(repo_version(), self.install_copy())
        for name, plugin_json, dangling, reason in cases:
            with self.subTest(name):
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                extra = fake_repo(self, name, plugin_json, dangling)
                res = self.start("--strict", extra=extra)
                self.assert_started(res)
                self.assertIn("Plugin-Stand nicht prüfbar: ", res.stderr)
                self.assertIn(reason, res.stderr)

    def test_unreadable_version_string_is_a_hint(self):
        self.write_index("vier", self.install_copy())
        res = self.start("--strict")
        self.assert_started(res)
        self.assertIn("nicht prüfbar", res.stderr)

    def test_plugin_not_installed_is_a_hint(self):
        self.write_index("9.9.9", self.install_copy(), key="anderes@markt")
        res = self.start("--strict")
        self.assert_started(res)
        self.assertIn("nicht installiert", res.stderr)

    # --- welcher Eintrag zählt ---------------------------------------------------------
    def test_other_marketplace_name_is_found_and_named_in_command(self):
        self.write_index(older(repo_version()), self.install_copy(), key="slickfab@eigen")
        res = self.start()
        self.assert_started(res)
        self.assertIn("claude plugin marketplace update eigen", res.stderr)
        self.assertIn("claude plugin update slickfab@eigen", res.stderr)

    def test_project_entry_of_other_folder_is_ignored(self):
        other = os.path.join(self.e.tmp, "anderes-projekt")
        os.makedirs(other)
        self.write_index(older(repo_version()), self.install_copy(), scope="project",
                         extra={"projectPath": other})
        res = self.start("--strict")
        self.assert_started(res)
        self.assert_no_warning(res)

    def test_project_entry_of_start_folder_counts(self):
        self.write_index(older(repo_version()), self.install_copy(), scope="project",
                         extra={"projectPath": self.e.work})
        res = self.start("--strict")
        self.assertEqual(res.returncode, 3, res.stderr)

    def test_local_entry_of_other_folder_is_ignored(self):
        other = os.path.join(self.e.tmp, "anderes-projekt")
        os.makedirs(other)
        self.write_index(older(repo_version()), self.install_copy(), scope="local",
                         extra={"projectPath": other})
        res = self.start("--strict")
        self.assert_started(res)
        self.assert_no_warning(res)

    def test_local_entry_of_start_folder_counts(self):
        self.write_index(older(repo_version()), self.install_copy(), scope="local",
                         extra={"projectPath": self.e.work})
        res = self.start("--strict")
        self.assertEqual(res.returncode, 3, res.stderr)

    def test_project_entry_counts_in_subfolder_of_project_path(self):
        sub = os.path.join(self.e.work, "unter", "ordner")
        os.makedirs(sub)
        self.write_index(older(repo_version()), self.install_copy(), scope="project",
                         extra={"projectPath": self.e.work})
        res = self.start("--strict", folder=sub)
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assertFalse(os.path.exists(self.e.log), "hc trotz --strict aufgerufen")

    def test_project_entry_ignores_sibling_folder_with_same_prefix(self):
        # projectPath ".../work" darf ".../work-alt" nicht einschließen: Die Grenze ist der
        # Pfadtrenner, nicht der Textanfang.
        sibling = self.e.work + "-alt"
        os.makedirs(sibling)
        for scope in ("project", "local"):
            with self.subTest(scope=scope):
                if os.path.exists(self.e.log):
                    os.remove(self.e.log)
                self.write_index(older(repo_version()), self.install_copy(scope), scope=scope,
                                 extra={"projectPath": self.e.work})
                res = self.start("--strict", folder=sibling)
                self.assert_started(res)
                self.assert_no_warning(res)

    def test_claude_config_dir_is_honoured(self):
        conf = os.path.join(self.e.tmp, "eigene-config")
        os.makedirs(os.path.join(conf, "plugins"))
        self.write_index(repo_version(), self.install_copy())   # unter HOME: aktuell
        shutil.move(self.index, os.path.join(conf, "plugins", "installed_plugins.json"))
        self.write_index(older(repo_version()), self.install_copy("alt"))  # unter HOME: veraltet
        res = self.start("--strict", extra={"CLAUDE_CONFIG_DIR": conf})
        self.assert_started(res)
        self.assert_no_warning(res)

    # --- Aufruf ------------------------------------------------------------------------
    def test_strict_twice_is_a_usage_error(self):
        res = self.start("--strict", "--strict")
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertFalse(os.path.exists(self.e.log))

    def test_strict_combines_with_other_options(self):
        self.write_index(repo_version(), self.install_copy())
        res = self.start("--model", "sonnet", "--strict", "--effort", "high")
        self.assert_started(res)
        argv = self.e.call()
        self.assertNotIn("--strict", argv)
        self.assertEqual(argv[argv.index("--model") + 1], "sonnet")


class DispatcherStart(Base):
    """Der Dispatcher startet Rollen über slickfab-run; die Warnung muss in seinem Log landen."""

    def start_via_dispatcher(self):
        loader = SourceFileLoader("dispatch_plugin_version", DISPATCH)
        cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(cli)
        ctx = mock.Mock(cfg={"timeout": 5})
        # clear=True: CLAUDE_CONFIG_DIR oder SLICKFAB_PLUGIN_REPO der Umgebung dürfen den Test nicht lenken.
        with mock.patch.dict(os.environ, self.e.env(), clear=True), mock.patch.object(cli, "call_ok"):
            cli.start_role(ctx, {}, "implementer", "start", self.e.work, "Baue es.", "")
        self.assertTrue(os.path.exists(self.e.log), "hc wurde nicht aufgerufen")
        return "\n".join(str(c.args[0]) for c in ctx.log.call_args_list)

    def test_stale_plugin_warning_reaches_dispatcher_log(self):
        old = older(repo_version())
        self.write_index(old, self.install_copy())
        logged = self.start_via_dispatcher()
        self.assertIn("WARNUNG", logged)
        self.assertIn(old, logged)
        self.assertIn(UPDATE2, logged)

    def test_unreadable_index_hint_reaches_dispatcher_log(self):
        logged = self.start_via_dispatcher()
        self.assertIn("nicht prüfbar", logged)

    def test_current_plugin_adds_nothing_to_dispatcher_log(self):
        self.write_index(repo_version(), self.install_copy())
        logged = self.start_via_dispatcher()
        self.assertNotIn("Plugin", logged)


class ReleaseChecklist(unittest.TestCase):
    def test_release_checklist_updates_the_local_plugin_after_the_release(self):
        with open(os.path.join(REPO, "docs", "releasing.md"), encoding="utf-8") as f:
            text = f.read()
        checklist = text[text.index("## Checklist"):text.index("## Notes")]
        steps = [line for line in checklist.splitlines() if line.startswith("- [ ]")]
        last = checklist[checklist.index(steps[-1]):]
        # Der Schritt steht nach dem Release (nach `gh release create`), als letzter Punkt.
        self.assertIn("gh release create", checklist[:checklist.index(steps[-1])])
        self.assertIn("`%s`" % UPDATE, last)
        self.assertIn("`%s`" % UPDATE2, last)


def fake_repo(test, name, plugin_json, dangling):
    """Schein-Repo für die Lesefehler: `plugin_json` None lässt die Datei weg, sonst ist es ihr
    Text; `dangling` mit gültiger Version legt in agents/ einen Link ins Leere an."""
    root = os.path.join(test.e.tmp, "repo-" + name.replace(" ", "-"))
    os.makedirs(os.path.join(root, ".claude-plugin"))
    for d in ("agents", "skills", "hooks"):
        shutil.copytree(os.path.join(REPO, d), os.path.join(root, d),
                        ignore=shutil.ignore_patterns("__pycache__"))
    if dangling:
        plugin_json = json.dumps({"name": "slickfab", "version": repo_version()})
        os.symlink(os.path.join(root, "gibt-es-nicht"), os.path.join(root, "agents", "weg.md"))
    if plugin_json is not None:
        with open(os.path.join(root, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
            f.write(plugin_json)
    return {"SLICKFAB_PLUGIN_REPO": root}


class mock_repo_version:
    """Legt ein Schein-Repo mit eigener plugin.json an; `SLICKFAB_PLUGIN_REPO` zeigt darauf."""

    def __init__(self, test, version):
        self.test, self.version = test, version

    def __enter__(self):
        root = os.path.join(self.test.e.tmp, "repo")
        os.makedirs(os.path.join(root, ".claude-plugin"))
        for d in ("agents", "skills", "hooks"):
            shutil.copytree(os.path.join(REPO, d), os.path.join(root, d),
                            ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(root, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
            json.dump({"name": "slickfab", "version": self.version}, f)
        return {"SLICKFAB_PLUGIN_REPO": root}

    def __exit__(self, *exc):
        return False


if __name__ == "__main__":
    unittest.main()
