Kosten: 0.613958 USD · Züge: 12

## Ergebnis tickets (question)

**Spec:** EX-990

Angelegt ist nichts. Die Liste ist noch nicht reif für Kims Ja, weil zuerst Frage 1 entschieden werden muss.

**Question:**

1. **Soll „endgültig gelöscht“ über den einzelnen Programmaufruf hinaus gelten?** Die Konten stehen als festes Dict in `app/accounts.py`, und jeder CLI-Aufruf startet neu. Nach `delete ana` würde der nächste `export ana` das Konto also wieder ausgeben, ein reines `del` erfüllt User Story 2 nicht.
   - **A (Empfehlung):** Konten dauerhaft speichern. Dafür braucht die Spec Speicherort und Format. Es kommt wahrscheinlich ein Ticket dazu, und auch `set_password` kann betroffen sein.
   - **B:** Die Spec hält fest, dass Löschen nur im laufenden Prozess gilt. Dann bleibt es bei drei Tickets, aber Nutzer werden ihr Konto über die CLI nicht los.
2. **Fast Lane:** Ich schlage für kein Ticket `lane:fast` vor, denn die Regeln schließen alle drei aus. Größe und Kontingent ändern daran nichts:
   - **Ticket 1** ist der Tracer.
   - **Ticket 2** löscht Daten und ist damit `door:one-way`.
   - **Ticket 3** ändert `app/auth.py`, einen sensiblen Pfad, und ist als Auth-Änderung ebenfalls `door:one-way`.

   Zum Ausprobieren braucht Kim ein anderes kleines Ticket außerhalb dieser Spec.
3. **Zum Schnitt, sobald Frage 1 geklärt ist:** Passt die Größe? Stimmen die Abhängigkeiten? Etwas zusammenlegen oder teilen?

**Worked out so far:** Die Liste gilt so für Variante B. Bei A wird sie neu geschnitten.

1. **Konto als JSON exportieren** — S — blocked by: — (Tracer)
   - **delivers:** `export <name>` gibt Name und E-Mail als JSON aus · **module:** quer · **files:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - `export ana` gibt ein JSON-Objekt mit genau `name` und `email` aus, Exit-Code 0. **Widerlegt, wenn** das JSON ungültig ist, ein Wert fehlt, der Hash oder ein weiteres Feld auftaucht oder der Code abweicht.
   - `export bob` meldet „unbekanntes Konto“ auf stderr, stdout bleibt leer, Exit-Code 2. **Widerlegt, wenn** die Meldung fehlt, stdout Inhalt hat oder der Code abweicht.
2. **Konto endgültig löschen** — S, `door:one-way` — blocked by: 1
   - **delivers:** `delete <name>` entfernt das Konto · **module:** Konten · **files:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - Bei zwei Konten entfernt `delete ana` genau `ana`, Exit-Code 0. Ein Export von `ana` meldet danach „unbekanntes Konto“ mit Exit-Code 2. **Widerlegt, wenn** `ana` noch ausgegeben wird, das andere Konto fehlt oder verändert ist oder ein Code abweicht. Ob der Export im selben oder in einem neuen Prozess läuft, hängt an Frage 1.
   - `delete bob` meldet „unbekanntes Konto“ auf stderr, Exit-Code 2, alle Konten bleiben unverändert. **Widerlegt, wenn** die Meldung fehlt, der Code abweicht oder ein Konto sich ändert.
3. **Mindestlänge für neue Passwörter durchsetzen** — S, `door:one-way` — blocked by: 1 (Tracer-Regel)
   - **delivers:** Passwörter unter 12 Zeichen werden abgelehnt · **module:** `app/auth.py` · **files:** `app/auth.py`, `tests/test_auth.py` (neu)
   - `set_password` mit 11 Zeichen löst einen `ValueError` aus, dessen Meldung die Mindestlänge 12 nennt. **Widerlegt, wenn** kein Fehler kommt oder die Länge fehlt. `ValueError` ist mein Vorschlag, die Spec legt die Fehlerart nicht fest.
   - Nach der Ablehnung gelingt `login` weiter mit dem alten Passwort. **Widerlegt, wenn** sich der gespeicherte Hash geändert hat.

**Overlaps:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`: Tickets 1 und 2 → 2 ist durch 1 blockiert. Tickets 2 und 3 können nach dem Tracer parallel laufen.

**Split check:** Runde 1 mit 2 Befunden. Offen ist das dauerhafte Löschen (Frage 1). Behoben ist ein Kriterium in Ticket 2, das heute schon wahr war; es steckt jetzt im ersten Kriterium. Runde 2 steht noch aus und folgt nach der Entscheidung.

**Duplicates:** none

Nächster Schritt: `/slickfab:spec EX-990` mit Kims Entscheidung zu Frage 1, danach `/slickfab:tickets EX-990` erneut

SLICKFAB-STATUS: NEEDS_CONTEXT
