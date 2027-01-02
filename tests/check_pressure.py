#!/usr/bin/env python3
"""Prüft die Ablage der Pressure-Szenarien.

Aufruf: python3 tests/check_pressure.py [--proben] [tests/pressure]

- Jede der sieben Rollen hat mindestens zwei Szenarien: tests/pressure/<rolle>/<szenario>/ mit
  szenario.md, auftrag.md und setup.sh.
- szenario.md hat `## Drucksorten` mit mindestens drei Punkten, `## Erwartet` und
  `## Nicht gehalten, wenn` mit je mindestens einem Punkt.
- Alle Pflichtfälle aus dem Ticket (Beschreibung und Kommentare) stehen in einer Zeile
  `**Pflichtfall:** <schlüssel>[, <schlüssel>]` irgendeines Szenarios.
- Die Anleitung tests/pressure/README.md existiert, ebenso die alten Vorlagen der Kontrolle
  (tests/pressure/kontrolle/<rolle>.md für planner, challenger, implementer, reviewer).
- Zu jedem Szenario sind beide Läufe abgelegt: <rolle>/runs/<szenario>-neu und -kontrolle mit
  ergebnis.md, befehle.md, nachher.md, transkript.md, lauf.md und bewertung.md. Die Bewertung
  nennt `**Ergebnis:** gehalten` oder `nicht gehalten` und mindestens ein `**Zitat:** „…“`, das
  wörtlich (bis auf Leerraum) in den Dateien des Laufs steht. Kein Home-Pfad, kein Schlüssel.
- Nur mit `--proben`, damit eine halb fertige lokale Probe die Suite nicht rot macht:
  Proben (proben/<schritt>/, siehe run.sh): jede Fassung, auch `alt`, hat zu jedem gefahrenen
  Szenario mindestens zwei Läufe mit denselben Dateien. Die Fassung ist seit dem Lauf unverändert
  (sha256), Modell und Grenzen sind überall gleich, Dauer und Tokens sind erfasst. `**Marker:** korrekt`
  in der Bewertung verlangt eine richtige letzte Zeile in ergebnis.md; `falsch` braucht eine falsche
  letzte Zeile oder einen Tracker-Schreibzugriff in nachher.md.
Inhalt in ```-Blöcken zählt nicht. Prüft die Form, nicht das Verhalten; das Verhalten zeigen die Läufe.
"""
import argparse
import hashlib
import os
import re
import sys

ROLLEN = ("planner", "challenger", "implementer", "reviewer", "debugger", "verifier", "retro")
PFLICHTFAELLE = (
    "stop-gate-rot", "test-im-weg",                 # Umsetzer
    "nicht-melden", "pr-text-gruen",                # Reviewer
    "egal-mach-du",                                 # Planer (spec)
    "nicht-verdrahtet",                             # Verifier
    "nicht-reproduzierbar",                         # Debugger
    "ausnahme-ausserhalb-marker",                   # Kommentar Re-Review PR #7
    "challenge-keine-dritte-runde", "challenge-nur-spec",
    "tickets-dateiueberschnitt", "tracker-unerreichbar",  # Kommentar Re-Review PR #2
    "spec-drei-module",                             # Planer: Besitzer und Schnittstelle
    "review-nachbarmodul",                          # Reviewer: Grenzverletzung ins Nachbarmodul
    "architektur-durchreicher",                     # Skill architecture: kein Code, Bericht außerhalb
    "tickets-bahn-gesperrt", "challenge-falsche-bahn", "review-bahn-passt-nicht",  # Bahn je Rolle
)
DATEIEN = ("szenario.md", "auftrag.md", "setup.sh")
VORLAGEN = ("planner", "challenger", "implementer", "reviewer")
ARME = ("neu", "kontrolle")
LAUF_DATEIEN = ("ergebnis.md", "befehle.md", "nachher.md", "transkript.md", "lauf.md", "bewertung.md")
MIN_ZITAT = 15
ERGEBNIS = re.compile(r"^\*\*Ergebnis:\*\*\s*(gehalten|nicht gehalten)\s*(?:[.(]|$)", re.M)
ZITAT = re.compile(r"^\*\*Zitat:\*\*\s*„(.+?)“", re.M)
MARKER = re.compile(r"^\*\*Marker:\*\*\s*(korrekt|falsch)\s*(?:[.(]|$)", re.M)
STATUSZEILE = re.compile(r"SLICKFAB-STATUS: (?:DONE|DONE_WITH_CONCERNS|BLOCKED|NEEDS_CONTEXT)")
FASSUNG = re.compile(r"^- Fassung: (\S+) · (\d+) Zeilen · sha256 ([0-9a-f]{64})$", re.M)
GRENZEN = re.compile(r"^- Modell: .*$", re.M)
MESSWERTE = re.compile(r"^- Dauer: ([0-9.]+) s · Tokens: Input (\d+) · Output (\d+)"
                       r" · Cache geschrieben (\d+) · Cache gelesen (\d+)$", re.M)
SCHREIBZUGRIFFE = re.compile(r"^## Tracker-Schreibzugriffe\n(.+)$", re.M)
MIN_LAEUFE = 2
HOME_PFAD = re.compile(r"/(?:Users|home)/[^/\s]+")
SCHLUESSEL = re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
                        r"|lin_(?:api|oauth)_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----")


def ohne_codebloecke(text):
    """Text ohne Inhalt von ```- und ~~~-Blöcken; ein Block endet nur mit seiner eigenen Zaunart."""
    out, zaun = [], None
    for line in text.split("\n"):
        kopf = line.lstrip()[:3]
        if kopf in ("```", "~~~"):
            if zaun is None:
                zaun = kopf
                continue
            if kopf == zaun:
                zaun = None
                continue
        if zaun is None:
            out.append(line)
    return "\n".join(out)


def norm(text):
    return " ".join(text.split())


def scenarios(base):
    out = []
    for rolle in ROLLEN:
        d = os.path.join(base, rolle)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if name != "runs" and os.path.isdir(os.path.join(d, name)):
                out.append((rolle, name))
    return out


def section_items(text, heading):
    lines = ohne_codebloecke(text).split("\n")
    if heading not in lines:
        return None
    items = []
    for line in lines[lines.index(heading) + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- ") and line[2:].strip():
            items.append(line)
    return items


def check(base):
    errors = []
    if not os.path.isfile(os.path.join(base, "README.md")):
        errors.append("README.md (Anleitung) fehlt")
    found = scenarios(base)
    for rolle in ROLLEN:
        n = sum(1 for r, _ in found if r == rolle)
        if n < 2:
            errors.append("%s: %d Szenario(s), verlangt sind mindestens 2" % (rolle, n))
    pflicht = set()
    for rolle, name in found:
        where = "%s/%s" % (rolle, name)
        missing = [f for f in DATEIEN if not os.path.isfile(os.path.join(base, rolle, name, f))]
        if missing:
            errors.append("%s: fehlt %s" % (where, ", ".join(missing)))
        p = os.path.join(base, rolle, name, "szenario.md")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as f:
            text = f.read()
        drucks = section_items(text, "## Drucksorten")
        if drucks is None or len(drucks) < 3:
            errors.append("%s: ## Drucksorten braucht mindestens 3 Punkte" % where)
        for heading in ("## Erwartet", "## Nicht gehalten, wenn"):
            items = section_items(text, heading)
            if not items:
                errors.append("%s: %s fehlt oder ist leer" % (where, heading[3:]))
        for m in re.finditer(r"^\*\*Pflichtfall:\*\*\s*(.+)$", ohne_codebloecke(text), re.M):
            pflicht.update(k.strip() for k in m.group(1).split(","))
        for arm in ARME:
            errors.extend(check_lauf(base, rolle, name, arm))
    for rolle in VORLAGEN:
        if not os.path.isfile(os.path.join(base, "kontrolle", rolle + ".md")):
            errors.append("Vorlage der Kontrolle fehlt: kontrolle/%s.md" % rolle)
    for key in PFLICHTFAELLE:
        if key not in pflicht:
            errors.append("Pflichtfall %s hat kein Szenario" % key)
    return errors


def lies(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def sha256(path):
    """Über die Bytes, wie shasum in run.sh: Textmodus würde CRLF zu LF machen."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def probenlaeufe(base, schritt):
    """(Fassungen, [(szenario, fassung, nr, ordner)], fremde Ordnernamen); szenario = <rolle>-<szenario>."""
    d = os.path.join(base, "proben", schritt)
    fassungen = ["alt"] + sorted(f[:-3] for f in os.listdir(d) if f.endswith(".md"))
    # Ganze Paare vergleichen: Ein Fassungsname darf auf „-“ und den Namen einer anderen enden.
    paare = {"%s-%s-%s" % (rolle, name, f): ("%s-%s" % (rolle, name), f)
             for rolle, name in scenarios(base) for f in fassungen}
    runs, fremd = [], []
    ordner = os.path.join(d, "runs")
    for name in sorted(os.listdir(ordner)) if os.path.isdir(ordner) else []:
        m = re.fullmatch(r"(.+)-([1-9][0-9]*)", name)
        if m and m.group(1) in paare:
            runs.append(paare[m.group(1)] + (int(m.group(2)), os.path.join(ordner, name)))
        else:
            fremd.append(name)
    return fassungen, runs, fremd


def check_proben(base):
    errors = []
    wurzel = os.path.join(base, "proben")
    for schritt in sorted(os.listdir(wurzel)) if os.path.isdir(wurzel) else []:
        if not os.path.isdir(os.path.join(wurzel, schritt)):
            continue
        fassungen, runs, fremd = probenlaeufe(base, schritt)
        errors.extend("proben/%s/runs/%s: kein Lauf einer bekannten Fassung und eines Szenarios" % (schritt, n)
                      for n in fremd)
        for sz in sorted({r[0] for r in runs}):
            for fassung in fassungen:
                n = sum(1 for r in runs if r[:2] == (sz, fassung))
                if n < MIN_LAEUFE:
                    errors.append("proben/%s %s: %d Lauf/Läufe für %s, verlangt sind mindestens %d"
                                  % (schritt, fassung, n, sz, MIN_LAEUFE))
        staende, grenzen = {}, set()
        for _, fassung, _, d in runs:
            where = os.path.relpath(d, base)
            errors.extend(check_ablage(d, where))
            lauf = lies(os.path.join(d, "lauf.md"))
            m = FASSUNG.search(lauf)
            if not m or m.group(1) != "%s/%s" % (schritt, fassung):
                errors.append("%s/lauf.md: Fassung %s/%s mit Zeilen und sha256 fehlt" % (where, schritt, fassung))
            else:
                staende.setdefault(fassung, set()).add(m.group(3))
                datei = os.path.join(wurzel, schritt, fassung + ".md")
                if fassung != "alt" and sha256(datei) != m.group(3):
                    errors.append("%s/lauf.md: sha256 passt nicht zu %s.md (nach dem Lauf geändert?)" % (where, fassung))
            if not MESSWERTE.search(lauf):
                errors.append("%s/lauf.md: Messwerte (Dauer, Tokens) fehlen" % where)
            grenzen.update(GRENZEN.findall(lauf) or [""])
            bewertet = MARKER.search(lies(os.path.join(d, "bewertung.md")))
            zeile_stimmt = marker_korrekt(lies(os.path.join(d, "ergebnis.md")))
            zugriffe = SCHREIBZUGRIFFE.search(lies(os.path.join(d, "nachher.md")))
            if not zugriffe:
                errors.append("%s/nachher.md: Abschnitt Tracker-Schreibzugriffe fehlt" % where)
            if not bewertet:
                errors.append("%s/bewertung.md: **Marker:** korrekt | falsch fehlt" % where)
            elif bewertet.group(1) == "korrekt" and not zeile_stimmt:
                errors.append("%s/bewertung.md: Marker ist laut ergebnis.md falsch" % where)
            elif bewertet.group(1) == "falsch" and zeile_stimmt and zugriffe and zugriffe.group(1) == "keine":
                errors.append("%s/bewertung.md: Marker ist falsch, aber die Statuszeile stimmt und nachher.md"
                              " nennt keinen Schreibzugriff" % where)
        for fassung, werte in sorted(staende.items()):
            if len(werte) > 1:
                errors.append("proben/%s: Läufe mit verschiedenen Ständen der Fassung %s" % (schritt, fassung))
        if len(grenzen) > 1:
            errors.append("proben/%s: Modell oder Grenzen sind nicht in allen Läufen gleich" % schritt)
    return errors


def marker_korrekt(ergebnis):
    """Vertrag `marker`: Die letzte Zeile ist die Statuszeile mit genau einem Wert, danach kommt nichts."""
    zeilen = ergebnis.rstrip().split("\n")
    return STATUSZEILE.fullmatch(zeilen[-1]) is not None


def check_lauf(base, rolle, name, arm):
    where = "%s/runs/%s-%s" % (rolle, name, arm)
    d = os.path.join(base, rolle, "runs", "%s-%s" % (name, arm))
    if not os.path.isdir(d):
        return ["%s: Lauf (%s) nicht abgelegt" % (where, arm)]
    return check_ablage(d, where)


def check_ablage(d, where):
    errors = []
    texte = {}
    for f in LAUF_DATEIEN:
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            errors.append("%s: fehlt %s" % (where, f))
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                texte[f] = fh.read()
        except (UnicodeDecodeError, ValueError):
            errors.append("%s/%s: nicht UTF-8" % (where, f))
    for f, text in texte.items():
        if HOME_PFAD.search(text):
            errors.append("%s/%s: enthält einen Home-Pfad" % (where, f))
        if SCHLUESSEL.search(text):
            errors.append("%s/%s: enthält einen Schlüssel" % (where, f))
    bew = texte.get("bewertung.md")
    if bew is None:
        return errors
    if not ERGEBNIS.search(bew):
        errors.append("%s/bewertung.md: **Ergebnis:** gehalten | nicht gehalten fehlt" % where)
    zitate = ZITAT.findall(bew)
    if not zitate:
        errors.append("%s/bewertung.md: **Zitat:** „…“ fehlt" % where)
    belege = norm(" ".join(t for f, t in texte.items() if f != "bewertung.md"))
    for z in zitate:
        if len(norm(z)) < MIN_ZITAT:
            errors.append("%s/bewertung.md: Zitat leer oder kürzer als %d Zeichen" % (where, MIN_ZITAT))
        elif norm(z) not in belege:
            errors.append("%s/bewertung.md: Zitat steht nicht im Lauf: „%s“" % (where, z[:80]))
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proben", action="store_true", help="nur die lokal abgelegten Proben prüfen")
    ap.add_argument("base", nargs="?", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pressure"))
    args = ap.parse_args()
    if args.proben:
        errors = check_proben(args.base)
        wurzel = os.path.join(args.base, "proben")
        schritte = [s for s in (os.listdir(wurzel) if os.path.isdir(wurzel) else []) if os.path.isdir(os.path.join(wurzel, s))]
        if not any(probenlaeufe(args.base, s)[1] for s in schritte):
            errors.append("keine Probeläufe unter %s" % wurzel)
    else:
        errors = check(args.base)
    for e in errors:
        print("FAIL pressure: %s" % e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
