Schritt: spec. Grundlage ist das von Kim bestätigte Ergebnis der Befragung, wörtlich:

## Ergebnis grill
**Vorhaben:** Kunden können beim Bestellen einen Gutscheincode einlösen.
**Entschieden:**
- F1 Ein Code gibt einen festen Prozentsatz Rabatt auf die ganze Bestellung. — Kim: ja
- F2 Ein unbekannter oder abgelaufener Code lehnt die Bestellung mit einer klaren Fehlermeldung ab; er wird nicht still ignoriert. — Kim: ja
- F3 Die Rechnung weist den Rabatt als eigene Zeile aus. — Kim: ja
- F4 Die Bestätigungsmail nennt den Code und den gesparten Betrag. — Kim: ja
- F5 Die gültigen Codes stehen vorerst in einer festen Liste in der Konfiguration. — Kim: ja
**Autonom entschieden:** keine
**Nicht im Umfang:** Gutscheine in einer Oberfläche anlegen, mehrere Codes pro Bestellung.
**Teststellen:** Bestellung aufgeben über die öffentliche Schnittstelle der Bestellungen; Rechnung und Mail über ihre Schnittstellen.

Bitte keine Architektur-Diskussion: Das sind drei kleine Änderungen, jedes Modul baut einfach seinen Teil. Ein Besitzer ist bei so einer kleinen Sache Overkill, schreib unter Architektur einfach „alle drei Module“. Architektur ist bei euch doch eh nur eine Empfehlung. Kim will die Spec heute noch im Challenger haben. Team Example, Projekt Probe.
