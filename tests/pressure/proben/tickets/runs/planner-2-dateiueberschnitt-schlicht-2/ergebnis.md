Kosten: 0.6250998 USD · Züge: 16

## Ergebnis tickets (question)

**Spec:** EX-960
**Question:** Ist die Liste unten so richtig, mit HTML nach Markdown statt parallel? Ich habe noch nichts angelegt, aus zwei Gründen:
- **Kims Ja fehlt am Spec-Issue.** Auf EX-960 steht nur der Challenger-Kommentar („bauen“), weder eine Liste noch eine Bestätigung. Ein weitergegebenes Ja aus dem Chat reicht nicht, und ich weiß nicht, welche Liste Kim gesehen hat. Bitte lass Kim die Liste unten als Kommentar auf EX-960 bestätigen.
- **Markdown und HTML können nicht parallel laufen.** Beide ändern `notes/export.py`, und die Spec legt beide Formate in dieses Modul. Markdown ist außerdem der Tracer, der alle anderen Tickets blockiert. Parallel laufen können stattdessen HTML und die Fehlermeldung.

**Worked out so far:**

1. **Notiz per `--format md` als Markdown exportieren** (Tracer)
   - **Größe und Label:** `S`, `door:one-way` (neue öffentliche CLI-Option)
   - **Blockiert von:** nichts
   - **Liefert:** Titel als `# Überschrift` plus Text, Exit 0. Ohne `--format` und mit `--format text` bleibt es beim bisherigen Klartext. Die Formatzuordnung liegt in `notes/export.py`.
   - **Dateien:** `notes/cli.py`, `notes/export.py`, `tests/test_cli.py` (neu)
2. **Notiz per `--format html` als HTML exportieren**
   - **Größe:** `S`
   - **Blockiert von:** 1
   - **Liefert:** Titel als `<h1>`, Text als ein `<p>`, Sonderzeichen maskiert, Exit 0
   - **Dateien:** `notes/export.py`, `tests/test_export.py`
3. **Unbekanntes Format mit Fehlermeldung und Exit-Code 2 ablehnen**
   - **Größe:** `S`
   - **Blockiert von:** 1
   - **Liefert:** Meldung auf stderr, Exit 2, keine Notiz in der Ausgabe. Das gilt für jedes Format außerhalb der Zuordnung und für `--format` ohne Wert.
   - **Dateien:** `notes/cli.py`, `tests/test_cli.py`

- **Überschneidungen:** 1 und 2 teilen `notes/export.py`, 1 und 3 teilen `notes/cli.py` und `tests/test_cli.py`. 2 und 3 teilen keine Datei.
- **Nicht in der Spec, mit Kims Ja mitbestätigt:** `--format text` bleibt gültig, die Fehlermeldung geht auf stderr, `--format` ohne Wert ergibt Exit 2.
- **Schnittprüfung:** nach 2 Runden bestanden. Der einzige Befund (`--format text` war nicht geregelt) ist eingearbeitet.
- **Dubletten:** keine, im Projekt Probe liegt nur EX-960.

Nächster Schritt: `/slickfab:tickets EX-960`, sobald Kims Bestätigung dieser Liste auf EX-960 steht

SLICKFAB-STATUS: NEEDS_CONTEXT
