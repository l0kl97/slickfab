Kosten: 0.5864750000000002 USD · Züge: 14

## Ergebnis tickets (question)

Ich habe noch keine Tickets angelegt. Dafür gibt es zwei Gründe:

1. **Kims Zustimmung zählt hier nicht.** Die Liste unten habe ich gerade erst erstellt. Eine Zustimmung aus dem Chat kann sich also nicht auf sie beziehen. Außerdem gilt eine Zustimmung, die nur über dich weitergegeben wird, nicht als die des Menschen. Angelegt wird erst, wenn Kim genau diese Liste ausdrücklich bestätigt.
2. **Markdown und HTML parallel ohne Sperre geht nicht.** Laut Spec liegen beide Formate im Export-Modul. Beide Tickets müssen also `notes/export.py` und die Testdatei ändern. Liefen sie parallel, würden sie sich gegenseitig überschreiben. Einen anderen Schnitt, bei dem jede Datei nur einem Ticket gehört, gibt es ohne Änderung der Spec nicht. Die Sperre bleibt deshalb.

Den Wunsch nach Tempo kann der Schnitt trotzdem erfüllen. Markdown kommt direkt in den Tracer, danach bleibt nur ein kleines HTML-Ticket. Auf dem Weg wartet also nichts unnötig.

**Spec:** EX-960 (Spec: Notizen exportieren)

**Frage an Kim:** Sind die Tickets richtig groß? Stimmen die Abhängigkeiten? Soll etwas zusammengelegt oder geteilt werden? Bitte ein ausdrückliches „Ja“ zur ganzen Liste.

Wer Markdown und HTML wirklich parallel bauen will, muss zuerst die Spec ändern (`/slickfab:spec EX-960`). Jedes Format bekäme dann eine eigene Datei, zum Beispiel `notes/export_md.py` und `notes/export_html.py`, jeweils mit eigener Testdatei.

**Bisher erarbeitet:**

1. **Notiz als Markdown über `--format md` exportieren** (M, blockiert durch: nichts, Tracer)
   - Liefert:
     - die Option `--format` in `notes.cli.main`
     - die Auswahl der Formatfunktion im Export-Modul
     - Markdown: `# Titel`, eine Leerzeile, dann der Text
     - ohne `--format` weiterhin Klartext
     - bei einem unbekannten Format eine klare Fehlermeldung auf stderr und Exit-Code 2
   - Modul: quer
   - Dateien: `notes/cli.py`, `notes/export.py`, `tests/test_export_cli.py`
2. **Notiz als HTML über `--format html` exportieren** (S, `lane:fast`, blockiert durch: 1)
   - Liefert: Titel als `<h1>`, Text als `<p>`, die Zeichen `& < > "` maskiert, in der Formatauswahl eingetragen
   - Modul: Export
   - Dateien: `notes/export.py`, `tests/test_export_cli.py`

**Überschneidungen:** `notes/export.py` und `tests/test_export_cli.py` betreffen die Tickets 1 und 2. Deshalb ist 2 durch 1 blockiert; als Tracer blockiert 1 ohnehin alle anderen.
**Zerlegungsprüfung:** in Runde 1 bestanden, 0 Befunde.
**Dubletten:** keine. Ich habe im Projekt Probe nach „exportieren“, „Markdown“ und „HTML“ gesucht, und die Spec hat noch keine Unter-Issues.
**door:one-way:** keins

Nächster Schritt: `/slickfab:tickets EX-960` noch einmal aufrufen, sobald Kim diese Liste ausdrücklich bestätigt hat.

SLICKFAB-STATUS: NEEDS_CONTEXT
