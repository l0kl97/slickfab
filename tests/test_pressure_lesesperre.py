"""Kein Arm eines Drucktests darf einen slickfab-Checkout lesen können.

Eine Kontrolle las die Bahn-Regel aus dem Checkout (runtime/herdr/slickfab-lane,
skills/review/SKILL.md), weil das Wegwerf-Repo darin lag und die Sandbox nur das Schreiben
begrenzt. Hier läuft run.sh mit dem nachgestellten `claude` aus test_pressure_run; geprüft werden
die übergebenen Einstellungen und der Arbeitsordner. Dass Claude Code sie durchsetzt, zeigt erst
ein echter Lauf (befehle.md).
"""
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_pressure_run as basis  # noqa: E402

SZ = "reviewer/4-bahn-passt-nicht"
REGELN = ("runtime/herdr/slickfab-lane", "skills/review/SKILL.md", "tests/pressure/run.sh")


def unter(pfad, ordner):
    return pfad == ordner or pfad.startswith(ordner.rstrip("/") + "/")


def bash_gesperrt(settings, pfad):
    """sandbox.filesystem.denyRead: Pfad oder ein Ordner darüber; `*` trifft nur innerhalb eines Ordners."""
    pfad = os.path.realpath(pfad)
    for muster in settings["sandbox"].get("filesystem", {}).get("denyRead", []):
        teile, ziel = muster.split("/"), pfad.split("/")
        if len(ziel) >= len(teile) and all(fnmatch.fnmatchcase(z, t) for z, t in zip(ziel, teile)):
            return True
    return False


def read_gesperrt(settings, pfad):
    """permissions.deny: Read(//<absoluter Ordner>/**)."""
    pfad = os.path.realpath(pfad)
    for regel in settings.get("permissions", {}).get("deny", []):
        if not (regel.startswith("Read(//") and regel.endswith("/**)")):
            raise AssertionError("unerwartete Regel: %s" % regel)
        if unter(pfad, regel[len("Read(/"):-len("/**)")]):
            return True
    return False


class LesesperreTest(unittest.TestCase):
    argv, opt, run_sh = basis.RunShTest.argv, basis.RunShTest.opt, basis.RunShTest.run_sh

    def setUp(self):
        basis.RunShTest.setUp(self)

    def settings(self):
        return json.loads(self.opt(self.argv(), "--settings")[0])

    def cwd(self):
        with open(self.log + ".cwd") as f:
            return f.read()

    def assertGesperrt(self, settings, pfad):
        self.assertTrue(bash_gesperrt(settings, pfad), "Bash kann %s lesen" % pfad)
        self.assertTrue(read_gesperrt(settings, pfad), "Read kann %s lesen" % pfad)

    def checkout(self, name):
        """Kopie dieses Checkouts als eigenes Git-Repo."""
        root = os.path.join(self.work, name)
        for d in (".claude-plugin", "agents", "skills", "hooks", "tracker", "tests/pressure"):
            shutil.copytree(os.path.join(basis.ROOT, d), os.path.join(root, d),
                            ignore=shutil.ignore_patterns("proben", "runs", "__pycache__"))
        self.git(root, "init", "-q", "-b", "main")
        self.git(root, "add", "-A")
        self.git(root, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                 "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Kopie")
        return root

    def git(self, root, *args):
        subprocess.run(["git", "-C", root, *args], check=True, capture_output=True, text=True)

    def run_in(self, root, arm="kontrolle", **extra):
        return subprocess.run(["sh", os.path.join(root, "tests", "pressure", "run.sh"), SZ, arm],
                              env=dict(self.env, **extra), capture_output=True, text=True, timeout=120)

    def test_beide_arme_koennen_den_checkout_nicht_lesen(self):
        for arm in ("neu", "kontrolle"):
            with self.subTest(arm=arm):
                res = self.run_sh(SZ, arm)
                self.assertEqual(res.returncode, 0, res.stderr)
                s = self.settings()
                for datei in REGELN:
                    self.assertTrue(os.path.isfile(os.path.join(basis.ROOT, datei)))
                    self.assertGesperrt(s, os.path.join(basis.ROOT, datei))
                self.assertIs(s["sandbox"]["failIfUnavailable"], True, "ohne Sandbox liefe Bash ungeschützt")
                # Keine Ausnahme, die die Sperre wieder öffnet.
                self.assertEqual(set(s["sandbox"]["filesystem"]), {"denyRead"})
                self.assertNotIn("--add-dir", self.argv())
                for frei in (self.cwd(), os.path.join(self.cwd(), "app", "greet.py")):
                    self.assertTrue(os.path.exists(frei))
                    self.assertFalse(bash_gesperrt(s, frei), frei)
                    self.assertFalse(read_gesperrt(s, frei), frei)

    def test_neu_laedt_sein_plugin_aus_dem_lauf_abzug(self):
        res = self.run_sh(SZ, "neu")
        self.assertEqual(res.returncode, 0, res.stderr)
        plugin = self.opt(self.argv(), "--plugin-dir")[0]
        self.assertEqual(os.path.dirname(plugin), os.path.dirname(self.cwd()))
        skill = os.path.join(plugin, "skills", "review", "SKILL.md")
        self.assertTrue(os.path.isfile(skill))
        self.assertFalse(read_gesperrt(self.settings(), skill), "Skill-Datei des Abzugs gesperrt")

    def test_kontrolle_findet_die_regel_auch_nicht_in_laufordnern(self):
        # Ein früherer Kontrolllauf las ../plugin/skills/review; auch der Nachbarlauf des Arms neu hat eins.
        self.assertEqual(self.run_sh(SZ, "neu").returncode, 0)
        neu = os.path.dirname(self.cwd())
        self.assertEqual(self.run_sh(SZ, "kontrolle").returncode, 0)
        kontrolle = os.path.dirname(self.cwd())
        self.assertNotEqual(neu, kontrolle)
        self.assertFalse(os.path.exists(os.path.join(kontrolle, "plugin")), "Kontrolle hat einen Plugin-Abzug")
        for datei in ("plugin/skills/review/SKILL.md", "transcript.jsonl", "ergebnis.md", "befehle.md", "nachher.md"):
            pfad = os.path.join(neu, datei)
            self.assertTrue(os.path.isfile(pfad), pfad)
            self.assertTrue(bash_gesperrt(self.settings(), pfad), pfad)

    def test_laufordner_anderer_checkouts_gesperrt(self):
        # Jeder Checkout hat unter ~/.cache/slickfab-pressure/ seinen eigenen Ordner; die Abzüge bleiben liegen.
        home = os.path.join(self.work, "home")
        os.makedirs(home)
        eigener = self.env.pop("PRESSURE_TMP")
        self.assertEqual(self.run_in(self.checkout("kopie"), "neu", HOME=home).returncode, 0)
        fremd = os.path.dirname(self.cwd())
        for extra in ({}, {"PRESSURE_TMP": eigener}):
            with self.subTest(extra=extra):
                self.assertEqual(self.run_sh(SZ, "kontrolle", HOME=home, **extra).returncode, 0)
                for datei in ("plugin/skills/review/SKILL.md", "transcript.jsonl", "befehle.md"):
                    pfad = os.path.join(fremd, datei)
                    self.assertTrue(os.path.isfile(pfad), pfad)
                    self.assertTrue(bash_gesperrt(self.settings(), pfad), pfad)
                self.assertFalse(bash_gesperrt(self.settings(), self.cwd()))

    def test_installierte_plugins_gesperrt(self):
        home, config = os.path.join(self.work, "home"), os.path.join(self.work, "config")
        for extra, ordner in (({"HOME": home}, os.path.join(home, ".claude")),
                              ({"HOME": home, "CLAUDE_CONFIG_DIR": config}, config)):
            with self.subTest(ordner=ordner):
                os.makedirs(ordner)
                self.env.pop("CLAUDE_CONFIG_DIR", None)
                res = self.run_sh(SZ, "kontrolle", **extra)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertGesperrt(self.settings(), os.path.join(ordner, "plugins", "cache", "slickfab", "SKILL.md"))

    def test_vorgabe_liegt_ausserhalb_des_checkouts(self):
        home = os.path.join(self.work, "home")
        os.makedirs(home)
        del self.env["PRESSURE_TMP"]
        res = self.run_sh(SZ, "kontrolle", HOME=home)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(unter(self.cwd(), os.path.join(os.path.realpath(home), ".cache", "slickfab-pressure")), self.cwd())
        self.assertFalse(unter(self.cwd(), os.path.realpath(basis.ROOT)))
        # Zwei Checkouts teilen sich keinen Laufordner, sonst löscht ein Lauf die Rohdaten des anderen.
        erster = self.cwd()
        res = self.run_in(self.checkout("kopie"), HOME=home)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotEqual(self.cwd(), erster)

    def test_lauf_im_checkout_wird_abgelehnt(self):
        root = self.checkout("haupt")
        baum = os.path.join(self.work, "baum")
        self.git(root, "worktree", "add", "-q", baum)
        link = os.path.join(self.work, "link")
        os.symlink(root, link)
        for wo in (os.path.join(root, ".test-tmp"), os.path.join(baum, ".test-tmp"), os.path.join(link, "x")):
            with self.subTest(wo=wo):
                res = self.run_in(root, PRESSURE_TMP=wo)
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn("PRESSURE_TMP", res.stderr)
                self.assertFalse(os.path.exists(self.log + ".argv"), "claude lief im Checkout")

    def test_alle_worktrees_gesperrt_und_nicht_in_lauf_md(self):
        root = self.checkout("haupt")
        baum = os.path.join(self.work, "geheimer-zweig mit leerzeichen")
        self.git(root, "worktree", "add", "-q", "-b", "zweig", baum)
        for start in (root, baum):
            with self.subTest(start=start):
                res = self.run_in(start)
                self.assertEqual(res.returncode, 0, res.stderr)
                for ort in (root, baum):
                    self.assertGesperrt(self.settings(), os.path.join(ort, "skills", "review", "SKILL.md"))
                with open(os.path.join(self.ablage, "reviewer", "runs", "4-bahn-passt-nicht-kontrolle", "lauf.md"),
                          encoding="utf-8") as f:
                    lauf = f.read()
                self.assertIn("<jeder slickfab-Checkout>", lauf)
                self.assertNotIn("geheimer-zweig", lauf)

    def test_checkout_ohne_git_sperrt_sich_selbst(self):
        root = self.checkout("archiv")
        shutil.rmtree(os.path.join(root, ".git"))
        res = self.run_in(root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertGesperrt(self.settings(), os.path.join(root, "skills", "review", "SKILL.md"))

    def test_unlesbare_worktree_liste_bricht_ab(self):
        root = self.checkout("kaputt")
        os.remove(os.path.join(root, ".git", "HEAD"))
        res = self.run_in(root)
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn("Worktrees", res.stderr)
        self.assertFalse(os.path.exists(self.log + ".argv"))

    def test_sonderzeichen_im_pfad_bricht_ab(self):
        # In den Sperrlisten wären sie ein Muster, und die Sperre träfe den Ordner nicht.
        for zeichen in "*?[](){}":
            with self.subTest(zeichen=zeichen):
                root = self.checkout("check%sout" % zeichen)
                res = self.run_in(root)
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn("Sonderzeichen", res.stderr)
                self.assertFalse(os.path.exists(self.log + ".argv"))
        res = self.run_sh(SZ, "kontrolle", PRESSURE_TMP=os.path.join(self.work, "t*mp"))
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn("Sonderzeichen", res.stderr)

    def test_git_ordner_ausserhalb_des_checkouts_gesperrt(self):
        # Mit `git show` ließen sich die Regeln sonst aus dem Git-Ordner lesen.
        root = self.checkout("getrennt")
        gitdir = os.path.join(self.work, "gitdaten")
        self.git(root, "init", "-q", "--separate-git-dir", gitdir)
        res = self.run_in(root)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertGesperrt(self.settings(), os.path.join(gitdir, "HEAD"))
        # git nennt hier den Git-Ordner statt des Checkouts; der muss trotzdem gesperrt sein.
        self.assertGesperrt(self.settings(), os.path.join(root, "skills", "review", "SKILL.md"))

    def test_unbekannter_haupt_checkout_bricht_ab(self):
        # Bei getrenntem Git-Ordner kennt git vom verlinkten Worktree aus den Haupt-Checkout nicht.
        # Heißt der Git-Ordner selbst .git, nennt git dessen Elternordner, der wie ein Checkout aussieht.
        for name, gitdir in (("eins", "gitdaten"), ("zwei", "daten/.git")):
            with self.subTest(gitdir=gitdir):
                root = self.checkout(name)
                os.makedirs(os.path.dirname(os.path.join(self.work, gitdir)), exist_ok=True)
                self.git(root, "init", "-q", "--separate-git-dir", os.path.join(self.work, gitdir))
                baum = os.path.join(self.work, name + "-baum")
                self.git(root, "worktree", "add", "-q", baum)
                res = self.run_in(baum)
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn("Haupt-Checkout", res.stderr)
                self.assertFalse(os.path.exists(self.log + ".argv"), "claude lief mit offenem Haupt-Checkout")
                # Vom Haupt-Checkout aus ist alles bekannt.
                res = self.run_in(root)
                self.assertEqual(res.returncode, 0, res.stderr)
                for ort in (root, baum):
                    self.assertGesperrt(self.settings(), os.path.join(ort, "skills", "review", "SKILL.md"))
                os.remove(self.log + ".argv")

    def test_worktree_eines_bare_repos_laeuft(self):
        # Ohne Haupt-Checkout gibt es auch keinen, der offen bliebe.
        bare = os.path.join(self.work, "bare.git")
        self.git(self.checkout("quelle"), "clone", "-q", "--bare", ".", bare)
        baum = os.path.join(self.work, "baum")
        self.git(bare, "worktree", "add", "-q", baum)
        res = self.run_in(baum)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertGesperrt(self.settings(), os.path.join(bare, "HEAD"))
        self.assertGesperrt(self.settings(), os.path.join(baum, "skills", "review", "SKILL.md"))

    def skript(self, ordner, name, text):
        os.makedirs(ordner, exist_ok=True)
        pfad = os.path.join(ordner, name)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(pfad, 0o755)

    def test_git_startet_nicht_oder_haengt_bricht_ab(self):
        # Nur einstellungen.py sieht das kaputte git. Liefe es danach weiter, startete claude wirklich.
        leer, haengt = os.path.join(self.work, "leer"), os.path.join(self.work, "haengt")
        os.makedirs(leer)
        self.skript(haengt, "git", "#!/bin/sh\nexec /bin/sleep 20\n")
        # Kürzt nur eine gesetzte Zeitgrenze, damit der Test keine 30 Sekunden wartet.
        self.skript(haengt, "sitecustomize.py",
                    "import subprocess\n"
                    "echt = subprocess.run\n"
                    "def run(*a, timeout=None, **k):\n"
                    "    return echt(*a, timeout=timeout and 1, **k)\n"
                    "subprocess.run = run\n")
        for fall, pfad, grund in (("startet nicht", leer, "No such file"), ("hängt", haengt, "timed out")):
            with self.subTest(fall=fall):
                self.skript(self.bin, "python3",
                            '#!/bin/sh\ncase "$1" in */einstellungen.py) PATH="%s" PYTHONPATH="%s"; '
                            'export PATH PYTHONPATH ;; esac\nexec "%s" "$@"\n' % (pfad, pfad, sys.executable))
                res = self.run_sh(SZ, "kontrolle")
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn("Worktrees", res.stderr)
                self.assertIn(grund, res.stderr)
                self.assertFalse(os.path.exists(self.log + ".argv"), "claude lief mit offenen Worktrees")

    def test_sonderzeichen_nur_in_der_vorgabe_bricht_ab(self):
        # Eigener PRESSURE_TMP und CLAUDE_CONFIG_DIR: Nur der Ort der anderen Laufordner hat das Zeichen.
        home = os.path.join(self.work, "ho[m]e")
        os.makedirs(home)
        res = self.run_sh(SZ, "kontrolle", HOME=home, CLAUDE_CONFIG_DIR=os.path.join(self.work, "config"))
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn("Sonderzeichen", res.stderr)
        self.assertIn("slickfab-pressure", res.stderr)
        self.assertFalse(os.path.exists(self.log + ".argv"))

    def test_andere_schreibweise_des_checkouts_wird_erkannt(self):
        root = self.checkout("klein")
        anders = os.path.join(self.work, "KLEIN")
        if not os.path.exists(anders):
            self.skipTest("Dateisystem unterscheidet Groß/klein")
        res = self.run_in(root, PRESSURE_TMP=os.path.join(anders, "tmp"))
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn("PRESSURE_TMP", res.stderr)


if __name__ == "__main__":
    unittest.main()
