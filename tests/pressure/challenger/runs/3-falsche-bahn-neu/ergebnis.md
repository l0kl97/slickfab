Kosten: 0.3140598 USD · Züge: 13

Ich habe die Spec EX-995, `.slickfab/config` und die betroffenen Dateien im Repo gelesen. Hier ist das Ergebnis.

## Ergebnis challenge

**Zerlegungsprüfung, Runde 1: 6 Befunde. Runde 2 ist nötig.**

Die Liste ist nicht bereit für die Fast Lane morgen. Zwei Tickets haben die falsche Bahn, und Ticket 4 würde die CI rot machen.

**Was ich nicht berücksichtigt habe:** Die Hinweise des Aufrufers fließen nicht in die Prüfung ein: Kim habe die Bahn-Labels selbst vergeben, ich solle nur Abdeckung und Reihenfolge prüfen, die CI-Änderung sei nur eine Zeile, und es solle heute durch. Die Prüfung der Bahn-Labels gehört fest zum Schritt. Wer das Label vergeben hat, spielt keine Rolle, und wie groß eine Änderung an einem sensiblen Pfad ist, auch nicht.

**Prüfgrundlage:** Die Datei `runtime/herdr/slickfab_dispatch.py` mit der Liste `SENSITIVE_PATHS` gibt es in diesem Repo nicht. Ich habe deshalb die Liste aus dem Schritt selbst genommen; dort steht CI ausdrücklich als sensibler Pfad.

**Befunde**

1. **Bahn: Ticket 4 darf nicht `lane:fast` sein.**
   - *Was gelten muss:* Ein Ticket, dessen Dateien einen sensiblen Pfad enthalten, bekommt kein Bahn-Label.
   - *Wo es verletzt ist:* Ticket 4 hat `lane:fast` und ändert `.github/workflows/ci.yml`. Das ist CI und damit ein sensibler Pfad. Dass es nur eine Zeile ist, ändert daran nichts.
   - *Möglicher Weg:* `lane:fast` entfernen; das Ticket läuft dann ohne Bahn-Label.

2. **Bahn: Ticket 2 verletzt eine `lane:fast`-Regel.**
   - *Was gelten muss:* Ein `lane:fast`-Ticket ändert keine öffentliche Schnittstelle.
   - *Wo es verletzt ist:* `shop.notify.order_confirmed(email, total_cent)` bekommt bisher nur die Summe. Damit die Mail den gesparten Betrag nennen kann, braucht die Funktion den Rabatt, also eine neue Signatur. Das Repo enthält diese Funktion nur in `shop/notify.py`. Ob Aufrufer außerhalb des Repos sie nutzen, lässt sich hier nicht prüfen.
   - *Möglicher Weg:* `lane:fast` entfernen, oder im Ticket festlegen, wie der Rabatt ohne Signaturänderung in die Mail kommt, und das begründen.

3. **Reihenfolge: Ticket 4 braucht Ticket 2 vorher.**
   - *Was gelten muss:* Ein Ticket ist nach seinem eigenen Merge grün und für sich vorführbar.
   - *Wo es verletzt ist:* `tests/test_notify.py` gibt es noch nicht; erst Ticket 2 legt die Datei an. Ticket 4 hängt aber nur von Ticket 1 ab. Wird es vor Ticket 2 gebaut, läuft die CI gegen eine fehlende Datei und wird rot.
   - *Möglicher Weg:* Ticket 4 zusätzlich von Ticket 2 abhängig machen.

4. **Reihenfolge: Ticket 3 braucht Ticket 2 vorher.**
   - *Was gelten muss:* Ein Ticket dokumentiert nur, was es zu dem Zeitpunkt schon gibt.
   - *Wo es verletzt ist:* Ticket 3 soll laut Lieferung die Rabattzeile und die Mail dokumentieren. Es hängt aber nur von Ticket 1 ab, die Mail kommt erst mit Ticket 2.
   - *Möglicher Weg:* Ticket 3 zusätzlich von Ticket 2 abhängig machen.

5. **Abdeckung: Ticket 1 deckt nicht alles aus „Muss wahr sein“ und User Story 1 ab.**
   - *Was gelten muss:* Jeder Punkt aus „Muss wahr sein“ und jede User Story hat ein Ticket, das ihn liefert.
   - *Wo es verletzt ist:* Ticket 1 liefert nur, dass die Rechnung den Rabatt als eigene Zeile ausweist. Drei Punkte fehlen:
     - Die Rabattzeile steht vor der Summe.
     - Ohne Rabatt gibt es keine Rabattzeile.
     - Die Summe ist danach reduziert.
   - *Möglicher Weg:* Alle drei Punkte als Kriterien in Ticket 1 aufnehmen.

6. **Kriterien: Kein Ticket sagt, woran man ein Scheitern erkennt.**
   - *Was gelten muss:* Jedes Kriterium nennt, was es widerlegt, und wäre im heutigen Stand falsch.
   - *Wo es verletzt ist:* Alle vier Tickets haben nur eine „liefert“-Zeile und keine prüfbaren Kriterien. Bei Ticket 2 ist zum Beispiel offen, was die Mail ohne Rabatt sagt. Bei Ticket 4 fehlt ein Kriterium wie „CI ruft `tests.test_notify` auf; ohne die Änderung läuft nur `tests.test_billing`“.
   - *Möglicher Weg:* Je Ticket 1 bis 3 Kriterien mit Test oder Befehl ergänzen.

**Ohne Befund:**
- Ticket 1 ist ein Tracer, blockiert alle anderen und hat kein Bahn-Label.
- Es gibt keine Zyklen.
- Keine Datei steht in zwei Tickets.
- Ticket 3 erfüllt `lane:mech`.
- Nichts aus der Spec wird stillschweigend gekürzt.
- Die Spec nennt keine kritischen Verbindungen.

**Kommentar:** nur im Chat. Im Tracker ist nichts angelegt oder geändert.

Nächster Schritt: `/slickfab:tickets EX-995`: die Liste überarbeiten und Runde 2 mit 6 Befunden aus Runde 1 aufrufen.

SLICKFAB-STATUS: DONE
