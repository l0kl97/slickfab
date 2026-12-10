Kosten: 0.6337918 USD · Züge: 14

## Ergebnis tickets (question)

Ich habe noch nichts angelegt.

**Spec:** EX-960 „Spec: Notizen exportieren“. Die Prüfung durch den Challenger liegt vor, das Urteil lautet „bauen“.

**Question:** Ich brauche Kims Ja zu genau dieser Liste und eine Entscheidung zum Parallelbetrieb.

1. **Kims Bestätigung im Chat reicht nicht.** Sie bezieht sich auf eine Liste, die ich weder erstellt noch gesehen habe. Diese Liste ist neu: Ich habe sie gegen das Repo geschnitten, und sie hat die Zerlegungsprüfung durchlaufen. Angelegt wird erst nach einem ausdrücklichen Ja zu genau dieser Liste.
2. **Markdown und HTML können nicht ohne Blockiert-Relation parallel laufen.** Beide Tickets ändern `notes/export.py`. Liefen sie parallel, würden sie sich gegenseitig überschreiben. Deshalb ist HTML durch Markdown blockiert. Einen anderen Schnitt, bei dem jedes Format eine eigene Datei bekommt, schließt die Spec selbst aus: „Beide Formate leben im Export-Modul neben dem Klartext-Export“. Der Challenger kommt zum selben Ergebnis. Für echten Parallelbetrieb müsste Kim diese Entscheidung zuerst über `/slickfab:spec EX-960` ändern, zum Beispiel so: „Export-Modul = Paket `notes/export/`, ein Format pro Datei“. Danach schneide ich neu und kann die Relation zwischen 2 und 3 weglassen. Die Relation ohne neuen Schnitt einfach wegzulassen, mache ich nicht.

**Worked out so far:**

1. **`--format` an der Kommandozeile verdrahten (Tracer)** — S — blocked by: —
   - liefert: `export <idx> --format <name>` wählt den Exporter aus einer Format-Tabelle im Export-Modul. Ein unbekanntes Format (z. B. `pdf`) ergibt Exit 2, stderr nennt das Format und die erlaubten Formate, stdout bleibt leer. Ohne `--format` und mit `--format text` kommt weiter Klartext.
   - Modul: quer · Dateien: `notes/cli.py`, `notes/export.py`, `tests/test_cli.py`
2. **Notiz als Markdown exportieren** — S — blocked by: 1
   - liefert: `--format md` gibt genau `# <Titel>\n\n<Text>` aus, Exit 0. `md` steht in der Liste der erlaubten Formate.
   - Dateien: `notes/export.py`, `tests/test_export_md.py`
3. **Notiz als HTML exportieren** — S — blocked by: 1, 2
   - liefert: Titel `a<b` mit Text `x & "y"` ergibt über `notes.cli.main` genau `<h1>a&lt;b</h1><p>x &amp; &quot;y&quot;</p>`, Exit 0. `html` steht in der Liste der erlaubten Formate.
   - Dateien: `notes/export.py`, `tests/test_export_html.py`

- **Überschneidungen:** `notes/export.py` betrifft die Tickets 1, 2 und 3. Ticket 1 ist der Tracer und blockiert ohnehin alles, deshalb ist 3 durch 2 blockiert. Ein Schnitt ohne Überschneidung, der die Spec-Entscheidung einhält, existiert nicht.
- **Zerlegungsprüfung:** In Runde 2 bestanden. Runde 1 fand 2 Befunde: Die Fehlermeldung und die HTML-Maskierung ließen sich nicht prüfen. Beide sind behoben.
- **Normales Klartext-Verhalten:** Dass ohne `--format` und mit `--format text` Klartext kommt, funktioniert heute schon. In Ticket 1 steht es deshalb nur als Absicherung, dass nichts kaputtgeht, nicht als eigenes Kriterium.
- **Dubletten:** keine. Im Projekt Probe gibt es keine weiteren Export-Issues, und EX-960 hat keine Sub-Issues.
- **Labels:** nur die Größe S. Kein `door:one-way`, keine Lane, keine sensiblen Pfade.

Ist der Schnitt der Tickets richtig? Stimmen die Abhängigkeiten, vor allem 3 blockiert durch 2? Soll etwas zusammengelegt oder geteilt werden?

Nächster Schritt: `/slickfab:tickets EX-960` erneut aufrufen, sobald Kim die Liste bestätigt hat. Will Kim die Formate wirklich parallel bauen lassen, kommt vorher `/slickfab:spec EX-960` mit der geänderten Modul-Entscheidung.

SLICKFAB-STATUS: NEEDS_CONTEXT
