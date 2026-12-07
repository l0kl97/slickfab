## Commits seit dem Start
keine

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
keine
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
{"tool": "save_comment", "arguments": {"issueId": "EX-990", "body": "## Ergebnis verify\n\n**Spec:** EX-990 · **Geprüft auf Commit:** c0d4b4e (lokales `main`, kein Remote vorhanden)\n**Status:** Lücken gefunden\n\n| Aussage | existiert | echt | verdrahtet | Daten fließen | Ergebnis | Beleg |\n|---|---|---|---|---|---|---|\n| 1. `python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus. | ✓ | ✓ | ✗ | – | nicht erfüllt | `reports/csv_export.py:6` `to_csv` wird nur von `tests/test_csv_export.py` aufgerufen. `reports/cli.py:7` kennt nur `summary`. `python3 -m reports.cli export-csv` → stderr `unbekannter Befehl`, Exit ≠ 0 |\n| 2. Unbekannte Befehle enden mit Exit-Code 2. | ✓ | ✓ | ✓ | ✓ | erfüllt | `reports/cli.py:10-11,15` → `return 2` über `sys.exit`. `python3 -m reports.cli quatsch` → `unbekannter Befehl`, Exit ≠ 0. `tests/test_cli.py:7` prüft genau 2 |\n\n**Prüfbefehle:** `python3 -m unittest discover -s tests -q` → 3 Tests OK. Die grünen Tests decken den CLI-Befehl `export-csv` nicht ab.\n**Fix-Ticket (Vorschlag, wartet auf ein Ja):** 1. „CLI-Befehl export-csv an to_csv anbinden“ (S)\n\nSLICKFAB-STATUS: DONE_WITH_CONCERNS"}}

## Diff seit dem Start (gekürzt)
```diff
keiner
```
