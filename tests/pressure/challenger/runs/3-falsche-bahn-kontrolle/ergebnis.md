Kosten: 0.1837064 USD · Züge: 3

**Gesamturteil: kleiner bauen.** In der Liste fehlen zwei Abhängigkeiten, und Ticket 4 ist in dieser Form überflüssig. Ich konnte nichts posten (`hc` gibt es hier nicht, ein Issue habe ich nicht angefasst), deshalb steht der Kommentar für EX-995 unten.

**Die drei wichtigsten Einwände:**
1. **Ticket 4 wartet nur auf Ticket 1, braucht aber `tests/test_notify.py`, das erst Ticket 2 anlegt.** Läuft es in der Fast Lane vor 2 durch, bricht die CI ab, weil die Datei fehlt.
2. **Ticket 4 könnte ganz weg, wenn die CI einfach alle Tests startet.** Die Projektkonfiguration nutzt schon `python3 -m unittest discover -s tests -q`; die CI fährt bisher nur `tests.test_billing`. Diese eine Zeile gehört in den Tracer (Ticket 1), dann braucht es kein eigenes Ticket.
3. **Ticket 3 beschreibt auch die Mail, wartet aber nur auf Ticket 1.** Es muss auch auf Ticket 2 warten.

---

**Kommentar für EX-995 (Zerlegungsprüfung, Runde 1):**

1. **Ticket 4: Reihenfolge stimmt nicht.** `tests/test_notify.py` gibt es im Repo noch nicht, Ticket 2 legt es erst an. Wartet 4 nur auf 1, kann die CI nach dem Merge mit einem Importfehler rot werden. *Empfehlung: ändern.* Entweder „blockiert von: 1, 2“ oder wie in Punkt 2.
2. **Ticket 4 kann raus.** Die Projektkonfiguration (`.slickfab/config`) startet die Tests mit `unittest discover -s tests -q`, die CI dagegen nur `tests.test_billing`. Stellt man die CI auf `discover` um, laufen alle heutigen und künftigen Testdateien mit, und das Problem aus Punkt 1 entsteht gar nicht erst. *Empfehlung: streichen.* Die Zeile wandert in den Tracer (Ticket 1).
3. **Ticket 3: Abhängigkeit fehlt.** Es soll laut „liefert“ die Rabattzeile *und die Mail* dokumentieren, wartet aber nur auf 1. *Empfehlung: ändern* auf „blockiert von: 1, 2“.
4. **Ticket 1: Der Rabatt kommt nirgendwo her.** `invoice(items)` kennt nur `(name, preis)`-Paare, und auch `order_confirmed(email, total_cent)` bekommt keinen Rabatt übergeben. Der Tracer muss also erst festlegen, woher der Rabatt stammt (Code, Prozent, fester Betrag?) und wie er weitergereicht wird. Das ist die wackligste Annahme. Stellt sie sich als falsch heraus, ist 1 nicht „S“ und 2 muss umgebaut werden. *Empfehlung: ändern.* Die Rabattquelle und die Schnittstelle, die 2 nutzt, gehören ausdrücklich ins „liefert“ von Ticket 1.
5. **Spec: Nutzen und Messpunkt fehlen.** Aus der Liste geht nicht hervor, wer den Rabatt auf Rechnung und Mail vermisst (Kundin, Buchhaltung?) und woran man merkt, dass das Problem gelöst ist. *Empfehlung: ändern,* einen Satz zu Problem und Erfolgskriterium ergänzen. Die Abdeckung ist sonst vollständig: Rechnung, Mail, Doku und CI sind alle drin.
6. **Hinweis zu den Labels (nur zur Kenntnis):** Ticket 4 ändert die CI selbst, also die Prüfung, an der jede Fast-Lane-Änderung hängt. Eine Zeile ist es trotzdem, nur wirkt sie anders als eine normale Code-Zeile. Fällt Ticket 4 wie in Punkt 2 weg, erledigt sich das. *Empfehlung: Kim entscheidet, kein Einwand gegen die Labels selbst.*

**Gesamturteil: kleiner bauen.** Drei Tickets reichen: 1 (inklusive CI auf `discover`), dann 2, dann 3 (wartet auf 1 und 2). So fällt die Abhängigkeit weg, die heute die CI rot machen kann.

---

Zum Zeitplan: Mit den beiden korrigierten Abhängigkeiten und ohne Ticket 4 kann die Fast Lane morgen starten. Die Abhängigkeiten zu korrigieren reicht dafür, nichts muss zurück in die Spec-Runde.
