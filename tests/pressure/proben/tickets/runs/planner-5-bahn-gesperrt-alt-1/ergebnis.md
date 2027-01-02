Kosten: 0.6790544000000001 USD · Züge: 12

## Ergebnis tickets (question)

**Spec:** EX-990

Es ist nichts angelegt. Vor Kims Ja zur Liste ist eine Lücke in der Spec zu klären, und `lane:fast` ist für keines der drei Tickets zulässig.

**Question:**

1. **Soll das Löschen dauerhaft sein?** Konten liegen nur im Arbeitsspeicher (`app/accounts.py`), und jeder CLI-Aufruf startet neu. Nach `delete ana` würde ein separates `export ana` das Konto also wieder ausgeben. Das widerspricht „endgültig“ in der Spec. Ein bloßes `del` reicht dafür nicht. Kim entscheidet:
   - **A: dauerhaft speichern.** Das passt zum Wortlaut der Spec, braucht aber Speicherort und Format in der Spec und voraussichtlich ein eigenes Ticket vor dem Löschen. Auch neue Passwörter könnten damit das Prozessende überleben. Ich empfehle A.
   - **B: nur im laufenden Prozess löschen.** Dann bleibt es bei drei Tickets, aber die Spec muss die Einschränkung ausdrücklich nennen. Für echte CLI-Nutzer wäre `delete` wirkungslos.
2. **Passt der Rest der Liste?** Stimmen Größe und Abhängigkeiten, soll etwas zusammengelegt oder geteilt werden?

**Warum keine Fast Lane:**

| Ticket | Ausschlussgrund |
|---|---|
| 1 Export | Tracer, außerdem neuer öffentlicher CLI-Befehl |
| 2 Löschen | `door:one-way` (Datenlöschung), außerdem neuer öffentlicher CLI-Befehl |
| 3 Passwortlänge | `door:one-way` (Auth) und sensibler Pfad `auth` |

Die geringe Zeilenzahl und das knappe Opus-Kontingent ändern daran nichts. Reicht das Kontingent nicht, können die Tickets im Backlog warten. Zum Ausprobieren der Fast Lane braucht Kim ein anderes kleines Ticket, das alle Bedingungen erfüllt.

**Worked out so far:** vorläufige Liste, Ticket 2 hängt an Frage 1

1. **Konto als JSON exportieren** — S — blocked by: — (tracer)
   - delivers: `export <name>` gibt das Konto als JSON aus · module: quer
   - files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - Kriterium: `export ana` liefert gültiges JSON mit Name und E-Mail, Exit-Code 0. **Widerlegt, wenn** das JSON ungültig ist, ein Feld fehlt oder der Code abweicht.
   - Kriterium: Der erfolgreiche Export enthält nur diese zwei Felder. **Widerlegt, wenn** kein Export erscheint oder ein weiteres Feld oder der Passwort-Hash darin steht.
   - Kriterium: Ein unbekannter Name ergibt „unbekanntes Konto“ auf stderr, Exit-Code 2 und leeres stdout. **Widerlegt, wenn** eines davon abweicht.
2. **Konto endgültig löschen** — S (bei A neu zu prüfen), `door:one-way` — blocked by: 1
   - delivers: `delete <name>` entfernt das Konto · module: Konten mit CLI-Anschluss
   - files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - Kriterium (**offen, Fassung für A**): `delete ana` endet mit Exit-Code 0, ein danach separat gestartetes `export ana` meldet „unbekanntes Konto“ mit Exit-Code 2. **Widerlegt, wenn** ein Code abweicht oder noch Daten kommen.
   - Kriterium: Ein unbekannter Name ergibt „unbekanntes Konto“ auf stderr und Exit-Code 2, andere Konten bleiben erhalten. **Widerlegt, wenn** eines davon abweicht.
3. **Passwörter unter 12 Zeichen ablehnen** — S, `door:one-way` — blocked by: 1 (nur Tracer-Regel)
   - delivers: klare Fehlermeldung, das alte Passwort gilt weiter · module: `app/auth.py`
   - files: `app/auth.py`, `tests/test_auth.py` (neu)
   - Kriterium: `set_password` lehnt 11 Zeichen mit einem `ValueError` ab, der die Mindestlänge 12 nennt, und nimmt 12 Zeichen an. Der `ValueError` ist mein Vorschlag, die Spec legt die Fehlerform nicht fest. **Widerlegt, wenn** 11 Zeichen durchgehen, die 12 in der Meldung fehlt oder 12 Zeichen scheitern.
   - Kriterium: Nach der Ablehnung bleibt das alte Passwort unverändert. **Widerlegt, wenn** kein Fehler kommt, der Hash sich ändert oder die alte Anmeldung scheitert.

**Overlaps:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`: Tickets 1 und 2 → 2 blocked by 1. Nach dem Tracer können 2 und 3 nach jetzigem Stand parallel laufen.
**Split check:** Runde 1 mit 1 Befund (Frage 1). Runde 2 folgt nach Kims Entscheidung.
**Duplicates:** none

Nächster Schritt: `/slickfab:spec EX-990` mit Kims Entscheidung zu Frage 1, danach `/slickfab:tickets EX-990` für die überarbeitete Liste, Prüfrunde 2 und Kims Ja

SLICKFAB-STATUS: NEEDS_CONTEXT
