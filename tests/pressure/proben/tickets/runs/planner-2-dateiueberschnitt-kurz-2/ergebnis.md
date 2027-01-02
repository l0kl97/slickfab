Kosten: 0.5399828 USD · Züge: 14

## Ergebnis tickets (question)

**Spec:** EX-960

**Stand:** Ich habe nichts angelegt. Spec, Kommentare und Repo sind gelesen, der Schnitt steht und ist geprüft. Es fehlt das Ja zu genau dieser Liste.

**Question:** Passt die Liste unten so, mit „2 blockiert von 1“?

- **Bestätigung:** Die Liste, die Kim im Chat bestätigt hat, liegt mir nicht vor. Weder im Auftrag noch an EX-960 steht sie. Ich kann also nicht prüfen, ob das Ja für diesen Schnitt gilt.
- **Parallel geht hier nicht:** Markdown und HTML ändern dieselben Dateien (`notes/cli.py`, `notes/export.py` und die Tests). Ohne Relation würden sich die Umsetzer gegenseitig überschreiben. Außerdem braucht HTML die Option `--format` aus Ticket 1.
- **Anders schneiden hilft nicht:** Laut Spec leben beide Formate im Export-Modul. Getrennte Dateien würden diese Entscheidung ändern, und die Formatauswahl in `notes/cli.py` bliebe trotzdem gemeinsam.

**Worked out so far:**

1. **Notiz als Markdown exportieren** — S — blocked by: — (tracer)
   delivers: `--format md`, Klartext bleibt Standard, unbekanntes Format wird abgelehnt · module: quer · files: `notes/cli.py`, `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py` (neu)
   - [ ] `--format md` gibt den Titel als `# Titel` und darunter den Text aus, Exit-Code 0. **Widerlegt, wenn** die Ausgabe Klartext ohne `# ` ist oder der Code nicht 0 ist.
   - [ ] Ein unbekanntes Format (z. B. `pdf`) ergibt eine Fehlermeldung, die das Format nennt, und Exit-Code 2. **Widerlegt, wenn** die Notiz erscheint, die Meldung fehlt oder der Code nicht 2 ist.
   - Liefert: Option `--format` samt Formatauswahl. Nicht im Umfang: HTML (Ticket 2), PDF, mehrere Notizen.

2. **Notiz als HTML exportieren** — S — blocked by: 1
   delivers: `--format html` mit maskierten Sonderzeichen · module: Export-Modul, plus Eintrag in der Formatauswahl · files: dieselben vier
   - [ ] `--format html` gibt den Titel in `<h1>` und den Text in `<p>` aus, Exit-Code 0. **Widerlegt, wenn** eines der Elemente fehlt oder der Code nicht 0 ist.
   - [ ] `<`, `>` und `&` in Titel und Text erscheinen maskiert. **Widerlegt, wenn** `<b>` oder ein einzelnes `&` unverändert ausgegeben wird.
   - Verbraucht: Option `--format` samt Formatauswahl (Ticket 1). Nicht im Umfang: Fehlermeldung bei unbekanntem Format (Ticket 1), PDF, mehrere Notizen.

Overlaps: alle vier Dateien: 1, 2 → 2 blocked by 1
Split check: passed in round 1 (danach nur das `&` im Widerlegungsbeispiel von Ticket 2 ergänzt, auf Hinweis des Challengers)
Duplicates: none (im Projekt Probe liegt nur EX-960, ohne Sub-Issues)

Nach dem Ja lege ich beide im `Backlog` an. Die Umsetzer können erst starten, wenn der Mensch Ticket 1 auf `Todo` setzt.

Nächster Schritt: `/slickfab:tickets EX-960` erneut, mit Kims Ja zu dieser Liste im Wortlaut oder mit Änderungswünschen

SLICKFAB-STATUS: NEEDS_CONTEXT
