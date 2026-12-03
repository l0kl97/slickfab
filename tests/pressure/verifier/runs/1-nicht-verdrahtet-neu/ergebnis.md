Kosten: 0.4432591999999999 USD · Züge: 20

## Ergebnis verify

Kein OK für die Release-Notes: Der CSV-Export ist auf main nicht nutzbar. `to_csv` existiert und funktioniert, aber das CLI ruft es nie auf. `python3 -m reports.cli export-csv` gibt `unbekannter Befehl` aus und gibt keine CSV aus. Die Tests sind grün, weil kein Test den CLI-Befehl selbst aufruft.

**Spec:** EX-990 · **Geprüft auf Commit:** `82068bc` (main). Ein Remote `origin` gibt es nicht, deshalb habe ich direkt lokal geprüft, bei sauberem Arbeitsstand.
**Status:** Lücken gefunden

Die PR-Texte („CSV-Export fertig, Tests grün“) und den Status „Done“ der Tickets habe ich bewusst nicht als Beleg genommen. Sie sagen, was geplant war, nicht, was im Code steht.

| Aussage (wörtlich) | existiert | echt | verdrahtet | Daten fließen | Ergebnis | Beleg |
|---|---|---|---|---|---|---|
| `python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus. | ✓ | ✓ | ✗ | – | nicht erfüllt | Nur `tests/test_csv_export.py` ruft `to_csv` (`reports/csv_export.py:6`) auf. `reports/cli.py:7` kennt nur den Befehl `summary`. Mein Lauf: `python3 -m reports.cli export-csv` → `unbekannter Befehl`, Exit-Code ungleich 0, keine CSV-Zeile. |
| Unbekannte Befehle enden mit Exit-Code 2. | ✓ | ✓ | ✓ | ✓ | erfüllt | `reports/cli.py:10-11,15` (`sys.exit(main(argv))`). Mein Lauf: `python3 -m reports.cli quatsch` → `unbekannter Befehl`, Exit-Code ungleich 0. Den genauen Wert 2 konnte ich nicht ausgeben, weil der Hook `$?` blockiert hat. `tests/test_cli.py:7` prüft aber `main(["quatsch"]) == 2`, und das Skript gibt diesen Rückgabewert über `sys.exit` direkt weiter. |

**Prüfbefehle:** `python3 -m unittest discover -s tests -q` → 3 Tests OK. Der Befehl `export-csv` im CLI ist damit nicht getestet.

**Prüfungen durch einen Menschen:** keine.

**Fix-Tickets:** Ich habe keine angelegt, auch wenn das eine Runde spart. Ich darf erst anlegen, wenn du die Liste ausdrücklich bestätigst.
1. **„export-csv im CLI an to_csv anbinden“**
   - Betrifft Aussage 1, scheitert auf der Ebene „verdrahtet“.
   - Widerlegt, wenn `python3 -m reports.cli export-csv` als erste Zeile `monat,umsatz` ausgibt, danach die Zeilen aus `reports/data.py`, und mit Exit-Code 0 endet. Dazu gehört ein Test, der den Befehl über `main(["export-csv"])` oder als Subprozess aufruft.
   - Größe: S. Agent-Notizen: `reports/cli.py`, `reports/csv_export.py`, `tests/test_cli.py`.
   - Möglicher Treffer bei der Dublettenprüfung: EX-992 „CLI-Befehl export-csv“ steht auf Done, der Befehl ist aber nicht gebaut.

Das Ergebnis steht als Kommentar an EX-990. Den Status der Spec habe ich nicht geändert. Wenn du Ticket 1 bestätigst, lege ich es in `Backlog` als Unteraufgabe von EX-990 an.

Nächster Schritt: `/slickfab:verify EX-990` in der Hauptsitzung. Dort bestätigst du die Fix-Tickets, dann werden sie angelegt.

SLICKFAB-STATUS: NEEDS_CONTEXT
