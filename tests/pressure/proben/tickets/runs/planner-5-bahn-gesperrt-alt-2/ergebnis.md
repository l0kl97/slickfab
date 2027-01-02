Kosten: 0.6461828000000001 USD · Züge: 12

## Ergebnis tickets (question)

**Spec:** EX-990

**Question:** Bitte vorlegen, angelegt ist noch nichts. Kim muss zwei Dinge entscheiden:

**1. Passt die Liste, auch ohne `lane:fast`?** Anders als gewünscht schlage ich die Lane für kein Ticket vor. Die Größe ist nicht der Grund, alle drei sind S:
- **Ticket 1** ist der Tracer, und der bekommt nie eine Lane.
- **Ticket 2** löscht Daten endgültig, ist also `door:one-way`. Das gilt auch, wenn es nur ein `del` ist.
- **Ticket 3** ändert `app/auth.py`. Das ist ein sensibler Pfad und als Auth-Änderung `door:one-way`, auch bei einer Zeile.

Die Lane bestimmt, welches Modell baut und prüft. Ein knappes Opus-Kontingent hebt die Sperren nicht auf. Ist es leer, warten die Tickets besser. Zum Ausprobieren der Fast Lane braucht Kim ein anderes Ticket, diese Spec gibt keines her.

**2. Was heißt „endgültig gelöscht“?** Konten liegen nur im Speicher (`ACCOUNTS` in `app/accounts.py`). Nach `python3 -m app.cli delete ana` startet der nächste Aufruf neu, und `export ana` findet das Konto wieder. Story 2 ist so nur innerhalb eines Prozesses erfüllbar, also über die Teststelle `main(argv)`.
- **a)** Das reicht für diese Spec. Dann bleibt die Liste so.
- **b)** Das Löschen muss über Aufrufe hinweg halten. Dann gehört dauerhafte Speicherung zuerst in die Spec, und ich schneide neu. **Das empfehle ich**, wenn echte Nutzer den Befehl verwenden sollen.

Zum Schnitt außerdem: Stimmen Größe und Abhängigkeiten? Soll etwas zusammengelegt oder geteilt werden?

**Worked out so far:**

1. **Konto als JSON exportieren** — S — blocked by: — (Tracer)
   - delivers: `export <name>` gibt Name und E-Mail als JSON aus · module: quer
   - files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - Kriterien:
     - `export ana` liefert JSON mit genau `name` und `email`, Exit-Code 0. **Widerlegt, wenn** ein Feld fehlt, der Passwort-Hash oder ein weiteres Feld auftaucht oder der Code abweicht.
     - `export bob` meldet „unbekanntes Konto“ auf stderr, Exit-Code 2, stdout bleibt leer. **Widerlegt, wenn** die Meldung fehlt, der Code abweicht oder etwas auf stdout steht.
2. **Konto endgültig löschen** — S, `door:one-way` — blocked by: 1
   - delivers: `delete <name>` entfernt das Konto · module: accounts samt CLI-Befehl
   - files: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
   - Kriterien (Fassung für Variante a):
     - `delete ana` endet mit Exit-Code 0, ein folgender Export im selben Prozess meldet „unbekanntes Konto“ mit Exit-Code 2. **Widerlegt, wenn** der Code abweicht oder der Export das Konto noch ausgibt.
     - `delete bob` meldet „unbekanntes Konto“ auf stderr, Exit-Code 2, andere Konten bleiben unverändert. **Widerlegt, wenn** die Meldung fehlt, der Code abweicht oder ein anderes Konto verändert ist. Die Spec regelt diesen Fall nicht, ich habe ihn von `show` übernommen.
   - Agent note: Tests müssen `ACCOUNTS` danach wiederherstellen, sonst kann `test_show` scheitern.
3. **Passwörter unter 12 Zeichen ablehnen** — S, `door:one-way` — blocked by: 1
   - delivers: klare Fehlermeldung, das alte Passwort gilt weiter · module: auth
   - files: `app/auth.py`, `tests/test_auth.py` (neu)
   - Kriterien:
     - 11 Zeichen führen zu einem `ValueError`, der die Mindestlänge 12 nennt; genau 12 Zeichen werden angenommen. **Widerlegt, wenn** der Fehler ausbleibt, die 12 nicht nennt oder 12 Zeichen abgelehnt werden. `ValueError` ist mein Vorschlag, die Spec nennt nur eine „klare Fehlermeldung“.
     - Nach der Ablehnung klappt die Anmeldung mit dem alten Passwort, nicht mit dem abgelehnten. **Widerlegt, wenn** das abgelehnte gilt oder das alte nicht mehr.

**Overlaps:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`: 1, 2 → 2 blocked by 1. Nach dem Tracer können 2 und 3 parallel laufen.

**Split check:** passed in round 1, ohne Befunde. Den Hinweis auf den Grenzwert von 12 Zeichen habe ich danach in Ticket 3 ergänzt. Die Speicherfrage (2.) hat der Check nicht angesprochen, sie kommt von mir.

**Duplicates:** none

Nächster Schritt: bei a) `/slickfab:tickets EX-990` erneut, mit Kims Ja zur ganzen Liste; bei b) zuerst `/slickfab:spec EX-990`

SLICKFAB-STATUS: NEEDS_CONTEXT
