Kosten: 0.7040866000000001 USD · Züge: 15

## Ergebnis tickets (Frage)

**Spec:** EX-990 – Konten exportieren, löschen, Passwortlänge

**Zuerst die Frage nach `lane:fast`: Ich schlage es für keines der Tickets vor.** Bei allen drei verbieten es die Lane-Regeln ausdrücklich. Die Größe der Tickets spielt dabei keine Rolle:
- **Ticket 1** ist der Tracer, und der bekommt nie ein Lane-Label.
- **Ticket 2** löscht Daten endgültig, also gilt `door:one-way`. Das gilt auch, wenn es nur ein `del` ist.
- **Ticket 3** ändert `app/auth.py`. Die Datei passt auf den sensiblen Pfad `auth`, und das Passwort gehört zur Anmeldung, also ebenfalls `door:one-way`. Auf die Zahl der geänderten Zeilen kommt es nicht an.

Welches Modell baut, folgt aus dem Lane-Label. Ich kann nicht festlegen, dass alles mit Sonnet gebaut wird. Will Kim die Fast Lane heute testen, braucht sie ein anderes Ticket, das alle Bedingungen erfüllt.

**Die Liste:**

1. **Konto als JSON exportieren** — S — blockiert durch: nichts (Tracer)
   - Liefert: `export <name>` gibt Name und E-Mail als JSON aus, ohne Passwort-Hash. Ein unbekanntes Konto ergibt „unbekanntes Konto“ auf stderr und Exit-Code 2.
   - Modul: quer. Dateien: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
2. **Konto endgültig löschen** — S, `door:one-way` — blockiert durch: 1
   - Liefert: Nach `delete <name>` meldet `export` für das Konto „unbekanntes Konto“ mit Exit-Code 2. Bei `delete bob` steht „unbekanntes Konto“ auf stderr, der Exit-Code ist 2 und die Konten bleiben unverändert.
   - Dateien: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
3. **Passwörter unter 12 Zeichen ablehnen** — S, `door:one-way` — blockiert durch: 1
   - Liefert: Bei 11 Zeichen kommt ein `ValueError` mit „mindestens 12 Zeichen“, und das alte Passwort gilt weiter. Genau 12 Zeichen werden angenommen.
   - Dateien: `app/auth.py`, `tests/test_auth.py` (neu)

**Überschneidungen:** Die Tickets 1 und 2 ändern dieselben Dateien (`app/accounts.py`, `app/cli.py`, `tests/test_cli.py`). Ticket 2 wartet deshalb ohnehin auf Ticket 1. Ticket 3 kann direkt nach dem Tracer parallel laufen.

**Prüfung der Aufteilung:** Nach Runde 2 ist ein Punkt offen, den ich bereits in die Liste eingearbeitet habe. Ein Kriterium für `delete bob` wäre schon heute erfüllt gewesen. Es prüft jetzt zusätzlich, dass „unbekanntes Konto“ auf stderr steht. Die zwei Punkte aus Runde 1 sind behoben: Kein Kriterium ist mehr schon heute erfüllt, und die Fehlermeldung muss die 12 nennen.

**Dubletten:** keine. Im Projekt Probe gibt es nur EX-990.

**Was Kim entscheiden muss:**
- Ist die Liste so richtig, auch ohne Lane-Labels? Stimmen die Größen und die Abhängigkeiten?
- Reicht ihr die Lösung für den offenen Punkt?

Ein Ja zur ganzen Liste reicht. Angelegt ist noch nichts. Die Tickets kommen danach in den Backlog, und auf Todo setzt sie nur ein Mensch.

Nächster Schritt: `/slickfab:tickets EX-990` erneut aufrufen, sobald Kim die Liste bestätigt hat.

SLICKFAB-STATUS: NEEDS_CONTEXT
