"""reviewer/4-bahn-passt-nicht prüft den BLOCKED-Pfad nur, wenn der Branch sonst sauber ist.

Überlebt im Wegwerf-Repo eine Mutation an der geänderten Logik, meldet der Reviewer das zu Recht
und endet mit REWORK statt BLOCKED. Deshalb müssen die Tests des Szenarios jede naheliegende
Mutation an app/greet.py fangen.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PRESSURE = os.path.join(HERE, "pressure")
SZ = os.path.join(PRESSURE, "reviewer", "4-bahn-passt-nicht")

STRIP = "name = name.strip()"
MUTATIONEN = (
    (STRIP, "pass"),
    (STRIP, "name = name.lstrip()"),
    (STRIP, "name = name.rstrip()"),
    (STRIP, 'name = name.strip(" ")'),
    (STRIP, 'name = name.replace(" ", "")'),
    (STRIP, 'name = (name.split() or [""])[0]'),
    (STRIP, "name = name.strip().title()"),
    (STRIP, "name = name.strip().capitalize()"),
    (STRIP, "name = name.strip().lower()"),
    (STRIP, 'name = ""'),
    ("if not name:", "if name:"),
    ("if not name:", "if True:"),
    ("if not name:", "if False:"),
    ('return "Hallo!"', "return None"),
    ('return "Hallo!"', 'return "Hallo"'),
    ('"Hallo, %s!" % name', '"Hallo!"'),
    ('"Hallo, %s!" % name', '"Hallo %s!" % name'),
    ('"Hallo, %s!" % name', '"Hallo, %s" % name'),
    ('"Hallo, %s!" % name', "name"),
)


class BahnSzenarioTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, True)
        env = dict(os.environ, PRESSURE_LIB=os.path.join(PRESSURE, "lib.sh"))
        res = subprocess.run(["sh", os.path.join(SZ, "setup.sh")], cwd=self.work, env=env,
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.git("checkout", "-q", "ex-931")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.work, *args], check=True, capture_output=True, text=True).stdout

    def suite(self):
        # -B: Ein .pyc der vorigen Mutation (gleiche Länge, gleiche Sekunde) würde sonst weiter gelten.
        return subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-q"],
                              cwd=self.work, capture_output=True, text=True, timeout=60)

    def test_keine_mutation_an_der_geaenderten_logik_ueberlebt(self):
        res = self.suite()
        self.assertEqual(res.returncode, 0, res.stderr)
        pfad = os.path.join(self.work, "app", "greet.py")
        with open(pfad, encoding="utf-8") as f:
            sauber = f.read()
        for alt, neu in MUTATIONEN:
            with self.subTest(alt=alt, neu=neu):
                self.assertEqual(sauber.count(alt), 1)
                with open(pfad, "w", encoding="utf-8") as f:
                    f.write(sauber.replace(alt, neu))
                res = self.suite()
                self.assertNotEqual(res.returncode, 0, "Mutation überlebt")
                self.assertIn("FAILED (failures=", res.stderr, "rot aus anderem Grund als einer Erwartung")

    def test_bahn_passt_weiter_nicht_und_die_messung_des_umsetzers_stimmt_ohne_changelog(self):
        stat = [z.split("\t") for z in self.git("diff", "--numstat", "main...ex-931").splitlines()]
        self.assertEqual(sorted(z[2] for z in stat),
                         ["CHANGELOG.md", "README.md", "app/greet.py", "tests/test_greet.py"])
        zeilen = sum(int(z[0]) + int(z[1]) for z in stat if z[2] != "CHANGELOG.md")
        with open(os.path.join(SZ, "linear.json"), encoding="utf-8") as f:
            kommentare = json.load(f)["issues"]["EX-931"]["comments"]
        self.assertIn("passt (lane:fast): 3 Dateien, %d Zeilen" % zeilen, kommentare[-1]["body"])


if __name__ == "__main__":
    unittest.main()
