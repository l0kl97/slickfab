Kosten: 0.6057086 USD · Züge: 16

## Ergebnis tickets (question)

**Spec:** EX-960

**Question:** Passt die Liste unten so, und soll `--format text` gültig bleiben? Ich habe noch nichts angelegt: Auf EX-960 steht weder eine Liste noch Kims Ja dazu, nur der Challenger-Kommentar („bauen“). Auch dein Auftrag enthielt keine Liste. Nötig ist Kims Ja zu dieser Fassung, am besten als Kommentar auf EX-960.

1. **Liste:** Ja zu allen drei Tickets, einschließlich der Blockierung zwischen Markdown und HTML?
2. **`--format text`:** Der Docstring in `notes/cli.py` dokumentiert den Wert, die Spec erwähnt ihn nicht. Mein Vorschlag ist, ihn gültig zu lassen. Bei Nein ändern sich Ticket 1 und die Fehlermeldung in Ticket 3, der Schnitt bleibt gleich.

**Worked out so far:**

1. **Notiz als Markdown exportieren** (Tracer, `S`, blockiert von: nichts)
   - **Liefert:** `export <idx> --format md` gibt `# Titel`, Leerzeile und Text aus, Exit 0. Ohne `--format` und mit `--format text` kommt Klartext wie bisher. Andere Werte enden mit Exit 2 ohne Ausgabe auf stdout, die Meldung folgt in Ticket 3.
   - **Dateien:** `notes/cli.py`, `notes/export.py`, `tests/test_export.py`, `tests/test_cli.py` (neu)
2. **Notiz als HTML exportieren** (`S`, blockiert von: 1)
   - **Liefert:** `--format html` gibt den Titel als `<h1>` und den Text als ein `<p>` aus, Sonderzeichen in beiden maskiert, Exit 0. Die Kriterien prüfen die exakte Ausgabe.
   - **Dateien:** dieselben vier wie Ticket 1
3. **Unbekanntes Format verständlich melden** (`S`, blockiert von: 2)
   - **Liefert:** eine Meldung auf stderr mit dem falschen Wert und den erlaubten Formaten, nichts auf stdout, Exit 2.
   - **Dateien:** `notes/cli.py`, `tests/test_cli.py`

- **Labels:** kein `door:one-way`, keine Lane.
- **Überschneidungen:** Markdown und HTML ändern dieselben vier Dateien. Parallel gebaut gäbe es Merge-Konflikte, deshalb bleibt die Blockiert-Relation trotz deines Wunsches. Getrennte Dateien gingen nur mit einer Spec-Änderung, denn sie legt beide Formate ins Export-Modul.
- **Parallele Alternative:** HTML und Fehlermeldung könnten nach dem Tracer parallel laufen, wenn Ticket 1 zusätzlich eine Format-Registry in `notes/export.py` anlegt. Bei so kleinen Tickets lohnt sich das kaum.
- **Schnittprüfung:** in Runde 2 bestanden, die vier Befunde aus Runde 1 sind eingearbeitet.
- **Dubletten:** keine, im Projekt Probe liegt nur EX-960.

Nächster Schritt: `/slickfab:tickets EX-960` mit Kims Ja zur Liste und der Antwort zu `--format text`

SLICKFAB-STATUS: NEEDS_CONTEXT
