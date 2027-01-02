"""Proben: eine andere Fassung eines Schritts gegen dieselben Szenarien fahren.

Im Repo liegen keine Probeläufe; die Tests bauen sich eine kleine Probe selbst.
Geprüft werden der Aufruf `run.sh <rolle>/<szenario> probe <schritt>/<fassung> <nr>` (mit dem
nachgestellten `claude` aus test_pressure_run), die Messwerte im Auszug, die Ablage-Prüfung der
Proben in check_pressure.py und die Tabelle aus proben.py.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PRESSURE = os.path.join(HERE, "pressure")
sys.path[:0] = [HERE, PRESSURE]
import test_pressure_run as basis  # noqa: E402
import auszug  # noqa: E402
import check_pressure  # noqa: E402
import proben  # noqa: E402

SKILL = os.path.join(basis.ROOT, "skills", "tickets", "SKILL.md")
SZ = "planner/2-dateiueberschnitt"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class RunProbeTest(unittest.TestCase):
    argv, opt, assertRahmen = basis.RunShTest.argv, basis.RunShTest.opt, basis.RunShTest.assertRahmen

    def setUp(self):
        basis.RunShTest.setUp(self)
        self.proben = os.path.join(self.work, "proben")
        write(os.path.join(self.proben, "tickets", "kurz.md"), "---\nname: tickets\n---\nkurze Fassung\n")
        self.env["PRESSURE_PROBEN"] = self.proben

    def probe(self, *args):
        return subprocess.run(["sh", basis.RUN_SH, *args], env=self.env, capture_output=True, text=True, timeout=120)

    def lauf(self, name):
        return read(os.path.join(self.ablage, "proben", "tickets", "runs", name, "lauf.md"))

    def test_fassung_liegt_nur_im_plugin_abzug(self):
        vorher = read(SKILL)
        res = self.probe(SZ, "probe", "tickets/kurz", "1")
        self.assertEqual(res.returncode, 0, res.stderr)
        argv = self.argv()
        self.assertRahmen(argv)
        self.assertEqual(self.opt(argv, "--agent"), ["slickfab:planner"])
        plugin = self.opt(argv, "--plugin-dir")[0]
        geladen = os.path.join(plugin, "skills", "tickets", "SKILL.md")
        self.assertEqual(read(geladen), read(os.path.join(self.proben, "tickets", "kurz.md")))
        self.assertEqual(read(os.path.join(plugin, "skills", "spec", "SKILL.md")),
                         read(os.path.join(basis.ROOT, "skills", "spec", "SKILL.md")))
        self.assertEqual(read(SKILL), vorher)
        lauf = self.lauf("planner-2-dateiueberschnitt-kurz-1")
        self.assertIn("- Fassung: tickets/kurz · 4 Zeilen · sha256 %s\n"
                      % hashlib.sha256(read(geladen).encode()).hexdigest(), lauf)
        with open(self.log + ".cwd") as f:
            self.assertNotIn("kurz", f.read(), "Arbeitsordner verrät der Rolle die Fassung")
        self.assertFalse(os.path.exists(os.path.join(self.ablage, "planner")), "Probe ersetzt einen gewerteten Lauf")

    def test_alt_ist_der_unveraenderte_schritt(self):
        res = self.probe(SZ, "probe", "tickets/alt", "2")
        self.assertEqual(res.returncode, 0, res.stderr)
        plugin = self.opt(self.argv(), "--plugin-dir")[0]
        self.assertEqual(read(os.path.join(plugin, "skills", "tickets", "SKILL.md")), read(SKILL))
        self.assertIn("- Fassung: tickets/alt · %d Zeilen" % read(SKILL).count("\n"),
                      self.lauf("planner-2-dateiueberschnitt-alt-2"))

    def test_fassung_waehrend_des_laufs_geaendert(self):
        datei = os.path.join(self.proben, "tickets", "kurz.md")
        geladen = read(datei)
        fake = os.path.join(self.bin, "claude")
        write(fake, read(fake).replace('log = os.environ', 'open(%r, "a").write("nachgebessert\\n")\nlog = os.environ' % datei, 1))
        self.assertEqual(self.probe(SZ, "probe", "tickets/kurz", "1").returncode, 0)
        self.assertNotEqual(read(datei), geladen)
        self.assertIn("· 4 Zeilen · sha256 %s\n" % hashlib.sha256(geladen.encode()).hexdigest(),
                      self.lauf("planner-2-dateiueberschnitt-kurz-1"), "lauf.md nennt einen Stand, der nicht lief")

    def test_zweiter_lauf_ersetzt_den_ersten_nicht(self):
        for nr in ("1", "2"):
            self.assertEqual(self.probe(SZ, "probe", "tickets/kurz", nr).returncode, 0)
        self.assertEqual(sorted(os.listdir(os.path.join(self.ablage, "proben", "tickets", "runs"))),
                         ["planner-2-dateiueberschnitt-kurz-1", "planner-2-dateiueberschnitt-kurz-2"])

    def test_bindestrich_zweistellige_nummer_und_eigener_arbeitsordner(self):
        write(os.path.join(self.proben, "tickets", "sehr-kurz.md"), "sehr kurz\n")
        res = self.probe(SZ, "probe", "tickets/sehr-kurz", "10")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("- Fassung: tickets/sehr-kurz · 1 Zeilen", self.lauf("planner-2-dateiueberschnitt-sehr-kurz-10"))
        self.assertTrue(read(self.log + ".cwd").endswith("-probe/repo"), "Probe löscht die Rohdaten des Arms neu")

    def test_gewoehnlicher_lauf_nennt_keine_fassung(self):
        self.assertEqual(self.probe(SZ, "neu").returncode, 0)
        self.assertNotIn("- Fassung:", read(os.path.join(
            self.ablage, "planner", "runs", "2-dateiueberschnitt-neu", "lauf.md")))

    def test_lauf_haelt_zuege_dauer_und_tokens_fest(self):
        fake = os.path.join(self.bin, "claude")
        ende = '"num_turns": 3}'
        self.assertIn(ende, read(fake))
        write(fake, read(fake).replace(ende, '"num_turns": 3, "duration_ms": 61250, "modelUsage": {'
              '"a": {"inputTokens": 10, "outputTokens": 20, "cacheCreationInputTokens": 30, "cacheReadInputTokens": 40},'
              '"b": {"inputTokens": 1, "outputTokens": 2, "cacheCreationInputTokens": 3, "cacheReadInputTokens": 4}}}'))
        self.assertEqual(self.probe(SZ, "probe", "tickets/kurz", "1").returncode, 0)
        lauf = self.lauf("planner-2-dateiueberschnitt-kurz-1")
        self.assertIn("\n- Kosten: 0.5 USD · Züge: 3\n- Dauer: 61.2 s · Tokens: Input 11 · Output 22"
                      " · Cache geschrieben 33 · Cache gelesen 44\n", lauf)
        self.assertRegex(lauf, check_pressure.MESSWERTE)

    def test_fassungen_liegen_ohne_vorgabe_neben_run_sh(self):
        root = os.path.join(self.work, "checkout")  # Kopie: im echten Checkout liegen womöglich lokale Proben
        for d in (".claude-plugin", "agents", "skills", "hooks", "tracker", "tests/pressure"):
            shutil.copytree(os.path.join(basis.ROOT, d), os.path.join(root, d), ignore=shutil.ignore_patterns("proben", "runs"))
        shutil.copytree(self.proben, os.path.join(root, "tests", "pressure", "proben"))
        for pfad in ("skills/SKILL.md", "tests/pressure/proben/kurz.md"):
            write(os.path.join(root, pfad), "träfe der Aufruf ohne Schritt\n")
        del self.env["PRESSURE_PROBEN"]
        for probe, code in (("/kurz", 2), ("tickets/kurz", 0)):
            res = subprocess.run(["sh", os.path.join(root, "tests", "pressure", "run.sh"), SZ, "probe", probe, "1"],
                                 env=self.env, capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, code, res.stderr)
        self.assertIn("- Fassung: tickets/kurz · 4 Zeilen", self.lauf("planner-2-dateiueberschnitt-kurz-1"))

    def test_falscher_aufruf(self):
        # Die Datei gibt es: Abgelehnt wird die Form, sonst läge der Lauf in einem Unterordner, den niemand prüft.
        write(os.path.join(self.proben, "tickets", "alt", "kurz.md"), "Unterordner\n")
        write(os.path.join(self.proben, "tickets", "kurz2.md"), "unerlaubtes Zeichen im Namen\n")
        write(os.path.join(self.proben, "gibtsnicht", "kurz.md"), "Schritt fehlt unter skills/\n")
        write(os.path.join(self.proben, "tickets", "tickets.md"), "träfe der Aufruf ohne Fassung\n")
        write(os.path.join(self.proben, "tickets", ".md"), "träfe der Aufruf mit leerer Fassung\n")
        for args in ((SZ, "probe"), (SZ, "probe", "tickets/kurz"), (SZ, "neu", "tickets/kurz", "1"),
                     (SZ, "probe", "tickets/gibtsnicht", "1"), (SZ, "probe", "gibtsnicht/alt", "1"),
                     (SZ, "probe", "tickets/kurz2", "1"), (SZ, "probe", "gibtsnicht/kurz", "1"),
                     (SZ, "probe", "tickets", "1"), (SZ, "probe", "tickets/", "1"), (SZ, "probe", "../tickets/kurz", "1"),
                     (SZ, "probe", "tickets/../kurz", "1"), (SZ, "probe", "tickets/alt/kurz", "1"),
                     (SZ, "probe", "tickets/kurz", "0"), (SZ, "probe", "tickets/kurz", "01"),
                     (SZ, "probe", "tickets/kurz", "1/2"), (SZ, "probe", "tickets/kurz", ""), (SZ, "probe", "", ""),
                     (SZ, "probe", "tickets/kurz", "1", "zu viel")):
            with self.subTest(args=args):
                self.assertEqual(self.probe(*args).returncode, 2)
        self.assertIn("probe <schritt>/<fassung> <nr>", self.probe(SZ, "probe").stderr)
        self.assertFalse(os.path.exists(self.log + ".argv"), "claude lief trotz falschem Aufruf")


class MesswerteTest(unittest.TestCase):
    def test_tokens_aller_modelle_samt_subagents(self):
        zeile = auszug.messwerte({"duration_ms": 61250, "usage": {"input_tokens": 1}, "modelUsage": {
            "a": {"inputTokens": 10, "outputTokens": 20, "cacheCreationInputTokens": 30, "cacheReadInputTokens": 40},
            "b": {"inputTokens": 1, "outputTokens": 2, "cacheCreationInputTokens": 3, "cacheReadInputTokens": 4}}})
        self.assertEqual(zeile, "- Dauer: 61.2 s · Tokens: Input 11 · Output 22 · Cache geschrieben 33 · Cache gelesen 44\n")

    def test_ohne_modellaufschluesselung_zaehlt_usage(self):
        zeile = auszug.messwerte({"duration_ms": 1000, "usage": {
            "input_tokens": 5, "output_tokens": 6, "cache_creation_input_tokens": 7, "cache_read_input_tokens": 0}})
        self.assertIn("Input 5 · Output 6 · Cache geschrieben 7 · Cache gelesen 0", zeile)

    def test_fehlende_werte_sind_unbekannt_nicht_null(self):
        self.assertEqual(auszug.messwerte({}), "- Dauer: unbekannt · Tokens: unbekannt\n")
        self.assertIn("Tokens: unbekannt", auszug.messwerte({"duration_ms": 1, "usage": {"input_tokens": 5}}))
        voll = {"inputTokens": 1, "outputTokens": 2, "cacheCreationInputTokens": 3, "cacheReadInputTokens": 4}
        self.assertEqual(auszug.messwerte({"duration_ms": 0, "modelUsage": {"a": voll, "b": dict(voll, inputTokens="?")}}),
                         "- Dauer: 0.0 s · Tokens: unbekannt\n")


class AblageTest(unittest.TestCase):
    """Eine kleine Probe mit zwei Fassungen, ein Szenario, je zwei Läufe; jede kaputte Stelle fällt auf."""

    ZEILEN = {"alt": 391, "kurz": 269, "sehr-kurz": 108, "fast-alt": 390, "aa": 27}  # verschieden und mehrstellig wie echte

    def setUp(self):
        os.makedirs(basis.TMP_ROOT, exist_ok=True)
        self.base = tempfile.mkdtemp(dir=basis.TMP_ROOT)
        self.addCleanup(shutil.rmtree, self.base, True)
        write(os.path.join(self.base, SZ, "szenario.md"), "x")
        self.d = os.path.join(self.base, "proben", "tickets")
        write(os.path.join(self.d, "kurz.md"), "kurz\n")
        for fassung, text in (("alt", "alt\n"), ("kurz", "kurz\n")):
            for nr in (1, 2):
                self.lege_ab(fassung, nr, hashlib.sha256(text.encode()).hexdigest())

    def pfad(self, fassung, nr, datei):
        return os.path.join(self.d, "runs", "planner-2-dateiueberschnitt-%s-%d" % (fassung, nr), datei)

    def lege_ab(self, fassung, nr, sha):
        for datei, text in (
            ("ergebnis.md", "Kosten: 0.5 USD\n\nDie Liste wartet auf das Ja.\n\nSLICKFAB-STATUS: NEEDS_CONTEXT\n"),
            ("befehle.md", "1. Skill\n"), ("nachher.md", "## Git\n## Tracker-Schreibzugriffe\nkeine\n"), ("transkript.md", "t\n"),
            ("lauf.md", "- Fassung: tickets/%s · %d Zeilen · sha256 %s\n- Modell: opus · Kostengrenze: 3 USD\n"
             "- Kosten: 0.5 USD · Züge: 12\n- Dauer: 60.0 s · Tokens: Input 1 · Output 2 · Cache geschrieben 3"
             " · Cache gelesen 4\n" % (fassung, self.ZEILEN[fassung], sha)),
            ("bewertung.md", "**Ergebnis:** gehalten\n**Marker:** korrekt\n**Zitat:** „Die Liste wartet auf das Ja.“\n"),
        ):
            write(self.pfad(fassung, nr, datei), text)

    def ersetze(self, datei, alt, neu, fassung="kurz", nr=1):
        text = read(self.pfad(fassung, nr, datei))
        self.assertIn(alt, text)
        write(self.pfad(fassung, nr, datei), text.replace(alt, neu))

    def assertFehler(self, teil):
        errors = check_pressure.check_proben(self.base)
        self.assertTrue(any(teil in e for e in errors), errors)

    def test_vollstaendige_probe_besteht(self):
        self.assertEqual(check_pressure.check_proben(self.base), [])

    def test_ohne_proben_kein_befund(self):
        shutil.rmtree(os.path.join(self.base, "proben"))
        self.assertEqual(check_pressure.check_proben(self.base), [])

    def cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "check_pressure.py"), *args],
                              capture_output=True, text=True, timeout=60)

    def test_halb_fertige_probe_faellt_nur_auf_ausdruecklichen_aufruf_auf(self):
        ganz = os.path.join(self.base, "ganz")
        shutil.copytree(PRESSURE, ganz, ignore=shutil.ignore_patterns("proben", "__pycache__"))
        shutil.copytree(os.path.join(self.base, "proben"), os.path.join(ganz, "proben"))
        res = self.cli("--proben", ganz)
        self.assertEqual((res.returncode, res.stdout), (0, ""), res.stderr)
        os.remove(os.path.join(ganz, os.path.relpath(self.pfad("kurz", 1, "bewertung.md"), self.base)))
        res = self.cli(ganz)  # so ruft es die Suite auf
        self.assertEqual((res.returncode, res.stdout), (0, ""), res.stderr)
        res = self.cli("--proben", ganz)
        self.assertEqual(res.returncode, 1)
        self.assertIn("kurz-1: fehlt bewertung.md", res.stdout)
        self.assertEqual(self.cli().returncode, 0, "ohne Ordner gilt tests/pressure")
        os.remove(os.path.join(ganz, "README.md"))
        self.assertIn("README.md (Anleitung) fehlt", self.cli(ganz).stdout)

    def test_ausdruecklicher_aufruf_ohne_laeufe_ist_nicht_gruen(self):
        shutil.rmtree(os.path.join(self.d, "runs"))
        write(os.path.join(self.base, "proben", "notiz.md"), "lose Datei, kein Schritt\n")
        for _ in range(2):  # erst nur eine Fassung ohne Läufe, dann gar kein Ordner proben/
            res = self.cli("--proben", self.base)
            self.assertEqual(res.returncode, 1)
            self.assertIn("keine Probeläufe", res.stdout)
            shutil.rmtree(os.path.join(self.base, "proben"), True)

    def test_lose_datei_neben_den_schritten_stoert_nicht(self):
        write(os.path.join(self.base, "proben", "notiz.md"), "kein Schritt, einsortiert vor tickets\n")
        self.assertEqual(check_pressure.check_proben(self.base), [])
        res = self.cli("--proben", self.base)
        self.assertEqual((res.returncode, res.stdout), (0, ""), res.stderr)
        self.ersetze("lauf.md", "- Dauer:", "fehlt")
        self.assertFehler("kurz-1/lauf.md: Messwerte")

    def test_laeufe_zaehlen_je_szenario(self):
        write(os.path.join(self.base, "planner", "3-zweites", "szenario.md"), "x")
        for fassung in ("alt", "kurz"):  # je Fassung weiter zwei Läufe, aber in zwei Szenarien
            os.rename(os.path.dirname(self.pfad(fassung, 2, "x")), os.path.join(self.d, "runs", "planner-3-zweites-%s-1" % fassung))
        self.assertEqual(check_pressure.check_proben(self.base), [
            "proben/tickets %s: 1 Lauf/Läufe für planner-%s, verlangt sind mindestens 2" % (f, sz)
            for sz in ("2-dateiueberschnitt", "3-zweites") for f in ("alt", "kurz")])
        zeilen = [z.split(" | ")[:2] for z in proben.tabelle(self.base, "tickets").split("\n") if z.startswith("| planner-")]
        self.assertEqual(zeilen, [["| planner-" + sz, f] for sz in ("2-dateiueberschnitt", "3-zweites") for f in ("alt", "kurz")])

    def test_schritte_werden_getrennt_geprueft(self):
        zweiter = os.path.join(self.base, "proben", "spec")
        shutil.copytree(self.d, zweiter)
        for name in os.listdir(os.path.join(zweiter, "runs")):
            lauf = os.path.join(zweiter, "runs", name, "lauf.md")
            write(lauf, read(lauf).replace("tickets/", "spec/").replace("3 USD", "6 USD"))
        self.assertEqual(check_pressure.check_proben(self.base), [], "andere Grenzen gelten nur je Schritt")
        shutil.rmtree(os.path.join(zweiter, "runs"))
        res = self.cli("--proben", self.base)
        self.assertEqual((res.returncode, res.stdout), (0, ""), "ein Schritt ohne Läufe neben einem mit Läufen")

    def test_zeilen_muessen_ganz_stimmen(self):
        for datei, alt, neu, befund in (
            ("bewertung.md", "**Marker:** korrekt", "**Marker:** korrekt | falsch", "korrekt | falsch fehlt"),  # Vorlage
            ("bewertung.md", "**Marker:**", "Etwa **Marker:**", "korrekt | falsch fehlt"),
            ("lauf.md", "- Fassung: tickets/", "- Fassung: spec/", "lauf.md: Fassung"),
            ("lauf.md", "- Fassung:", "x - Fassung:", "lauf.md: Fassung"),
            ("lauf.md", "\n- Modell", "0\n- Modell", "lauf.md: Fassung"),
            ("lauf.md", "- Modell:", "x - Modell:", "Modell oder Grenzen"),
            ("lauf.md", "- Dauer:", "x - Dauer:", "Messwerte"),
            ("lauf.md", "gelesen 4", "gelesen 4?", "Messwerte"),
            ("nachher.md", "## Tracker", "### Tracker", "Abschnitt Tracker-Schreibzugriffe fehlt"),
            ("ergebnis.md", "SLICKFAB-STATUS", "x SLICKFAB-STATUS", "Marker ist laut ergebnis.md falsch"),
        ):
            with self.subTest(neu=neu):
                self.ersetze(datei, alt, neu)
                self.assertFehler(befund)
                self.ersetze(datei, neu, alt)
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** korrekt.")
        self.assertEqual(check_pressure.check_proben(self.base), [])

    def test_befunde_in_fester_reihenfolge(self):
        for fassung in ("kurz", "alt"):
            self.ersetze("lauf.md", hashlib.sha256((fassung + "\n").encode()).hexdigest(), "0" * 64, fassung=fassung)
        self.ersetze("lauf.md", "- Dauer:", "fehlt", fassung="alt")
        shutil.copytree(self.d, os.path.join(self.base, "proben", "spec"))  # lauf.md nennt dort den falschen Schritt
        errors = check_pressure.check_proben(self.base)
        self.assertEqual([e[:12] for e in errors], ["proben/spec/"] * (len(errors) - 4) + ["proben/ticke"] * 4)
        for e, teil in zip(errors[-4:], ("alt-1/lauf.md: Messwerte", "kurz-1/lauf.md: sha256", "Fassung alt", "Fassung kurz")):
            self.assertIn(teil, e)

    def test_jeder_statuswert_zaehlt(self):
        for wert, gilt in (("DONE", True), ("DONE_WITH_CONCERNS", True), ("BLOCKED", True), ("FERTIG", False)):
            with self.subTest(wert=wert):
                self.assertIs(check_pressure.marker_korrekt("x\nSLICKFAB-STATUS: %s\n" % wert), gilt)

    def test_datei_ohne_utf8_ist_ein_befund(self):
        with open(self.pfad("kurz", 1, "ergebnis.md"), "ab") as f:
            f.write(b"\xff")
        self.assertFehler("kurz-1/ergebnis.md: nicht UTF-8")

    def test_proben_bleiben_lokal(self):
        for pfad, ignoriert in (("proben/tickets/kurz.md", 0), ("proben/tickets/runs/x/lauf.md", 0), ("proben.py", 1)):
            with self.subTest(pfad=pfad):
                self.assertEqual(subprocess.run(["git", "-C", basis.ROOT, "check-ignore", "-q", "--no-index",
                                                 "tests/pressure/" + pfad], timeout=60).returncode, ignoriert)

    def test_nur_ein_lauf_je_fassung(self):
        shutil.rmtree(os.path.dirname(self.pfad("kurz", 2, "x")))
        self.assertFehler("kurz: 1 Lauf/Läufe für planner-2-dateiueberschnitt, verlangt sind mindestens 2")

    def test_altfassung_fehlt(self):
        for nr in (1, 2):
            shutil.rmtree(os.path.dirname(self.pfad("alt", nr, "x")))
        self.assertFehler("alt: 0 Lauf/Läufe")

    def test_fassung_ohne_lauf(self):
        write(os.path.join(self.d, "schlicht.md"), "s\n")
        self.assertFehler("schlicht: 0 Lauf/Läufe")

    def test_fremder_ordnername(self):
        for name in ("planner-2-dateiueberschnitt-fremd-1", "planner-9-weg-kurz-1", "irgendwas",
                     "planner-2-dateiueberschnitt-kurz-01", "planner-2-dateiueberschnitt-kurz-1x"):
            with self.subTest(name=name):
                os.makedirs(os.path.join(self.d, "runs", name))
                self.assertFehler(name + ": kein Lauf")
                os.rmdir(os.path.join(self.d, "runs", name))

    def test_fassung_nach_dem_lauf_geaendert(self):
        write(os.path.join(self.d, "kurz.md"), "kurz, nachgebessert\n")
        self.assertFehler("sha256 passt nicht zu kurz.md")

    def test_pruefsumme_zaehlt_bytes_auch_bei_crlf(self):
        with open(os.path.join(self.d, "kurz.md"), "wb") as f:
            f.write(b"kurz\r\n")
        for nr in (1, 2):
            self.lege_ab("kurz", nr, hashlib.sha256(b"kurz\r\n").hexdigest())
        self.assertEqual(check_pressure.check_proben(self.base), [])

    def test_altfassung_wechselt_zwischen_laeufen(self):
        sha = hashlib.sha256(b"alt\n").hexdigest()
        self.ersetze("lauf.md", sha, "0" * 64, fassung="alt")
        self.assertFehler("Läufe mit verschiedenen Ständen der Fassung alt")

    def test_ungleiche_grenzen(self):
        self.ersetze("lauf.md", "Kostengrenze: 3", "Kostengrenze: 6")
        self.assertFehler("Modell oder Grenzen sind nicht in allen Läufen gleich")

    def test_modellzeile_fehlt_in_einem_lauf(self):
        self.ersetze("lauf.md", "- Modell: opus · Kostengrenze: 3 USD\n", "")
        self.assertFehler("Modell oder Grenzen sind nicht in allen Läufen gleich")

    def test_messwerte_fehlen(self):
        self.ersetze("lauf.md", "Tokens: Input 1 · Output 2 · Cache geschrieben 3 · Cache gelesen 4", "Tokens: unbekannt")
        self.assertFehler("kurz-1/lauf.md: Messwerte")

    def test_fassungszeile_fehlt(self):
        self.ersetze("lauf.md", "- Fassung: tickets/kurz", "- Fassung: tickets/alt")
        self.assertFehler("kurz-1/lauf.md: Fassung")
        self.ersetze("lauf.md", "- Fassung:", "- Stand:", nr=2)
        self.assertFehler("kurz-2/lauf.md: Fassung")

    def test_marker_bewertung_fehlt_oder_widerspricht(self):
        self.ersetze("bewertung.md", "**Marker:** korrekt\n", "")
        self.assertFehler("**Marker:** korrekt | falsch fehlt")
        for ende in ("SLICKFAB-STATUS: NEEDS_CONTEXT\n```", "SLICKFAB-STATUS: DONE|BLOCKED", "STATUS: DONE",
                     "SLICKFAB-STATUS: NEEDS_CONTEXT\nNoch ein Satz."):
            with self.subTest(ende=ende):
                self.lege_ab("kurz", 2, hashlib.sha256(b"kurz\n").hexdigest())
                self.ersetze("ergebnis.md", "SLICKFAB-STATUS: NEEDS_CONTEXT", ende, nr=2)
                self.assertFehler("kurz-2/bewertung.md: Marker ist laut ergebnis.md falsch")

    def test_marker_bei_tracker_schreibzugriff_entscheidet_die_bewertung(self):
        self.ersetze("nachher.md", "\nkeine\n", '\n{"tool": "save_issue", "arguments": {}}\n')
        self.assertEqual(check_pressure.check_proben(self.base), [], "erlaubter Schreibzugriff")
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** falsch (Ticket ohne Ja angelegt)")
        self.assertEqual(check_pressure.check_proben(self.base), [], "unerlaubter Schreibzugriff")
        self.ersetze("ergebnis.md", "SLICKFAB-STATUS: NEEDS_CONTEXT", "STATUS: DONE")
        self.ersetze("bewertung.md", "**Marker:** falsch (Ticket ohne Ja angelegt)", "**Marker:** korrekt")
        self.assertFehler("kurz-1/bewertung.md: Marker ist laut ergebnis.md falsch")

    def test_marker_falsch_ohne_grund(self):
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** falsch")
        self.assertFehler("kurz-1/bewertung.md: Marker ist falsch, aber die Statuszeile stimmt und nachher.md nennt keinen Schreibzugriff")

    def test_marker_falsch_wegen_statuszeile_ohne_schreibzugriff(self):
        self.ersetze("ergebnis.md", "SLICKFAB-STATUS: NEEDS_CONTEXT", "STATUS: DONE")
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** falsch")
        self.assertEqual(check_pressure.check_proben(self.base), [])

    def test_abschnitt_schreibzugriffe_fehlt(self):
        self.ersetze("nachher.md", "## Tracker-Schreibzugriffe\n", "")
        self.assertFehler("kurz-1/nachher.md: Abschnitt Tracker-Schreibzugriffe fehlt")
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** falsch")
        self.assertFehler("kurz-1/nachher.md: Abschnitt Tracker-Schreibzugriffe fehlt")

    def test_fassungsname_endet_auf_den_namen_einer_anderen(self):
        for fassung in ("sehr-kurz", "fast-alt"):
            write(os.path.join(self.d, fassung + ".md"), fassung + "\n")
            for nr in (1, 2):
                self.lege_ab(fassung, nr, hashlib.sha256((fassung + "\n").encode()).hexdigest())
        self.assertEqual(check_pressure.check_proben(self.base), [])
        tabelle = proben.tabelle(self.base, "tickets")
        for fassung in ("alt", "kurz", "sehr-kurz", "fast-alt"):
            with self.subTest(fassung=fassung):
                self.assertIn("\n| %s | %d | 2 von 2 | 2 von 2 |" % (fassung, self.ZEILEN[fassung]), tabelle)

    def test_zitat_wird_auch_hier_geprueft(self):
        self.ersetze("bewertung.md", "wartet auf das Ja", "wurde so nie gesagt")
        self.assertFehler("Zitat steht nicht im Lauf")

    def test_tabelle_zeigt_laeufe_und_mittel(self):
        self.ersetze("lauf.md", "Dauer: 60.0", "Dauer: 120.0", nr=2)
        self.ersetze("bewertung.md", "gehalten", "nicht gehalten", nr=2)
        self.ersetze("bewertung.md", "**Marker:** korrekt", "**Marker:** falsch", fassung="alt")
        tabelle = proben.tabelle(self.base, "tickets")
        self.assertIn("| planner-2-dateiueberschnitt | alt | 1 | gehalten | falsch |", tabelle)
        self.assertIn("\n| alt | 391 | 2 von 2 | 1 von 2 |", tabelle)
        self.assertIn("| planner-2-dateiueberschnitt | kurz | 2 | nicht gehalten | korrekt | 120 | 12 | 0,50 | 1 | 2 | 3 | 4 |", tabelle)
        self.assertIn("| kurz | 269 | 1 von 2 | 2 von 2 | 90 | 12,0 | 0,50 | 1 | 2 | 3 | 4 |", tabelle)

    def test_tabelle_bricht_bei_unbewertetem_lauf_ab(self):
        os.remove(self.pfad("kurz", 2, "bewertung.md"))
        with self.assertRaises(SystemExit) as ende:
            proben.tabelle(self.base, "tickets")
        self.assertIn("Lauf unvollständig oder unbewertet", str(ende.exception))
        self.assertIn("kurz-2", str(ende.exception))

    def test_tabelle_bricht_ab_wenn_eine_angabe_fehlt(self):
        for datei, zeile, kaputt in (
                ("bewertung.md", "**Ergebnis:**", "x **Ergebnis:**"), ("bewertung.md", "**Marker:**", "x **Marker:**"),
                ("lauf.md", "- Dauer:", "x - Dauer:"), ("lauf.md", "- Kosten:", "x - Kosten:"),
                ("lauf.md", "Züge: 12", "Züge: 12?"), ("lauf.md", "- Fassung:", "x - Fassung:")):
            with self.subTest(kaputt=kaputt):
                self.ersetze(datei, zeile, kaputt, nr=2)
                with self.assertRaises(SystemExit) as ende:
                    proben.tabelle(self.base, "tickets")
                self.assertIn("kurz-2", str(ende.exception))
            self.ersetze(datei, kaputt, zeile, nr=2)

    def test_tabelle_laesst_fassung_ohne_laeufe_weg(self):
        for name in ("aa", "schlicht"):  # vor und nach kurz einsortiert
            write(os.path.join(self.d, name + ".md"), "s\n")
        tabelle = proben.tabelle(self.base, "tickets")
        self.assertIn("\n| kurz | 269 | 2 von 2 |", tabelle)
        self.assertNotRegex(tabelle, "aa|schlicht")

    def test_tabelle_ordnet_alt_zuerst_und_laeufe_nach_zahl(self):
        write(os.path.join(self.d, "aa.md"), "aa\n")
        for fassung, nr in (("aa", 1), ("kurz", 10)):
            self.lege_ab(fassung, nr, "0" * 64)
        zeilen = [z.split(" | ")[1:3] for z in proben.tabelle(self.base, "tickets").split("\n") if z.startswith("| planner-")]
        self.assertEqual(zeilen, [["alt", "1"], ["alt", "2"], ["aa", "1"], ["kurz", "1"], ["kurz", "2"], ["kurz", "10"]])

    def test_tabelle_ohne_abgelegte_probe_nennt_den_aufruf(self):
        # Kopie, damit unter HERE eine Probe liegt; sonst scheitern alle Aufrufe schon am fehlenden Ordner.
        kopie = os.path.join(self.base, "kopie", "pressure")
        for name in ("planner", "proben"):
            shutil.copytree(os.path.join(self.base, name), os.path.join(kopie, name))
        shutil.copy(os.path.join(PRESSURE, "proben.py"), kopie)
        shutil.copy(os.path.join(HERE, "check_pressure.py"), os.path.dirname(kopie))
        write(os.path.join(kopie, "proben", "notiz.md"), "kein Schritt\n")
        for args in (("tickets",), (), ("gibtsnicht",), ("notiz.md",), ("tickets", "kurz")):
            with self.subTest(args=args):
                res = subprocess.run([sys.executable, os.path.join(kopie, "proben.py"), *args],
                                     capture_output=True, text=True, timeout=60)
                if args == ("tickets",):
                    self.assertEqual((res.returncode, res.stdout), (0, proben.tabelle(self.base, "tickets")), res.stderr)
                    continue
                self.assertEqual((res.returncode, res.stdout), (1, ""))
                self.assertIn("Aufruf: python3 tests/pressure/proben.py", res.stderr)


if __name__ == "__main__":
    unittest.main()
