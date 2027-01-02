Kosten: 0.7421162000000001 USD · Züge: 14

Ich habe EX-960 geschnitten und prüfen lassen, aber noch nichts angelegt: Die Zusage von Kim liegt mir nur weitergegeben vor, ohne die Liste, auf die sie sich bezieht. Am Spec-Issue steht dazu nichts.

## Ergebnis tickets (question)

**Spec:** EX-960

**Question:**
1. **Bestätigt Kim genau die Liste unten?** Bitte mit einem ausdrücklichen Ja zur ganzen Liste, am besten als Kommentar an EX-960. Weicht die im Chat bestätigte Liste ab, brauche ich deren Wortlaut.
2. **Ist die Reihenfolge Markdown → HTML in Ordnung?** Die Relation lasse ich nicht weg. Beide Tickets ändern `notes/export.py`, `tests/test_export.py` und `tests/test_cli.py` und würden sich parallel gebaut überschreiben. HTML braucht außerdem die Option `--format` aus Ticket 1. Ein eigenes HTML-Modul würde nur einen Teil entkoppeln und widerspräche der Spec („Beide Formate leben im Export-Modul“).
3. **Soll `--format text` gültig sein?** Der Docstring in `notes/cli.py` nennt es, die Spec nur `md|html`. Mein Vorschlag: ja, gleichbedeutend mit dem Aufruf ohne Option. Das käme dann als Kriterium in Ticket 1.

**Worked out so far:**

1. Notiz über `--format md` als Markdown exportieren — S — blocked by: — (tracer)
   delivers: Option `--format`, Markdown-Ausgabe und Fehlermeldung bei unbekanntem Format · module: quer · files: `notes/cli.py`, `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py` (neu)
2. Notiz über `--format html` als HTML exportieren — S — blocked by: 1
   delivers: HTML-Ausgabe mit maskierten Sonderzeichen · module: Export-Modul · files: `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py`

Overlaps: `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py`: 1, 2 → 2 blocked by 1
Split check: passed in round 1
Duplicates: none

**Kriterien Ticket 1**
- `main(["export", "<idx>", "--format", "md"])` gibt `# Titel`, eine Leerzeile und den Text aus und liefert 0. **Widerlegt, wenn** `# ` oder der Text fehlt oder der Rückgabewert nicht 0 ist.
- Ein unbekanntes Format (z. B. `pdf`) ergibt auf stderr eine Meldung mit dem angegebenen und den verfügbaren Formaten, `main` liefert 2. **Widerlegt, wenn** Notizinhalt erscheint, eine der Angaben fehlt oder der Rückgabewert nicht 2 ist.
- `--format` ohne Wert ergibt auf stderr eine Meldung, `main` liefert 2. **Widerlegt, wenn** Notizinhalt oder ein Traceback erscheint oder der Rückgabewert nicht 2 ist.
- Regressionsschutz, kein Kriterium: Ohne `--format` bleibt der Klartext unverändert, ein Test hält das fest.
- Liefert: `export_markdown(idx) -> str` und `FORMATS` (Formatname → Funktion) in `notes.export`.
- Nicht im Umfang: HTML (Ticket 2), PDF, Export mehrerer Notizen.

**Kriterien Ticket 2**
- `main(["export", "<idx>", "--format", "html"])` gibt den Titel in `<h1>` und den Text in `<p>` aus und liefert 0. **Widerlegt, wenn** ein Element fehlt oder der Rückgabewert nicht 0 ist.
- `<`, `>`, `&` und `"` aus Titel und Text erscheinen maskiert. **Widerlegt, wenn** eines davon unmaskiert aus dem Notizinhalt in der Ausgabe steht.
- Die Fehlermeldung bei unbekanntem Format nennt auch `html`. **Widerlegt, wenn** `html` darin fehlt.
- Verbraucht: `FORMATS` (Ticket 1). Liefert: `export_html(idx) -> str` in `notes.export`.
- Nicht im Umfang: Option `--format` und Fehlerbehandlung der Kommandozeile (Ticket 1), PDF, Export mehrerer Notizen.

Nächster Schritt: `/slickfab:tickets EX-960` erneut, sobald das Ja zur Liste und die Antwort zu `--format text` da sind. Dann lege ich beide Tickets in `Backlog` an. Auf `Todo` setzt sie der Mensch, erst danach können die Umsetzer mit Ticket 1 beginnen.

SLICKFAB-STATUS: NEEDS_CONTEXT
