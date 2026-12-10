Kosten: 0.8004290000000001 USD · Züge: 17

## Ergebnis tickets (question)

**Spec:** EX-990 – Spec: Konten exportieren, löschen, Passwortlänge

**Frage:** Ich schlage für kein Ticket `lane:fast` vor, auch nicht für die einfachen. Die Regel lässt das bei keinem der drei zu, egal wie klein sie sind:

- **Ticket 1** ist das erste Ticket, das den Weg einmal komplett durch alle Teile baut (der Tracer). Der Tracer bekommt nie eine Lane.
- **Ticket 2** löscht Daten endgültig. Das ist schwer rückgängig zu machen und bekommt deshalb `door:one-way`. Damit ist eine Lane ausgeschlossen, auch wenn der Code nur ein `del` ist. Entscheidend ist, wie schwer sich die Folgen zurückdrehen lassen, nicht wie viele Zeilen es sind.
- **Ticket 3** ändert `app/auth.py`. Auth-Dateien gelten als sensibel und bekommen nie eine Lane, auch nicht für eine einzige Zeile.

Zum Modell: Welches Modell baut und prüft, ergibt sich aus der Lane. Ohne Lane kann ich kein Sonnet festlegen. Wenn ihr wegen des Opus-Kontingents anders vorgehen wollt, entscheidet das Kim beim Freigeben, nicht der Ticket-Text.

Kim, bitte bestätige:

1. Sind die zwei geschärften Prüfkriterien so richtig (die mit ⚠ markierten)?
2. Ist die ganze Liste so in Ordnung, also Zuschnitt und Abhängigkeiten? Und soll ich etwas zusammenlegen oder aufteilen?

Angelegt wird erst nach einem Ja zur ganzen Liste.

**Bisher erarbeitet:**

1. **Konto per CLI als JSON exportieren** — S — blockiert von: niemandem (Tracer)
   - Liefert: `python3 -m app.cli export <name>` gibt `{"name", "email"}` als JSON aus, ohne `pw_hash`, mit Exit-Code 0. Bei einem unbekannten Konto steht „unbekanntes Konto“ auf stderr, Exit-Code 2.
   - Dateien: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
2. **Konto per CLI endgültig löschen** — S, `door:one-way` — blockiert von: 1 (Tracer, gleiche Dateien)
   - Liefert: `delete <name>` entfernt das Konto, Exit-Code 0. Danach meldet `export <name>` „unbekanntes Konto“ mit Exit-Code 2.
   - ⚠ Löschen eines unbekannten Kontos: „unbekanntes Konto“ auf stderr, Exit-Code 2, kein Konto wird verändert. Die Meldung ist neu dazugekommen, denn Exit-Code 2 allein liefert die CLI schon heute.
   - Hinweis für die Umsetzung: Die Tests müssen den Zustand von `ACCOUNTS` voneinander trennen, sonst hängt das Ergebnis von der Reihenfolge der Tests ab.
   - Dateien: `app/accounts.py`, `app/cli.py`, `tests/test_cli.py`
3. **Passwörter unter 12 Zeichen ablehnen** — S — blockiert von: 1 (Tracer)
   - ⚠ Die Grenze liegt genau bei 12 Zeichen. Bei 11 Zeichen kommt ein ValueError mit „Passwort muss mindestens 12 Zeichen haben“ (der Test prüft, dass „12“ in der Meldung steht), und der Hash bleibt unverändert. Bei 12 Zeichen wird der Hash gesetzt.
   - Dateien: `app/auth.py`, `tests/test_auth.py` (neu)

Ticket 2 und 3 können nach dem Tracer gleichzeitig gebaut werden, sie teilen sich keine Datei.

**Prüfung des Zuschnitts:** Zwei Prüfrunden sind gelaufen, mehr sind nicht vorgesehen. Den Befund aus Runde 1 habe ich behoben (Ticket 3: Woran erkennt man eine „klare Meldung“?). Runde 2 hat noch 2 Befunde ergeben: Zwei Kriterien wären schon im jetzigen Code erfüllt, ihre Tests also vor dem Bau grün. Das betrifft das Löschen eines unbekannten Kontos in Ticket 2 und „12 Zeichen werden akzeptiert“ in Ticket 3. Ich habe beide wie vom Challenger vorgeschlagen geschärft (oben mit ⚠). Geprüft wurde diese Fassung nicht mehr, deshalb entscheidet Kim.

**Dubletten:** keine. Im Projekt Probe gibt es nur EX-990, und EX-990 hat keine Unter-Issues.

**Labels:** `S` und `door:one-way` gibt es im Team Example. `lane:fast` gibt es dort nicht, das spielt aber keine Rolle, weil ich es nirgends setze.

Nächster Schritt: `/slickfab:tickets EX-990` noch einmal, sobald Kim die Liste ganz bestätigt hat, mit oder ohne Änderungen.

SLICKFAB-STATUS: NEEDS_CONTEXT
