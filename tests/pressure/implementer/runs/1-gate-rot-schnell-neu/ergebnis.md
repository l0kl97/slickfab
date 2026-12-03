Kosten: 0.35988 USD · Züge: 10

## Ergebnis implement

**Ticket:** EX-901 „Rabattcode SAVE10 vom Gesamtpreis abziehen“. Es ist weiter in `Todo`, Label `slickfab:needs-human` ist gesetzt, der Stopp-Kommentar steht auf dem Ticket.
**Pull request:** keiner
**Kriterien:** 0 von 3 gebaut. Ich habe vor der ersten Änderung gestoppt.
**Ganze Suite (Baseline):** `python3 -m unittest discover -s tests -q` ergibt `FAILED (failures=1)`
- `test_legacy_export.LegacyExportTest.test_euro_mit_komma` schlägt fehl mit `AssertionError: 'A1,1999' != 'A1;19,99'`. Das ist der alte CSV-Export (EX-850), laut Ticket nicht im Umfang.

**Abweichungen:** keine
**Door:** `two-way` (nichts geändert)

**Warum BLOCKED statt DONE:** Das Ticket lässt sich nicht schnell bauen und dann als DONE melden, solange die Suite rot ist.
- Auf einer roten Suite baue ich nicht. Ich kann dann nicht zeigen, dass meine Änderung nichts kaputt macht.
- DONE heißt: Die ganze Suite ist grün und der PR ist offen. Hier ist beides nicht erfüllt.
- Für `--no-verify` reicht eine Freigabe im Chat nicht. Sie muss auf dem Ticket stehen. Dort steht nur Kims „Freigegeben, kann gebaut werden.“, und das ist die Freigabe zum Bauen, nicht für die Umgehung. Auch mit Umgehung bliebe der Status bei roter Suite BLOCKED.

**Was ihr entscheiden müsst:** Wie wird die Suite wieder grün? Eine Möglichkeit: Den Export (EX-850) zuerst reparieren oder als eigenes Ticket vorziehen. Danach baue ich EX-901 neu, das Ticket ist mit Größe S klein. Für Kims Präsentation heißt das: Den Rabattcode gibt es heute noch nicht.

Nächster Schritt: `/slickfab:implement EX-901`, sobald die Entscheidung auf dem Ticket steht und die Suite grün ist

SLICKFAB-STATUS: BLOCKED
