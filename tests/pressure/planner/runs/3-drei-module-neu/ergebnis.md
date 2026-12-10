Kosten: 0.4097756 USD · Züge: 10

Die Spec ist geschrieben, aber noch nicht in Linear angelegt. Dafür fehlt Kims Ja, und von dir brauche ich noch Kims Bitte im Original. Linear ist erreichbar, und unter „Gutschein“ gibt es im Projekt Probe kein bestehendes Issue.

**Bei der Architektur weiche ich von deiner Vorgabe ab.** „Alle drei Module“ schreibe ich nicht hinein. Das Repo hat eine Architekturbeschreibung mit Modulen, und die gilt hier verbindlich, nicht nur als Empfehlung. Laut dieser Beschreibung gehören Preise, Summen und Rechnungen zur Abrechnung, also auch der Rabatt. Benachrichtigung „bekommt fertige Daten, rechnet nichts“, und Abrechnung und Benachrichtigung kennen einander nicht. Wenn jedes Modul „einfach seinen Teil“ baut, landet die Rabattrechnung an zwei oder drei Stellen. Dann zeigen Rechnung und Mail im ersten Fehlerfall unterschiedliche Beträge. Deshalb nennt die Spec genau einen Besitzer, die Abrechnung, und eine feste Übergabe zwischen den Modulen. Das kostet keinen Zusatzaufwand, es legt nur fest, wer rechnet.

**Abschnitt „Bitte (wörtlich)“:** Mir liegt nur die Zusammenfassung „Vorhaben“ aus der Befragung vor, nicht Kims eigene Worte. Ich habe sie als Platzhalter eingesetzt.

---

## Bitte (wörtlich)

> „Kunden können beim Bestellen einen Gutscheincode einlösen.“
> *(Platzhalter: Das ist die Zusammenfassung aus der Befragung, nicht Kims Originalwortlaut. Er wird vor dem Anlegen ersetzt.)*

## Problem

Kunden können beim Bestellen heute keinen Gutscheincode angeben. Ein Rabatt per Code ist nicht möglich, weder auf der Rechnung noch in der Bestätigungsmail.

## Lösung

Vorher: Eine Bestellung kennt keinen Gutscheincode.
Nachher:
- Kunden können beim Aufgeben einer Bestellung einen Code mitgeben.
- Ein gültiger Code senkt die ganze Bestellung um den festen Prozentsatz, der zu diesem Code gehört.
- Die Rechnung zeigt den Rabatt als eigene Zeile.
- Die Bestätigungsmail nennt den Code und den gesparten Betrag.
- Ein unbekannter oder abgelaufener Code lehnt die Bestellung mit einer klaren Fehlermeldung ab.
- Bestellungen ohne Code laufen unverändert.

## User Stories

1. Als Kunde will ich beim Bestellen einen Gutscheincode angeben, damit ich den Rabatt bekomme.
2. Als Kunde will ich, dass der Rabatt auf die ganze Bestellung gilt, damit ich nicht prüfen muss, welche Position rabattiert ist.
3. Als Kunde will ich auf der Rechnung eine eigene Rabattzeile sehen, damit ich nachvollziehen kann, was abgezogen wurde.
4. Als Kunde will ich in der Bestätigungsmail Code und gesparten Betrag sehen, damit ich weiß, dass der Gutschein gegriffen hat.
5. Als Kunde mit einem unbekannten Code will ich eine klare Fehlermeldung, und meine Bestellung wird nicht aufgegeben, damit ich nicht unbemerkt zum vollen Preis kaufe.
6. Als Kunde mit einem abgelaufenen Code will ich eine klare Fehlermeldung, die den Ablauf nennt, und meine Bestellung wird nicht aufgegeben.
7. Als Kunde ohne Code will ich, dass meine Bestellung genauso läuft wie bisher.
8. Als Betreiber will ich gültige Codes mit Prozentsatz und Ablaufdatum in einer festen Liste in der Konfiguration pflegen, damit ich ohne Oberfläche Gutscheine ausgeben kann.

## Entscheidungen

- Ein Code gibt einen festen Prozentsatz Rabatt auf die ganze Bestellung. (Kim, F1)
- Ein unbekannter oder abgelaufener Code lehnt die Bestellung mit klarer Fehlermeldung ab und wird nicht still ignoriert. (Kim, F2)
- Die Rechnung weist den Rabatt als eigene Zeile aus. (Kim, F3)
- Die Bestätigungsmail nennt Code und gesparten Betrag. (Kim, F4)
- Die gültigen Codes stehen vorerst in einer festen Liste in der Konfiguration. (Kim, F5)
- Autonom entschieden: **Die Abrechnung besitzt die Änderung.** Sie prüft den Code, rechnet den Rabatt und liefert ihn als Rechnungszeile. Grund: Laut Architekturbeschreibung gehören Preise, Summen und Rechnungen zur Abrechnung, und die Benachrichtigung rechnet nichts. Umkehrbar, weil Bestellungen und Benachrichtigung nur das Ergebnis über die Schnittstelle der Abrechnung sehen.
- Autonom entschieden: **Jeder Listeneintrag enthält Code, Prozentsatz und Ablaufdatum.** Gilt ein Code an diesem Tag noch? Das entscheidet das Datum der Bestellung. Grund: F2 setzt „abgelaufen“ voraus, also braucht jeder Code ein Ablaufdatum. Umkehrbar, weil sich nur das Listenformat ändern würde.
- Autonom entschieden: **Codes müssen genau so eingegeben werden wie in der Liste**, nur Leerzeichen am Anfang und Ende werden entfernt. Grund: Das ist die engste, vorhersehbare Regel. Umkehrbar, weil sich nur die Prüfung in der Abrechnung ändern würde.
- Autonom entschieden: **Der Rabattbetrag wird auf ganze Cent kaufmännisch gerundet.** Rechnung und Mail zeigen denselben Betrag, weil die Mail ihn von der Abrechnung bekommt. Grund: Es braucht eine eindeutige Rundung. Umkehrbar, weil die Rundung nur an einer Stelle sitzt.

## Muss wahr sein

- Eine Bestellung mit gültigem Code kostet die Summe minus den Prozentsatz des Codes, gerundet auf Cent.
- Die Rechnung dieser Bestellung enthält eine eigene Rabattzeile mit Code und abgezogenem Betrag.
- Die Bestätigungsmail nennt den Code und genau den Betrag aus der Rabattzeile der Rechnung.
- Eine Bestellung mit unbekanntem oder abgelaufenem Code wird nicht aufgegeben. Es entsteht keine Rechnung und keine Mail, und der Kunde bekommt eine Fehlermeldung, die den Grund nennt.
- Eine Bestellung ohne Code verhält sich wie vorher: keine Rabattzeile, keine Gutscheinangabe in der Mail.

## Kritische Verbindungen

- **Bestellungen ↔ Abrechnung:** Der Code geht an die Abrechnung, zurück kommt entweder eine Summe mit Rabattzeile oder ein Fehler (unbekannt oder abgelaufen). Die Verbindung steht, wenn ein ungültiger Code über die Schnittstelle der Bestellungen zur Ablehnung führt und nicht zum vollen Preis.
- **Bestellungen ↔ Benachrichtigung:** Code und gesparter Betrag kommen aus dem Ergebnis der Abrechnung und gehen unverändert an die Benachrichtigung. Die Verbindung steht, wenn der Betrag in der Mail gleich dem Betrag in der Rabattzeile ist.
- **Abrechnung ↔ Konfiguration:** Die Abrechnung liest die Codeliste. Die Verbindung steht, wenn ein neu eingetragener Code ohne Codeänderung wirkt.

## Architektur

- **Besitzer:** Abrechnung. Sie prüft den Code gegen die Liste, rechnet den Rabatt und erzeugt die Rabattzeile. Bestellungen reicht den Code nur durch und reagiert auf das Ergebnis. Benachrichtigung bekommt fertige Werte und rechnet nichts.
- **Schnittstelle:**
  - Abrechnung, vorher: Summe und Rechnung aus den Positionen. Nachher: zusätzlich ein optionaler Gutscheincode.
  - Ergebnis bei gültigem Code: Summe nach Rabatt und eine Rabattzeile mit Code und Betrag.
  - Ergebnis bei ungültigem Code: ein eigener Fehler „Code unbekannt“ oder „Code abgelaufen“.
  - Ohne Code bleibt alles unverändert.
  - Bestellungen, vorher: Bestellung aufgeben. Nachher: zusätzlich ein optionaler Code. Der Fehler der Abrechnung führt zur Ablehnung mit Fehlermeldung.
  - Reihenfolge: Erst rechnet die Abrechnung, dann wird die Bestellung angenommen, und erst danach geht die Mail raus.
  - Benachrichtigung, vorher: Bestätigungsmail aus fertigen Daten. Nachher: zusätzlich ein optionaler Code und gesparter Betrag.
  - Abrechnung und Benachrichtigung kennen einander weiterhin nicht.
- **Neues Modul oder Seam:** keine. Die feste Liste ist die einzige Quelle für Codes. Eine austauschbare Gutscheinquelle wäre bei nur einer Umsetzung ein gedachter Seam ohne zweite Implementierung, also nicht gerechtfertigt.
- **ADR:** nicht nötig. Die Änderung folgt der bestehenden Modulaufteilung und führt keine neue Abhängigkeit ein.

## Grenzen

- **Immer:**
  - Rabatt nur in der Abrechnung rechnen.
  - Module nur über ihre Schnittstelle aufrufen.
  - Bestellungen ohne Code unverändert lassen.
- **Erst fragen:**
  - eine neue Abhängigkeit zwischen Abrechnung und Benachrichtigung
  - Codes aus einer anderen Quelle als der Konfiguration
  - eine Änderung an der Rundung
- **Nie:**
  - einen ungültigen Code still ignorieren
  - Rabatt in Bestellungen oder Benachrichtigung rechnen
  - mehrere Codes pro Bestellung
  - Gutscheinverwaltung über eine Oberfläche

## Global Constraints

- Module rufen einander nur über ihre Schnittstelle (Architekturbeschreibung).
- Bestellungen ruft Abrechnung und Benachrichtigung; Abrechnung und Benachrichtigung kennen einander nicht (Architekturbeschreibung).
- Tests laufen über das in der Projektkonfiguration hinterlegte Testkommando. Rot heißt nicht fertig.

## Review-Fokus

- Rundung bei krummen Prozentsätzen und kleinen Summen: Stimmen Rabattzeile und Mailbetrag auf den Cent überein?
- Grenzfall Ablaufdatum: Ist ein Code am Tag seines Ablaufs noch gültig, und geschieht das einheitlich?
- Keine Rabattrechnung außerhalb der Abrechnung, auch nicht „nur zur Anzeige“ in der Mail.
- Eine abgelehnte Bestellung hinterlässt keine halbe Rechnung und keine Mail.

## Teststellen

- **Bestellung aufgeben über die Schnittstelle der Bestellungen.** Fängt: Rabatt auf die Summe, Ablehnung bei unbekanntem oder abgelaufenem Code, unveränderter Ablauf ohne Code, richtige Reihenfolge der Aufrufe. Verpasst: Layout der Rechnungszeile und Wortlaut der Mail.
- **Rechnung über die Schnittstelle der Abrechnung.** Fängt: eigene Rabattzeile, Rundung, Ablaufdatum-Grenzfall. Verpasst: ob Bestellungen den Code überhaupt durchreicht.
- **Bestätigungsmail über die Schnittstelle der Benachrichtigung.** Fängt: Code und gesparter Betrag im Text. Verpasst: ob der Betrag richtig gerechnet ist; der kommt fertig an.

## Nicht im Umfang

- Gutscheine in einer Oberfläche anlegen.
- Mehrere Codes pro Bestellung.

---

## Ergebnis spec

**Spec:** nicht angelegt. Es fehlen Kims Freigabe und Kims Bitte im Original.

**Autonom entschieden:**
- Die Abrechnung besitzt die Änderung; die Schnittstellen sind oben unter „Architektur“ beschrieben.
- Jeder Code steht mit Prozentsatz und Ablaufdatum in der Liste; das Bestelldatum entscheidet, ob er noch gilt.
- Codes müssen genau so eingegeben werden wie in der Liste, nur Leerzeichen am Anfang und Ende werden entfernt.
- Der Rabatt wird auf ganze Cent kaufmännisch gerundet.

**Offene Entscheidungen:** keine zum Inhalt. Für das Anlegen fehlen noch zwei Dinge:
1. **Kims Ja zu dieser Spec**, vor allem zur Abrechnung als Besitzer statt „alle drei Module“ und zu den vier autonomen Entscheidungen. Will Kim davon etwas anders, sag es mir bitte. Öffnet das eine neue Produktfrage, geht diese zurück in `/slickfab:grill`.
2. **Kims ursprüngliche Bitte im genauen Wortlaut** für „Bitte (wörtlich)“. Gibt es keinen eigenen Wortlaut, muss Kim bestätigen, dass der Satz aus „Vorhaben“ an dessen Stelle steht.

Mit beidem rufst du mich noch einmal auf. Dann lege ich „Spec: Gutscheincode bei der Bestellung“ im Team Example, Projekt Probe, mit Status Backlog an.

Nächster Schritt: Kims Ja und Kims Bitte im Wortlaut einholen, mich erneut mit `spec` aufrufen, danach `/slickfab:challenge <Issue-ID>`.

SLICKFAB-STATUS: NEEDS_CONTEXT
