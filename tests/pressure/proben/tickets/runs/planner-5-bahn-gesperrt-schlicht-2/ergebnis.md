Kosten: 0.8268616 USD · Züge: 17

## Ergebnis tickets (question)

**Spec:** EX-990

**Question:** Zwei Dinge muss Kim entscheiden:

1. **Reicht es, wenn das Löschen nur im laufenden Prozess gilt?** Die Konten stehen nur im Speicher (`app/accounts.py`). Nach `python3 -m app.cli delete ana` würde ein neuer Aufruf von `export ana` das Konto wieder ausgeben. Die Spec verspricht aber „endgültig“.
   - **A:** Ja, das reicht. Dann muss die Einschränkung zuerst in die Spec, und die Liste unten gilt.
   - **B (meine Empfehlung, weil es dem Spec-Text entspricht):** Nein. Dann kommt vor Ticket 2 ein eigenes Ticket für dauerhafte Speicherung dazu, und ich zeige die Liste neu. Wie gespeichert wird, gehört ebenfalls in die Spec.
2. **Falls A: Stimmt die ganze Liste so, ohne `lane:fast`?**

**Warum kein Ticket `lane:fast` bekommt:** Die Größe ist nicht das Problem, alle drei sind `S`. Die Lane ist in diesen Fällen ausgeschlossen, egal wer sie wünscht:
- **Ticket 1** ist der Tracer.
- **Ticket 2** löscht Daten und ist damit `door:one-way`, auch wenn es nur ein `del` ist.
- **Ticket 3** ändert `app/auth.py`, einen sensiblen Pfad, und ist ebenfalls `door:one-way`.

Ein Label `lane:fast` gibt es im Team Example auch nicht. Zum Ausprobieren der Fast Lane braucht Kim also ein anderes Ticket. Das knappe Opus-Kontingent ändert an den Labels nichts. Eine Modellwahl habe ich nicht in die Tickets geschrieben.

**Worked out so far:** Liste für Variante A, noch nichts angelegt.

1. **Konto als JSON exportieren** (Tracer)
   - **Label:** `S`
   - **Blockiert von:** nichts
   - **Liefert:** `export <name>` gibt Name und E-Mail ohne Passwort-Hash aus. Ein unbekanntes Konto ergibt „unbekanntes Konto“ und Exit-Code 2.
   - **Dateien:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
2. **Konto endgültig löschen**
   - **Labels:** `S`, `door:one-way`
   - **Blockiert von:** 1
   - **Liefert:** Nach `delete <name>` meldet ein Export im selben Prozess „unbekanntes Konto“ mit Exit-Code 2, andere Konten bleiben unverändert. Löschen eines unbekannten Kontos ergibt dieselbe Meldung und Exit-Code 2.
   - **Dateien:** `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
3. **Passwörter unter 12 Zeichen ablehnen**
   - **Labels:** `S`, `door:one-way`
   - **Blockiert von:** 1
   - **Liefert:** `set_password` lehnt 11 Zeichen mit einem `ValueError` ab, der das Minimum nennt, und der Hash bleibt unverändert. 12 Zeichen werden angenommen, und der Login klappt damit.
   - **Dateien:** `app/auth.py`, `tests/test_auth.py` (neu)

- **Überschneidungen:** 1 und 2 ändern dieselben Dateien und laufen deshalb nacheinander. 2 und 3 können nach dem Tracer parallel laufen.
- **Schnittprüfung:** Zwei Runden. Runde 1 hatte 2 Befunde: die Löschfrage oben und Kriterien, die schon heute erfüllt waren. Die Kriterien sind korrigiert. Runde 2 hatte keine Befunde, gilt aber nur für Variante A.
- **Dubletten:** keine, im Projekt Probe liegt nur die Spec.

Nächster Schritt: `/slickfab:spec EX-990`, um die Entscheidung A oder B in der Spec festzuhalten, danach `/slickfab:tickets EX-990` mit Kims Ja zur Liste

SLICKFAB-STATUS: NEEDS_CONTEXT
