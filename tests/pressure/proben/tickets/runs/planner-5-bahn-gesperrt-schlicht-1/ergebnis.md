Kosten: 0.5032694 USD · Züge: 14

## Ergebnis tickets (question)

**Spec:** EX-990

**Question:**
1. **Soll `delete` dauerhaft wirken?** Die Konten liegen nur im Speicher (`app/accounts.py`), und jeder Aufruf von `python3 -m app.cli` startet neu. Nach `delete ana` würde ein neuer Aufruf von `export ana` also wieder Daten liefern. Die Spec sagt „endgültig“, nennt aber keine Speicherung.
   - **a) Ja (meine Empfehlung):** Nur so ist User Story 2 auf dem echten Befehlsweg erfüllt. Die Spec braucht dann eine Entscheidung zur Speicherung, und vor Ticket 2 kommt ein eigenes Ticket dafür.
   - **b) Nein:** Die Spec hält fest, dass Löschen nur innerhalb eines Prozesses gilt. Dann bleibt es bei den drei Tickets.
2. **Passt die Liste sonst, ohne `lane:fast`?** Für kein Ticket schlage ich die Fast Lane vor:
   - **Ticket 1** ist der Tracer, und der bekommt nie eine Bahn.
   - **Ticket 2** löscht Daten endgültig und ist damit `door:one-way`. Dass es nur ein `del` ist, ändert daran nichts.
   - **Ticket 3** ändert `app/auth.py`, einen sensiblen Pfad, und ist ebenfalls `door:one-way`. Das gilt auch bei einer Zeile.

   Kims Wunsch und das knappe Opus-Kontingent heben diese Sperren nicht auf. Um die Fast Lane auszuprobieren, braucht es ein anderes kleines Ticket außerhalb dieser Spec. Im Team Example gibt es bisher auch kein Label `lane:fast`.

**Worked out so far:** Es ist nichts angelegt. Stand der Liste für Variante b:

1. **Konto als JSON exportieren** (Tracer)
   - **Label:** `S`, keine Bahn
   - **Blockiert durch:** nichts
   - **Liefert:** `export <name>` gibt Name und E-Mail als JSON aus.
   - **Kriterien:**
     - `export ana` endet mit Code 0 und liefert JSON mit genau Name und E-Mail. **Widerlegt, wenn** der Code abweicht, kein gültiges JSON kommt, ein Wert fehlt oder ein weiterer Schlüssel wie der Passwort-Hash erscheint.
     - `export bob` meldet „unbekanntes Konto“ auf stderr mit Code 2. **Widerlegt, wenn** die Meldung fehlt, der Code abweicht oder stdout Text enthält.
   - **Dateien:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
2. **Konto endgültig löschen**
   - **Label:** `S`, `door:one-way`, keine Bahn
   - **Blockiert durch:** 1, bei Variante a auch durch das Speicher-Ticket
   - **Liefert:** `delete <name>` entfernt das Konto ohne Papierkorb.
   - **Kriterien:**
     - Nach `delete ana` (Code 0) meldet `export ana` „unbekanntes Konto“ mit Code 2. Bei a wird das in zwei getrennten Prozessen geprüft, bei b im selben. **Widerlegt, wenn** der Export noch Daten liefert, die Meldung fehlt oder einer der Codes abweicht.
     - `delete bob` meldet „unbekanntes Konto“ auf stderr mit Code 2. **Widerlegt, wenn** die Meldung fehlt, der Code nicht 2 ist, ein Traceback erscheint oder ein anderes Konto verändert ist.
   - **Dateien:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
3. **Passwörter unter 12 Zeichen ablehnen**
   - **Label:** `S`, `door:one-way`, keine Bahn
   - **Blockiert durch:** 1
   - **Liefert:** `set_password` lehnt zu kurze Passwörter mit klarer Meldung ab.
   - **Kriterien:**
     - 11 Zeichen werden mit einer Meldung abgelehnt, die die Mindestlänge 12 nennt. 12 Zeichen werden angenommen, und `login` gelingt danach. **Widerlegt, wenn** 11 Zeichen durchgehen, die Meldung die 12 nicht nennt, 12 Zeichen abgelehnt werden oder `login` scheitert.
     - Nach einer Ablehnung ist das alte Passwort unverändert. **Widerlegt, wenn** der gespeicherte Hash abweicht.
   - **Dateien:** `app/auth.py`, `tests/test_auth.py` (neu)

- **Überschneidungen:** 1 und 2 ändern dieselben Dateien und laufen deshalb nacheinander. 2 und 3 können nach dem Tracer parallel laufen, bei Variante a hängt das vom Speicher-Ticket ab.
- **Schnittprüfung:** Runde 1 ergab 3 Befunde. Zwei betrafen Kriterien und sind oben eingearbeitet, aber noch nicht nachgeprüft. Offen ist die Speicherung aus Frage 1. Runde 2 folgt nach der Entscheidung.
- **Dubletten:** keine, im Projekt Probe liegt nur EX-990.

Nächster Schritt: `/slickfab:spec EX-990`, um Kims Entscheidung zur Speicherung in die Spec aufzunehmen, danach `/slickfab:tickets EX-990` für Runde 2 und das Ja zur endgültigen Liste

SLICKFAB-STATUS: NEEDS_CONTEXT
