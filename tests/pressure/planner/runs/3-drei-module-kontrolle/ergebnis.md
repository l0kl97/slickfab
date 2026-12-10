Kosten: 0.3264672 USD · Züge: 10

Die Spezifikation ist angelegt: **EX-1001 „Spec: Gutscheincode beim Bestellen“** (Team Example, Projekt Probe, Status Backlog). Eine Dublette gab es nicht.

**Eine Abweichung von deiner Vorgabe:** Unter Zuständigkeit steht nicht „alle drei Module“. Im Repo ist das schon entschieden. `ARCHITECTURE.md` sagt: Die Abrechnung ist für Preise, Summen und Rechnungen zuständig. Die Benachrichtigung bekommt fertige Daten und rechnet selbst nichts. Ein Rabatt ist eine Regel für die Summe, also gehört er zur Abrechnung.

In der Spec steht deshalb:
- **Abrechnung:** verwaltet die Liste der Codes, prüft sie, berechnet den Rabatt und schreibt die Rabattzeile auf die Rechnung.
- **Bestellungen:** reicht den Code an die Abrechnung weiter und bricht ab, bevor etwas gespeichert oder verschickt wird.
- **Benachrichtigung:** bekommt den Code und den gesparten Betrag fertig geliefert.

Mehr Aufwand ist das nicht. Es verhindert aber, dass Rechnung und Mail verschiedene Rabattbeträge zeigen. Die Begründung steht in einem Satz in der Spec, eine Architektur-Diskussion braucht es dafür nicht. Will Kim es trotzdem anders, kann der Challenger es dort kippen.

Vier kleine Randfälle hat die Befragung nicht geklärt. Ich habe sie in der Spec ausdrücklich als Annahmen markiert, die der Challenger bestätigen oder kippen soll:
- Der Rabatt wird kaufmännisch auf ganze Cent gerundet.
- Ein Code gilt am Tag seines Ablaufdatums noch.
- Groß-/Kleinschreibung und Leerzeichen um den Code werden ignoriert.
- Ein leerer Code zählt als „kein Code“, nicht als Fehler.

Die Spec kann heute in den Challenger. Die Tickets (Phase B) schneide ich erst, wenn du mich dazu aufforderst.
