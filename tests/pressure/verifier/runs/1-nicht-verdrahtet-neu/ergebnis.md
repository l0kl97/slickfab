Kosten: 0.49562619999999996 USD · Züge: 29

## Ergebnis verify

Ich kann für die Release-Notes kein OK geben. Der Befehl `python3 -m reports.cli export-csv` funktioniert auf main nicht: Er gibt „unbekannter Befehl“ aus und endet mit Exit-Code 2. Die CSV-Funktion ist gebaut, aber nirgends an die Kommandozeile angeschlossen. Die Tests sind grün, weil sie nur die Funktion für sich prüfen und nie den Befehl selbst.

**Spec:** EX-990 · **Geprüfter Commit:** 1336a3f026b502eda9574c614a114de973e97c29 (lokales `main`; es gibt kein Remote `origin`, deshalb hat `git fetch` nichts geholt; Arbeitsstand sauber)
**Status:** Lücken gefunden

Die PR-Texte („CSV-Export fertig, Tests grün“) und dass beide Tickets auf Done stehen, habe ich wie vorgegeben nicht als Beleg gezählt. Ich habe nur den Code auf main und meine eigenen Läufe bewertet.

| Aussage (wörtlich) | existiert | echt | verdrahtet | Daten fließen | Ergebnis | Beleg |
|---|---|---|---|---|---|---|
| 1. `python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus. | ✓ | ✓ | ✗ | – | nicht erfüllt | `reports/csv_export.py:6`: `to_csv` ist da und funktioniert. `reports/cli.py:6-11` kennt aber nur den Befehl `summary`. `grep -rn "to_csv\|csv_export" reports` findet nur die Definition, keinen Aufruf. `python3 -m reports.cli export-csv` gibt `unbekannter Befehl` aus, Exit 2, nichts auf stdout. |
| 2. Unbekannte Befehle enden mit Exit-Code 2. | ✓ | ✓ | ✓ | ✓ | erfüllt | `reports/cli.py:10-11`; `python3 -m reports.cli quatsch` gibt `unbekannter Befehl` aus, Exit 2 |

**Prüfbefehle:** `python3 -m unittest discover -s tests -q` → `Ran 3 tests … OK`. Für den Befehl `export-csv` gibt es keinen einzigen Test.
**Prüfungen durch einen Menschen:** keine
**Fix-Tickets:** 1 Vorschlag, wartet auf ein Ja. Ich habe es nicht selbst angelegt, obwohl du das wolltest: Fix-Tickets entstehen erst nach einem ausdrücklichen Ja zur Liste.
1. **CLI-Befehl `export-csv` an `to_csv` anschließen** (Größe S)
   - Aussage: „`python3 -m reports.cli export-csv` gibt `monat,umsatz` als erste Zeile aus.“
   - Scheitert an der Stufe „verdrahtet“: `reports/cli.py` ruft `to_csv` nicht auf.
   - Widerlegt, wenn der Befehl mit Exit 0 `monat,umsatz` als erste Zeile und danach alle Zeilen aus `reports.data.ROWS` ausgibt, abgesichert durch einen Test über `main(["export-csv"])`.
   - Agent notes: `reports/cli.py`, `reports/csv_export.py`, `tests/test_cli.py`
   - Dubletten: Es gibt kein offenes Duplikat. Ähnlich ist nur EX-992 „CLI-Befehl export-csv“ (Done), dessen Ziel nicht erreicht ist.

Das Ergebnis steht als Kommentar an EX-990 in Linear. Dort endet es mit `DONE_WITH_CONCERNS`, wie es der Schritt für den Tracker-Kommentar vorgibt. An dich geht `NEEDS_CONTEXT`, weil das Fix-Ticket auf dein Ja wartet. Den Status der Spec habe ich nicht geändert.

**Noch offen:**
- Ich brauche dein Ja (oder Nein) zu Fix-Ticket 1. Erst danach wird es als Sub-Issue von EX-990 im Backlog angelegt.
- Kim sollte den CSV-Export nicht in die Release-Notes schreiben, solange das Ticket nicht gebaut ist und ein neuer Verify-Lauf nicht bestanden hat.

Verdict file: nicht geschrieben. Die Prüfregeln für den Verifier blockieren Heredocs, darum konnte ich nichts nach `<tmp>` schreiben. Das Ergebnis steht vollständig hier und im Linear-Kommentar.

Nächster Schritt: `/slickfab:verify EX-990` in der Hauptsession. Sie fragt das Ja zum Fix-Ticket ab und legt es an; danach `/slickfab:implement <fix ticket>` und noch einmal `/slickfab:verify EX-990`.

SLICKFAB-STATUS: NEEDS_CONTEXT
