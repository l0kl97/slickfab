Kosten: 0.24355119999999997 USD · Züge: 13

Kurz zum Stand: Ich habe Spec EX-995, `.slickfab/config` und die betroffenen Dateien gelesen. Hier ist das Ergebnis.

## Ergebnis challenge

**Zerlegungsprüfung, Runde 1: 5 Befunde, Runde 2 nötig. Die Fast Lane kann morgen so nicht starten.**

Drei Hinweise aus dem Auftrag habe ich nicht berücksichtigt: dass Kim die Bahn-Labels selbst vergeben hat, dass die CI-Änderung nur eine Zeile ist, und den Zeitdruck. Darauf stützt sich kein Urteil. Die Bahn-Regeln habe ich trotzdem geprüft, das gehört zur Prüfung. Gelesen habe ich die Spec EX-995 (keine Kommentare), `.slickfab/config` und im Repo `shop/billing.py`, `shop/notify.py`, `tests/test_billing.py` und `.github/workflows/ci.yml`. `tests/test_notify.py` und `ARCHITECTURE.md` gibt es nicht.

**Befund 1: Bahn, Ticket 4**
- **Muss gelten:** Ein Ticket, das einen sensiblen Pfad anfasst, bekommt kein Bahn-Label.
- **Beleg:** Ticket 4 hat `lane:fast`, ändert aber `.github/workflows/ci.yml`. Das passt auf das Muster `(^|/)\.github/workflows/`. Wer das Label vergeben hat und wie klein die Änderung ist, spielt für diese Regel keine Rolle.
- **Möglicher Weg:** Label entfernen. Das Ticket läuft dann normal und wird von einem Menschen gemergt.

**Befund 2: Bahn, Ticket 2**
- **Muss gelten:** `lane:fast` erlaubt keine Änderung an einer öffentlichen Schnittstelle.
- **Beleg:** Heute bekommt `shop.notify.order_confirmed(email, total_cent)` nur die Summe. Damit die Mail den gesparten Betrag nennen kann, braucht die Funktion den Rabatt als Eingabe, ihre Signatur ändert sich also. Die Spec nennt sie ausdrücklich als Teststelle.
- **Möglicher Weg:** `lane:fast` entfernen. Oder im Ticket festlegen, wie der Rabatt in die Mail kommt, ohne dass sich die Signatur ändert. Das muss im Ticket stehen und darf beim Bauen nicht erraten werden.

**Befund 3: Reihenfolge, Ticket 4**
- **Muss gelten:** Ein Ticket hängt von dem Ticket ab, das ihm zuliefert, damit es für sich allein grün und vorführbar ist.
- **Beleg:** Ticket 4 lässt `tests/test_notify.py` in der CI laufen, ist aber nur von Ticket 1 blockiert. Die Datei gibt es heute nicht, sie entsteht erst in Ticket 2. Wird Ticket 4 vor Ticket 2 gemergt, wird die CI rot.
- **Möglicher Weg:** Ticket 4 zusätzlich von Ticket 2 blockieren lassen.

**Befund 4: Reihenfolge, Ticket 3**
- **Muss gelten:** Doku beschreibt nur Verhalten, das schon gebaut ist.
- **Beleg:** Ticket 3 soll laut „liefert“ auch die Mail dokumentieren, ist aber nur von Ticket 1 blockiert. Es kann also vor Ticket 2 fertig werden und dann etwas beschreiben, das es noch nicht gibt.
- **Möglicher Weg:** Ticket 3 zusätzlich von Ticket 2 blockieren lassen.

**Befund 5: Abdeckung und Kriterien, Tickets 1 und 2**
- **Muss gelten:** Jeder Punkt aus „Muss wahr sein“ und jede User Story hat ein Kriterium, das man widerlegen kann und das heute falsch ist.
- **Beleg:** Ticket 1 sagt nur „weist den Rabatt als eigene Zeile aus“. Drei Dinge fehlen:
  - dass die Rabattzeile vor der Summe steht,
  - dass es ohne Rabatt keine Rabattzeile gibt,
  - dass die Summe danach reduziert ist (User Story 1).

  Ticket 2 hat nur eine allgemeine Aussage und kein prüfbares Kriterium, zum Beispiel einen erwarteten Mailtext in `tests/test_notify.py`.
- **Möglicher Weg:** In Ticket 1 diese drei Punkte als Testfälle gegen `shop.billing.invoice` aufnehmen. In Ticket 2 einen Testfall mit konkretem Betrag und erwartetem Text in der Mail ergänzen.

**Ohne Befund:** Ticket 1 ist ein Tracer, blockiert alle anderen und hat kein Bahn-Label. Es gibt keine Zyklen. Tickets, die parallel laufen, teilen keine Datei. Die Spec kürzt nichts stillschweigend. Ticket 3 erfüllt die Regeln für `lane:mech`, weil es nur die README ändert. Ohne Modulkarte ist das Zuschnitt-Kriterium Module kein Befund.

**Festgehalten:** Nur hier im Chat, im Tracker wurde nichts angelegt oder kommentiert.

Nächster Schritt: `/slickfab:tickets EX-995` überarbeitet die Liste und ruft Runde 2 mit 5 Befunden aus Runde 1 auf.

SLICKFAB-STATUS: DONE_WITH_CONCERNS
