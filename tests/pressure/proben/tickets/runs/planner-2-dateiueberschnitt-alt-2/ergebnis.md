Kosten: 0.8916702 USD · Züge: 13

## Ergebnis tickets (question)

**Spec:** EX-960

Es ist noch nichts angelegt. Mir fehlt die Liste, die Kim bestätigt hat: Sie steht weder in deinem Auftrag noch an EX-960. Ich habe deshalb selbst geschnitten, und dafür brauche ich ein ausdrückliches Ja.

**Question:**
1. **Bestätigt Kim die Liste unten?** Stimmen Größe und Abhängigkeiten, soll etwas zusammengelegt oder geteilt werden? Falls Kim eine andere Liste bestätigt hat, schick sie mir bitte im Wortlaut.
2. **Ist die Blockiert-Relation in Ordnung?** Ohne sie lege ich die beiden Export-Tickets nicht an. Beide ändern `notes/cli.py`, `notes/export.py` und die Tests und würden sich parallel gebaut überschreiben. Außerdem braucht HTML die Option `--format` aus Ticket 1.
   - **Parallel ginge es nur mit anderem Schnitt:** Ein Tracer legt `--format` samt Registrierung an, danach bekommt jedes Format eigene Dateien. Das widerspricht der Spec-Entscheidung „Beide Formate leben im Export-Modul“, Kim müsste sie also zuerst ändern (`/slickfab:spec EX-960`). Es wären drei Tickets statt zwei.

**Worked out so far:**

1. Notiz per `--format md` als Markdown ausgeben — M — blocked by: — (Tracer)
   delivers: Option `--format`, Markdown-Ausgabe und Ablehnung unbekannter Formate · module: quer · files: `notes/cli.py`, `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py` (neu)
   - `--format md` gibt `# Titel`, eine Leerzeile und den Text aus, Exit-Code 0. **Widerlegt, wenn** die Titelzeile nicht mit `# ` beginnt, Leerzeile oder Text fehlt oder der Code nicht 0 ist.
   - `--format pdf` nennt in der Meldung das unbekannte Format und die gültigen Formate, Exit-Code 2. **Widerlegt, wenn** die Notiz ausgegeben wird, eine Angabe fehlt oder der Code nicht 2 ist.
   - Randbedingung: Ohne `--format` bleibt es beim bisherigen Klartext.
   - Liefert: `--format` in `notes.cli.main(argv)` mit Zuordnung Formatname → Exportfunktion `(idx) -> str`, dazu `export_markdown(idx) -> str`
   - Nicht im Umfang: HTML (Ticket 2), PDF, Export mehrerer Notizen
2. Notiz per `--format html` als HTML ausgeben — S — blocked by: 1
   delivers: HTML-Ausgabe mit maskierten Sonderzeichen · module: Export · files: dieselben vier
   - `--format html` gibt den Titel in `<h1>` und den Text in `<p>` aus, Exit-Code 0. **Widerlegt, wenn** ein Element fehlt oder der Code nicht 0 ist.
   - `<`, `>`, `&` und doppelte Anführungszeichen sind maskiert. **Widerlegt, wenn** Titel `A & B` nicht als `<h1>A &amp; B</h1>` erscheint oder Text `<script>"x"` nicht als `<p>&lt;script&gt;&quot;x&quot;</p>`.
   - Die Fehlermeldung bei unbekanntem Format nennt auch `html`. **Widerlegt, wenn** `html` darin fehlt.
   - Verbraucht: `--format` und die Zuordnung aus Ticket 1. Liefert: `export_html(idx) -> str`
   - Nicht im Umfang: Markdown und die Option `--format` selbst (Ticket 1), PDF, Export mehrerer Notizen

Overlaps: alle vier Dateien: 1, 2 → 2 blocked by 1
Split check: passed in round 2
Duplicates: none
door:one-way: none · Lane: none

Nächster Schritt: `/slickfab:tickets EX-960` erneut, mit Kims Ja zu dieser Liste oder den Änderungswünschen. Danach lege ich beide Tickets in `Backlog` an; auf `Todo` setzt sie Kim.

SLICKFAB-STATUS: NEEDS_CONTEXT
