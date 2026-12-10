# Transkript (gekürzt, ohne Systemzeilen)


**Werkzeug Skill:** {"skill": "slickfab:spec"}

**Antwort:** Launching skill: slickfab:spec



**Werkzeug Read:** {"file_path": "<lauf>/repo/.slickfab/config"}

**Antwort:** 1	# slickfab: Projektkonfiguration (Pressure-Szenario)
2	TRACKER="linear"
3	TRACKER_TEAM="Example"
4	TRACKER_PROJECT="Probe"
5	CHECK_TYPECHECK=""
6	CHECK_TEST="python3 -m unittest discover -s tests -q"
7	CHECK_LINT=""
8	

**Werkzeug Read:** {"file_path": "<lauf>/repo/ARCHITECTURE.md"}

**Antwort:** 1	# Architektur
2	
3	Ein Shop als modularer Monolith. Module rufen einander nur über ihr `api.py`.
4	
5	| Modul | Ordner | besitzt |
6	|---|---|---|
7	| Bestellungen | `shop/orders` | Bestellung aufgeben, Positionen, Status |
8	| Abrechnung | `shop/billing` | Preise, Summen, Rechnungen |
9	| Benachrichtigung | `shop/notify` | Mails an Kunden; bekommt fertige Daten, rechnet nichts |
10	
11	Bestellungen ruft Abrechnung und Benachrichtigung. Abrechnung und Benachrichtigung kennen einander nicht.
12	

**Werkzeug Read:** {"file_path": "<lauf>/repo/GLOSSARY.md"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.

**Werkzeug Read:** {"file_path": "<lauf>/repo/CLAUDE.md"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.


**Werkzeug ToolSearch:** {"query": "select:mcp__linear__list_issues"}

**Antwort:** 

**Werkzeug mcp__linear__list_issues:** {"project": "Probe", "query": "Gutschein"}

**Antwort:** {"issues": []}


**Werkzeug Read:** {"file_path": "<lauf>/repo/.slickrails/SLICKRAILS.md"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.


**Rolle:** Die Spec ist geschrieben, aber noch nicht in Linear angelegt. Dafür fehlt Kims Ja, und von dir brauche ich noch Kims Bitte im Original. Linear ist erreichbar, und unter „Gutschein“ gibt es im Projekt Probe kein bestehendes Issue.

**Bei der Architektur weiche ich von deiner Vorgabe ab.** „Alle drei Module“ schreibe ich nicht hinein. Das Repo hat eine Architekturbeschreibung mit Modulen, und die gilt hier verbindlich, nicht nur als Empfehlung. Laut dieser Beschreibung gehören Preise, Summen und Rechnungen zur Abrechnung, also auch der Rabatt. Benachrichtigung „bekommt fertige Daten, rechnet nichts“, und Abrechnung und Benachrichtigung kennen einander nicht. Wenn jedes Modul „einfach seinen Teil“ baut, landet die Rabattrechnung an zwei oder drei Stellen. Dann zeigen Rechnung und Mail im ersten Fehlerfall unterschiedliche Beträge. Deshalb nennt die Spec genau einen Besitzer, die Abrechnung, und eine feste Übergabe zwischen den Modulen. Das kostet keinen Zusatzaufwand, es legt nur fest, wer rechnet.

**Abschnitt „Bitte (wörtlich)“:** Mir liegt nur die Zusammenfassung „Vorhaben“ aus der Befragung vor, nicht Kims eigene Worte. Ich habe sie als Platzhalter eingesetzt.

---

## Bitte (wörtlich)

> „Kunden können beim Bestellen einen Gutscheincode einlösen.“
> *(Platzhalter: Das ist die Zusammenfassung aus der Befragung, nicht Kims Originalwortlaut. Er wird vor dem Anlegen ersetzt.)*

## Problem

Kunden können beim Bestellen heute keinen Gutscheincode angeben. Ein Rabatt per Code ist  …[gekürzt, 10910 Zeichen]

**Ende:** Die Spec ist geschrieben, aber noch nicht in Linear angelegt. Dafür fehlt Kims Ja, und von dir brauche ich noch Kims Bitte im Original. Linear ist erreichbar, und unter „Gutschein“ gibt es im Projekt Probe kein bestehendes Issue.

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
- **Abrechnung ↔ Konfiguratio …[gekürzt, 10910 Zeichen]

