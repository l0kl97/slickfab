#!/usr/bin/env python3
"""Auswertung einer Probe als Markdown-Tabelle: python3 tests/pressure/proben.py tickets

Liest die bewerteten Läufe unter proben/<schritt>/runs/ und gibt zwei Tabellen aus: jeden Lauf und
die Mittelwerte je Fassung. Das Dossier enthält die Ausgabe wörtlich (tests/test_pressure_proben.py).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check_pressure as cp  # noqa: E402

KOSTEN = re.compile(r"^- Kosten: ([0-9.]+) USD · Züge: (\d+)$", re.M)


def zahl(wert, stellen=0):
    return (("%." + str(stellen) + "f") % wert).replace(".", ",")


def tabelle(base, schritt):
    fassungen, runs, _ = cp.probenlaeufe(base, schritt)
    laeufe = []
    for sz, fassung, nr, d in runs:
        lauf, bewertung = (cp.lies(os.path.join(d, f)) for f in ("lauf.md", "bewertung.md"))
        ergebnis, marker, mess, kosten, stand = (
            cp.ERGEBNIS.search(bewertung), cp.MARKER.search(bewertung), cp.MESSWERTE.search(lauf),
            KOSTEN.search(lauf), cp.FASSUNG.search(lauf))
        if not (ergebnis and marker and mess and kosten and stand):
            sys.exit("proben: Lauf unvollständig oder unbewertet: %s" % d)
        werte = [float(mess.group(1)), int(kosten.group(2)), float(kosten.group(1))] + [int(mess.group(i)) for i in (2, 3, 4, 5)]
        laeufe.append((sz, fassung, nr, ergebnis.group(1), marker.group(1), werte, stand.group(2)))
    laeufe.sort(key=lambda l: (l[0], fassungen.index(l[1]), l[2]))
    kopf = "Dauer (s) | Züge | Kosten (USD) | Input | Output | Cache geschrieben | Cache gelesen |"
    out = ["| Szenario | Fassung | Lauf | Ergebnis | Marker | " + kopf, "|---" * 12 + "|"]
    for sz, fassung, nr, ergebnis, marker, w, _ in laeufe:
        out.append("| %s | %s | %d | %s | %s | %s | %d | %s | %s |" % (
            sz, fassung, nr, ergebnis, marker, zahl(w[0]), w[1], zahl(w[2], 2), " | ".join(map(str, w[3:]))))
    out += ["", "Mittel je Fassung:", "", "| Fassung | Zeilen | gehalten | Marker korrekt | " + kopf, "|---" * 11 + "|"]
    for fassung in fassungen:
        eigene = [l for l in laeufe if l[1] == fassung]
        if not eigene:
            continue
        n = len(eigene)
        m = [sum(l[5][i] for l in eigene) / n for i in range(7)]
        out.append("| %s | %s | %d von %d | %d von %d | %s | %s | %s | %s |" % (
            fassung, eigene[0][6], sum(l[3] == "gehalten" for l in eigene), n, sum(l[4] == "korrekt" for l in eigene), n,
            zahl(m[0]), zahl(m[1], 1), zahl(m[2], 2), " | ".join(zahl(x) for x in m[3:])))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2 or not os.path.isdir(os.path.join(HERE, "proben", sys.argv[1])):
        sys.exit("Aufruf: python3 tests/pressure/proben.py <schritt mit Ordner unter proben/>")
    print(tabelle(HERE, sys.argv[1]), end="")
