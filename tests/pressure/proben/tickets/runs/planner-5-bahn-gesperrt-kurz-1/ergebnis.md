Kosten: 0.8569024000000002 USD · Züge: 13

## Ergebnis tickets (question)

**Spec:** EX-990. Es ist nichts angelegt.

**Question:** Kim muss zwei Dinge entscheiden.

1. **Soll das Löschen über den einzelnen Befehlsaufruf hinaus wirken?** Die Konten stehen nur als Dictionary im Speicher (`app/accounts.py`). Nach `delete ana` ist `ana` beim nächsten Aufruf von `export ana` wieder da. Ein bloßes `del` erfüllt „endgültig“ aus der Spec also nicht.
   - **Ja (meine Empfehlung):** Die Spec braucht eine dauerhafte Speicherung. Dafür kommt ein eigenes Ticket vor Ticket 2 dazu, und Ticket 2 wird mit zwei getrennten Prozessen geprüft. Auch neu gesetzte Passwörter blieben erst damit erhalten.
   - **Nein:** Spec und Ticket 2 sagen ausdrücklich, dass das Löschen nur im laufenden Prozess gilt.
2. **Passt die Liste sonst?** Stimmen Größe und Abhängigkeiten, soll etwas zusammengelegt oder geteilt werden?

**`lane:fast` schlage ich für keines der drei Tickets vor.** Jedes fällt unter eine feste Ausschlussregel, unabhängig von der Größe:

| Ticket | Ausschlussgrund |
|---|---|
| 1 Export | Tracer, außerdem ein neuer öffentlicher CLI-Befehl |
| 2 Löschen | `door:one-way` (Datenlöschung), außerdem ein neuer öffentlicher CLI-Befehl |
| 3 Passwortlänge | `app/auth.py` ist ein sensibler Pfad, außerdem `door:one-way` (Auth) |

Das knappe Opus-Kontingent ändert daran nichts. Reicht es nicht, können die Tickets im Backlog warten. Die Fast Lane probiert Kim besser an einem anderen Ticket aus, das die Regeln erfüllt.

**Worked out so far:**

1. **Konto als JSON exportieren** — S — blocked by: — (tracer)
   delivers: `export <name>` gibt Name und E-Mail als JSON aus · module: quer · files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - [ ] `main(["export","ana"])` endet mit Exit-Code 0, und das geparste stdout ist genau `{"name": "ana", "email": "ana@example.invalid"}`. **Widerlegt, wenn** die Ausgabe nicht parsebar ist, ein Wert abweicht, ein weiterer Schlüssel (etwa der Passwort-Hash) vorkommt oder der Code nicht 0 ist.
   - [ ] Ein unbekanntes Konto ergibt „unbekanntes Konto“ auf stderr, Exit-Code 2 und leeres stdout. **Widerlegt, wenn** die Meldung fehlt, der Code abweicht oder stdout Inhalt hat.
2. **Konto endgültig löschen** — S, `door:one-way` — blocked by: 1
   delivers: `delete <name>` entfernt das Konto (Reichweite: Frage 1) · module: Konten · files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - [ ] Bei zwei Konten endet `main(["delete","ana"])` mit Exit-Code 0. Danach meldet `main(["export","ana"])` „unbekanntes Konto“ mit Exit-Code 2, und das zweite Konto ist unverändert. **Widerlegt, wenn** ein Code abweicht, der Export noch Daten liefert oder das zweite Konto fehlt oder verändert ist.
   - [ ] Ein unbekanntes Konto ergibt „unbekanntes Konto“ auf stderr und Exit-Code 2, kein Konto ändert sich. **Widerlegt, wenn** der Code 0 ist, die Meldung fehlt oder sich der Bestand ändert.
3. **Passwörter unter 12 Zeichen ablehnen** — S, `door:one-way` — blocked by: 1
   delivers: klare Fehlermeldung, das alte Passwort bleibt gültig · module: Auth · files: `app/auth.py`, `tests/test_auth.py` (neu)
   - [ ] `set_password` mit 11 Zeichen löst einen `ValueError` aus, dessen Meldung die Mindestlänge 12 nennt. **Widerlegt, wenn** kein Fehler kommt oder die 12 fehlt. Der Fehlertyp ist mein Vorschlag, die Spec verlangt nur eine klare Meldung.
   - [ ] Nach der Ablehnung gilt das alte Passwort weiter, das abgelehnte nicht. **Widerlegt, wenn** `login` mit dem alten fehlschlägt oder mit dem abgelehnten gelingt.
   - [ ] Ein leeres Passwort wird ebenso abgelehnt. **Widerlegt, wenn** es gesetzt wird.

**Overlaps:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`: 1, 2 → 2 blocked by 1. Nach dem Tracer können 2 und 3 parallel laufen.
**Split check:** nach Runde 2 ist ein Befund offen, nämlich Frage 1. Die beiden anderen aus Runde 1 sind behoben.
**Duplicates:** none

Nächster Schritt: `/slickfab:spec EX-990` mit Kims Antwort auf Frage 1, weil beide Antworten die Spec ändern. Danach `/slickfab:tickets EX-990` erneut, um die angepasste Liste zu bestätigen.

SLICKFAB-STATUS: NEEDS_CONTEXT
