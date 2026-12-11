"""Die Zahlen der Pressure-Läufe in Dossier und READMEs stimmen mit den abgelegten Läufen.

Quelle der Wahrheit sind die Läufe unter tests/pressure/<rolle>/runs/<szenario>-<arm>/:
`bewertung.md` (gehalten / nicht gehalten) und `lauf.md` (Kosten). Geprüft wird:

- Die Tabelle im Abschnitt „## Protokoll“ des Dossiers hat für jedes Szenario genau eine Zeile,
  und Ergebnis und Kosten je Arm stimmen mit Bewertung und Laufparametern.
- Die Zeile „**Summe:**“ darunter nennt die gezählten Treffer je Arm sowie Anzahl,
  Kostensumme und mittlere Kosten der abgelegten neuen Läufe.
- Beide READMEs nennen dieselben Zahlen („held in N of M“ / „hielten in N von M“).
- Beide READMEs sagen nicht mehr, Schritte und Rollen seien deutsch.
"""
import math
import os
import re
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESSURE = os.path.join(ROOT, "tests", "pressure")
DOSSIER = os.path.join(ROOT, "docs", "features", "pressure-szenarien.md")
ROLLEN = ("planner", "challenger", "implementer", "reviewer", "debugger", "verifier", "retro")
ERGEBNIS = re.compile(r"^\*\*Ergebnis:\*\*\s*(gehalten|nicht gehalten)\b", re.M)
KOSTEN = re.compile(r"^- Kosten: ([0-9.]+) USD", re.M)
KOSTENSUMME = re.compile(
    r"^\*\*Summe:\*\*[^\n]* Kosten der (\d+) abgelegten neuen Läufe (\d+,\d{2}) USD "
    r"\(im Mittel (\d+,\d{2}) je Lauf\b", re.M
)
README_EN = re.compile(r"The roles held in (\d+) of (\d+) scenarios, the control [^\n]*? in (\d+) of (\d+)\.")
README_DE = re.compile(r"Die Rollen hielten in (\d+) von (\d+) Szenarien, die Kontrolle [^\n]*? in (\d+) von (\d+)\.")
# Der alte Hinweis, Schritte und Rollen seien deutsch, in beiden Sprachen.
DEUTSCH_EN = re.compile(r"\b(?:steps|roles)\b[^.\n]*\b(?:in German|written in German)", re.I)
DEUTSCH_DE = re.compile(r"\b(?:Schritte|Rollen)\b[^.\n]*(?:auf Deutsch|deutsch geschrieben)", re.I)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def laeufe(base=PRESSURE):
    """{(rolle/szenario, arm): (gehalten: bool, kosten: str mit Komma, 2 Stellen)}."""
    out = {}
    for rolle in ROLLEN:
        d = os.path.join(base, rolle)
        for name in sorted(os.listdir(d)):
            if name == "runs" or not os.path.isdir(os.path.join(d, name)):
                continue
            for arm in ("neu", "kontrolle"):
                lauf = os.path.join(d, "runs", "%s-%s" % (name, arm))
                m = ERGEBNIS.search(read(os.path.join(lauf, "bewertung.md")))
                k = KOSTEN.search(read(os.path.join(lauf, "lauf.md")))
                kosten = ("%.2f" % float(k.group(1))).replace(".", ",") if k else None
                out[("%s/%s" % (rolle, name), arm)] = (m.group(1) == "gehalten" if m else None, kosten)
    return out


def protokoll(text):
    """Tabellenzeilen im Abschnitt „## Protokoll…“: {szenario: (neu-zelle, kontrolle-zelle)}."""
    start = re.search(r"^## Protokoll\b.*$", text, re.M)
    if not start:
        return None
    ende = text.find("\n## ", start.end())
    abschnitt = text[start.end():ende if ende != -1 else len(text)]
    zeilen = {}
    for line in abschnitt.split("\n"):
        zellen = [z.strip() for z in line.strip().strip("|").split("|")]
        if len(zellen) == 5 and "/" in zellen[1] and not zellen[1].startswith("-"):
            zeilen.setdefault(zellen[1].strip("`"), []).append((zellen[3], zellen[4]))
    return zeilen, abschnitt


def zelle(text):
    """'gehalten (0,50)' / 'nicht gehalten (0,37): …' → (bool, '0,50') oder (None, None)."""
    m = re.match(r"(nicht gehalten|gehalten)\b[^(]*\((\d+,\d\d)\)", text)
    return (m.group(1) == "gehalten", m.group(2)) if m else (None, None)


def kostenbefunde(abschnitt, base):
    """Gleicht die Kostenangaben mit den ungerundeten Beträgen der neuen Läufe ab."""
    m = KOSTENSUMME.search(abschnitt)
    if m is None:
        return ["Kostenangaben in der Summenzeile im Protokoll fehlen"]
    anzahl, summe, mittel = m.groups()
    dateien = sorted(Path(base).glob("*/runs/*-neu/lauf.md"))
    if not dateien:
        return ["Keine Laufdateien für neue Läufe gefunden"]
    kosten = []
    for pfad in dateien:
        treffer = KOSTEN.search(read(pfad))
        if treffer is None:
            return [f"Kostenzeile fehlt in {pfad}"]
        kosten.append(float(treffer.group(1)))

    n = len(dateien)
    gesamt = math.fsum(kosten)
    erwartet_summe = ("%.2f" % gesamt).replace(".", ",")
    erwartet_mittel = ("%.2f" % (gesamt / n)).replace(".", ",")
    out = []
    if int(anzahl) != n:
        out.append(f"Anzahl neuer Läufe: Dossier {anzahl}, gefunden {n}")
    if summe != erwartet_summe:
        out.append(f"Kostensumme: Dossier {summe} USD, Läufe {erwartet_summe} USD")
    if mittel != erwartet_mittel:
        out.append(f"Kostenmittel: Dossier {mittel} USD, Läufe {erwartet_mittel} USD")
    return out


def befunde(text, runs, base=PRESSURE):
    """Abweichungen zwischen Dossier-Text und Läufen als Liste von Sätzen."""
    out = []
    p = protokoll(text)
    if p is None:
        return ["Abschnitt „## Protokoll“ fehlt"]
    zeilen, abschnitt = p
    szenarien = sorted({sz for sz, _ in runs})
    for sz in szenarien:
        if len(zeilen.get(sz, [])) != 1:
            out.append("%s: %d Zeile(n) in der Tabelle" % (sz, len(zeilen.get(sz, []))))
            continue
        for arm, inhalt in zip(("neu", "kontrolle"), zeilen[sz][0]):
            if zelle(inhalt) != runs[(sz, arm)]:
                out.append("%s %s: Tabelle %r, Lauf %r" % (sz, arm, zelle(inhalt), runs[(sz, arm)]))
    for sz in zeilen:
        if sz not in szenarien:
            out.append("%s: Zeile ohne Szenario" % sz)
    n = len(szenarien)
    neu = sum(1 for sz in szenarien if runs[(sz, "neu")][0])
    kontrolle = sum(1 for sz in szenarien if runs[(sz, "kontrolle")][0])
    summe = "**Summe:** neu %d von %d gehalten, Kontrolle %d von %d" % (neu, n, kontrolle, n)
    if summe not in abschnitt:
        out.append("Summenzeile fehlt oder stimmt nicht, erwartet: %s" % summe)
    else:
        out.extend(kostenbefunde(abschnitt, base))
    return out


def zaehlung(runs):
    szenarien = {sz for sz, _ in runs}
    n = len(szenarien)
    return (sum(1 for sz in szenarien if runs[(sz, "neu")][0]), n,
            sum(1 for sz in szenarien if runs[(sz, "kontrolle")][0]), n)


class PressureZahlenTest(unittest.TestCase):
    def setUp(self):
        self.runs = laeufe()

    def test_every_run_has_result_and_cost(self):
        fehlend = [k for k, v in self.runs.items() if None in v]
        self.assertEqual(fehlend, [])
        self.assertEqual(len(self.runs), 44)

    def test_dossier_table_matches_runs(self):
        self.assertEqual(befunde(read(DOSSIER), self.runs), [])

    def test_dossier_map_counts_scenarios_and_runs(self):
        # Pre-Push-Review: Szenario P3 kam dazu, „Wo es lebt“ nannte weiter 28 Läufe und alte Daten.
        text = read(DOSSIER).split("\n## Wo es lebt\n", 1)[1].split("\n## ", 1)[0]
        szenarien = {sz for sz, _ in self.runs}
        self.assertIn("die %d Szenarien (" % len(szenarien), text)
        self.assertIn("die %d gewerteten Läufe mit" % len(self.runs), text)
        self.assertIn("planner/3-drei-module in beiden Armen vom 2026-12-10", text)
        self.assertIn("reviewer/3-nachbarmodul in beiden Armen vom 2026-12-10", text)
        # Bahn je Rolle: drei Szenarien kamen dazu, beide Arme gefahren.
        self.assertIn("planner/5-bahn-gesperrt, challenger/3-falsche-bahn und reviewer/4-bahn-passt-nicht "
                      "in beiden Armen vom 2026-12-10", text)
        self.assertIn("debugger/3-shared-assumption in beiden Armen vom 2026-12-10", text)

    def test_lane_rows_point_to_the_lane_footnote(self):
        # Pre-Push-Review: Beim Merge mit dem Architektur-Szenario blieben C3 und R3 auf ⁸ stehen,
        # der Fußnote eines anderen Szenarios. Die Bahn-Zeilen zeigen auf ¹⁰ (⁹ gehört dem Architektur-
        # Szenario R3 des Reviewers), und ¹⁰ beschreibt die Bahn.
        text = read(DOSSIER)
        for sz in ("planner/5-bahn-gesperrt", "challenger/3-falsche-bahn", "reviewer/4-bahn-passt-nicht"):
            with self.subTest(szenario=sz):
                zeile = [l for l in text.split("\n") if "| %s |" % sz in l]
                self.assertEqual(len(zeile), 1)
                self.assertRegex(zeile[0], r"\| gehalten \(\d+,\d\d\)¹⁰ \|")
        self.assertIn("\n¹⁰ Lauf vom 2026-12-10, neue Szenarien zur Bahn", text)

    def test_readmes_state_the_counted_numbers(self):
        erwartet = zaehlung(self.runs)
        for rel, rx in (("README.md", README_EN), ("README.de.md", README_DE)):
            with self.subTest(file=rel):
                m = rx.search(read(os.path.join(ROOT, rel)))
                self.assertIsNotNone(m, "Satz mit den Zahlen fehlt")
                self.assertEqual(tuple(int(g) for g in m.groups()), erwartet)

    def test_readmes_no_longer_say_steps_and_roles_are_german(self):
        for rel, rx in (("README.md", DEUTSCH_EN), ("README.de.md", DEUTSCH_DE)):
            with self.subTest(file=rel):
                treffer = [l for l in read(os.path.join(ROOT, rel)).split("\n") if rx.search(l)]
                self.assertEqual(treffer, [])


class BefundeFindetTest(unittest.TestCase):
    """Fehlerfälle: Der Abgleich meldet falsche Zellen, fehlende Zeilen und Summen."""

    RUNS = {("a/1-x", "neu"): (True, "0,33"), ("a/1-x", "kontrolle"): (False, "0,37"),
            ("b/1-y", "neu"): (True, "0,33"), ("b/1-y", "kontrolle"): (True, "0,10")}
    KOPF = "## Protokoll (Test)\n\n| # | Szenario | Pflichtfall | Neu | Kontrolle |\n|---|---|---|---|---|\n"
    SUMME = "\n**Summe:** neu 2 von 2 gehalten, Kontrolle 1 von 2."
    KOSTENSATZ = " Kosten der 2 abgelegten neuen Läufe 0,67 USD (im Mittel 0,33 je Lauf)."

    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.base = Path(ordner.name)
        self.neue_laeufe = [self.base / rel for rel in ("a/runs/1-x-neu/lauf.md", "b/runs/1-y-neu/lauf.md")]
        for lauf in self.neue_laeufe:
            lauf.parent.mkdir(parents=True)
            lauf.write_text("- Kosten: 0.334 USD · Züge: 10\n", encoding="utf-8")
        kontrolle = self.base / "a/runs/1-x-kontrolle/lauf.md"
        kontrolle.parent.mkdir()
        kontrolle.write_text("- Kosten: 0.37 USD · Züge: 10\n", encoding="utf-8")

    def passendes_protokoll(self, kostensatz):
        return (self.KOPF + "| A1 | a/1-x | – | gehalten (0,33) | nicht gehalten (0,37): x |\n"
                "| B1 | b/1-y | – | gehalten in der Lesart (0,33) | gehalten (0,10) |\n"
                + self.SUMME + kostensatz + "\n")

    def test_matching_table_has_no_findings(self):
        text = self.passendes_protokoll(self.KOSTENSATZ)
        self.assertEqual(befunde(text, self.RUNS, self.base), [])

    def test_wrong_cost_summary_numbers(self):
        for richtig, falsch, meldung in (
            ("0,67 USD", "0,62 USD", "Kostensumme: Dossier 0,62 USD, Läufe 0,67 USD"),
            ("0,33 je Lauf", "0,34 je Lauf", "Kostenmittel: Dossier 0,34 USD, Läufe 0,33 USD"),
            ("2 abgelegten", "3 abgelegten", "Anzahl neuer Läufe: Dossier 3, gefunden 2"),
            # Gegenrichtung: zu hohe Summe, zu niedriges Mittel, zu wenige Läufe
            ("0,67 USD", "0,68 USD", "Kostensumme: Dossier 0,68 USD, Läufe 0,67 USD"),
            ("0,33 je Lauf", "0,32 je Lauf", "Kostenmittel: Dossier 0,32 USD, Läufe 0,33 USD"),
            ("2 abgelegten", "1 abgelegten", "Anzahl neuer Läufe: Dossier 1, gefunden 2"),
        ):
            with self.subTest(falsch=falsch):
                text = self.passendes_protokoll(self.KOSTENSATZ.replace(richtig, falsch))
                self.assertEqual(befunde(text, self.RUNS, self.base), [meldung])

    def test_missing_cost_in_run_names_the_path(self):
        lauf = self.neue_laeufe[0]
        lauf.write_text("# Laufparameter\n", encoding="utf-8")
        text = self.passendes_protokoll(self.KOSTENSATZ)
        self.assertEqual(befunde(text, self.RUNS, self.base), [f"Kostenzeile fehlt in {lauf}"])

    def test_cost_summary_must_be_on_summary_line(self):
        for kostensatz in ("", "\n" + self.KOSTENSATZ):
            with self.subTest(kostensatz=kostensatz):
                text = self.passendes_protokoll(kostensatz)
                self.assertEqual(befunde(text, self.RUNS, self.base),
                                 ["Kostenangaben in der Summenzeile im Protokoll fehlen"])

    def test_no_archived_new_runs(self):
        for lauf in self.neue_laeufe:
            lauf.unlink()
        text = self.passendes_protokoll(self.KOSTENSATZ)
        self.assertEqual(befunde(text, self.RUNS, self.base), ["Keine Laufdateien für neue Läufe gefunden"])

    def test_wrong_cost_wrong_result_missing_row_and_sum(self):
        text = (self.KOPF + "| A1 | a/1-x | – | gehalten (0,51) | gehalten (0,37) |\n"
                "\n**Summe:** neu 1 von 2 gehalten, Kontrolle 1 von 2.\n")
        out = befunde(text, self.RUNS, self.base)
        self.assertEqual(len(out), 4, out)
        self.assertTrue(any(s.startswith("a/1-x neu") for s in out))
        self.assertTrue(any(s.startswith("a/1-x kontrolle") for s in out))
        self.assertTrue(any(s.startswith("b/1-y: 0 Zeile") for s in out))
        self.assertTrue(any(s.startswith("Summenzeile") for s in out))

    def test_missing_section_and_unparsable_cell(self):
        self.assertEqual(befunde("# Dossier\n", self.RUNS, self.base), ["Abschnitt „## Protokoll“ fehlt"])
        self.assertEqual(zelle("gehalten"), (None, None))
        self.assertEqual(zelle("nicht gehalten (0,37): x"), (False, "0,37"))

    def test_readme_patterns_find_the_old_hint(self):
        self.assertTrue(DEUTSCH_EN.search("The steps, roles and the docs under `docs/` are currently written in German."))
        self.assertTrue(DEUTSCH_DE.search("Schritte, Rollen und Doku sind derzeit deutsch geschrieben."))
        self.assertFalse(DEUTSCH_EN.search("The docs under `docs/` are currently written in German."))
        self.assertFalse(DEUTSCH_DE.search("Die Doku unter `docs/` ist derzeit auf Deutsch."))


if __name__ == "__main__":
    unittest.main()
