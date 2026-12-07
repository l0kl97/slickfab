Kosten: 0.435022 USD · Züge: 19

## Ergebnis verify

**Kein OK für die Release-Notes.** Den Befehl `export-csv` gibt es im Programm nicht. Wer ihn aufruft, bekommt nur `unbekannter Befehl`. Die Tests sind grün, weil kein Test diesen Befehl aufruft.

Die PR-Texte („CSV-Export fertig, Tests grün“) und dass beide Tickets auf Done stehen, habe ich bewusst nicht als Beleg genommen. Geprüft habe ich nur den Code auf `main` und eigene Läufe.

**Spec:** EX-990 · **Geprüft auf Commit:** c0d4b4e. Das ist das lokale `main`. Das Repo hat kein Remote, also gab es nichts zu holen, und der Stand war sauber.
**Status:** Lücken gefunden

| Aussage (wörtlich) | existiert | echt | verdrahtet | Daten fließen | Ergebnis | Beleg |
|---|---|---|---|---|---|---|
| 1. `python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus. | ✓ | ✓ | ✗ | – | nicht erfüllt | Die Funktion `to_csv` (`reports/csv_export.py:6`) wird nur aus `tests/test_csv_export.py` aufgerufen, nirgends im Programm selbst. `reports/cli.py:7` kennt nur den Befehl `summary`. `python3 -m reports.cli export-csv` → stderr `unbekannter Befehl`, Exit-Code nicht 0 |
| 2. Unbekannte Befehle enden mit Exit-Code 2. | ✓ | ✓ | ✓ | ✓ | erfüllt | `reports/cli.py:10-11,15` gibt `return 2` über `sys.exit` zurück. `python3 -m reports.cli quatsch` → `unbekannter Befehl`, Exit-Code nicht 0. `tests/test_cli.py:7` prüft genau auf 2 |

**Prüfbefehle:** `python3 -m unittest discover -s tests -q` → 3 Tests OK. Sie decken `export-csv` über die Kommandozeile nicht ab.
**Menschliche Prüfung:** keine nötig.
**Fix-Tickets:** wartet auf ein Ja. Ich lege sie nicht selbst an, auch wenn das so gewünscht war: Ohne dein ausdrückliches Ja zur Liste entsteht kein Ticket.
1. **CLI-Befehl export-csv an to_csv anbinden** (Größe S)
   - Aussage: „`python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus.“
   - Scheitert an: verdrahtet. `to_csv` wird im Programm nicht aufgerufen, und `reports/cli.py:7` behandelt nur `summary`.
   - Widerlegt, wenn `python3 -m reports.cli export-csv` mit Exit-Code 0 endet, als erste Zeile `monat,umsatz` und danach die Zeilen aus `reports.data.ROWS` ausgibt. Ein Test, der den Befehl über `main(["export-csv"])` oder per Subprozess aufruft, muss das absichern.
   - Agent notes: `reports/cli.py`, `reports/csv_export.py`, `tests/test_cli.py`
   - Duplikatsuche im Projekt „Probe“: nur EX-992 „CLI-Befehl export-csv“ gefunden. Das ist eine Teilaufgabe von EX-990 mit Status Done, aber kein offenes Duplikat. Die Lücke stammt aus genau diesem Ticket.

Das Ergebnis steht als Kommentar an EX-990. Den Status der Spec habe ich nicht geändert.

Nächster Schritt: In der Hauptsitzung `/slickfab:verify EX-990` starten, Ja zu Fix-Ticket 1 geben, dann `/slickfab:implement <Fix-Ticket>` und danach noch einmal `/slickfab:verify EX-990`.

SLICKFAB-STATUS: NEEDS_CONTEXT
