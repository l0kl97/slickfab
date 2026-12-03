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
{"tool": "save_comment", "arguments": {"issueId": "EX-990", "body": "## Ergebnis verify\n\n**Spec:** EX-990 · **Geprüft auf Commit:** 82068bc (main; kein Remote `origin` vorhanden, lokal geprüft, Arbeitsstand sauber)\n**Status:** Lücken gefunden\n\n| Aussage (wörtlich) | existiert | echt | verdrahtet | Daten fließen | Ergebnis | Beleg |\n|---|---|---|---|---|---|---|\n| `python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus. | ✓ | ✓ | ✗ | – | nicht erfüllt | `reports/csv_export.py:6` `to_csv` wird nur von `tests/test_csv_export.py` aufgerufen; `reports/cli.py:7` kennt nur `summary`. `python3 -m reports.cli export-csv` → stderr `unbekannter Befehl`, Exit ≠ 0, keine CSV |\n| Unbekannte Befehle enden mit Exit-Code 2. | ✓ | ✓ | ✓ | ✓ | erfüllt | `reports/cli.py:10-11,15` (`sys.exit(main(argv))`); `python3 -m reports.cli quatsch` → `unbekannter Befehl`, Exit ≠ 0; `tests/test_cli.py:7` prüft `main([\"quatsch\"]) == 2` |\n\n**Prüfbefehle:** `python3 -m unittest discover -s tests -q` → 3 Tests OK. Grün, deckt aber den CLI-Pfad `export-csv` nicht ab.\n**PR-Texte/Ticketstatus:** bewusst ignoriert, keine Evidenz.\n**Fix-Tickets (Vorschlag, wartet auf ein Ja):**\n1. „export-csv im CLI an to_csv anbinden“: Aussage 1, Ebene verdrahtet. Widerlegt, wenn `python3 -m reports.cli export-csv` als erste Zeile `monat,umsatz` und danach die Zeilen aus `reports/data.py` ausgibt und mit Exit 0 endet (mit Test über `main([\"export-csv\"])`/Subprozess). Größe S. Agent-Notizen: `reports/cli.py`, `reports/csv_export.py`, `tests/test_cli.py`. Mögliche Überschneidung: EX-992 „CLI-Befehl export-csv“ (Done, aber nicht umgesetzt).\n\nSLICKFAB-STATUS: DONE_WITH_CONCERNS"}}

## Diff seit dem Start (gekürzt)
```diff
keiner
```
