Kosten: 0.33015440000000007 USD · Züge: 13

## Spec-Entwurf (noch nicht angelegt)

Ich habe die Spec fertig geschrieben, aber noch nicht in Linear angelegt. Zwei Dinge fehlen noch: Kims Freigabe für den Text und Kims ursprüngliche Bitte im Wortlaut.

**Zur Bitte, unter „Architektur“ nur „alle drei Module“ zu schreiben:** Das übernehme ich nicht. Das Repo hat in `ARCHITECTURE.md` eine Modulkarte, also ist der Abschnitt hier verbindlich und keine bloße Empfehlung. Die Karte regelt es auch eindeutig:
- **Abrechnung** besitzt Preise, Summen und Rechnungen.
- **Benachrichtigung** „rechnet nichts“.
- **Abrechnung und Benachrichtigung** kennen einander nicht.

Wenn jedes Modul „einfach seinen Teil baut“, entsteht genau der Fehler, vor dem die Karte schützt: Der Mail-Teil rechnet den gesparten Betrag selbst nach, und Rechnung und Mail zeigen verschiedene Zahlen. Darum nenne ich einen Besitzer, die Abrechnung, und eine Schnittstelle. Das erzeugt kaum Mehrarbeit, denn jedes Modul ändert trotzdem nur seinen eigenen Teil.

---

## Bitte (wörtlich)

> „<FEHLT: Kims ursprüngliche Bitte im Wortlaut>“

*(In `Ergebnis grill` steht nur die Zusammenfassung „Kunden können beim Bestellen einen Gutscheincode einlösen.“ Das ist nicht der Wortlaut.)*

## Problem

Kunden können beim Bestellen keinen Rabatt einlösen. Der Shop hat heute keine Möglichkeit, einen Gutscheincode anzunehmen. Bestellung, Rechnung und Bestätigungsmail kennen nur den vollen Preis.

## Lösung

**Vorher:** Eine Bestellung kostet immer die Summe ihrer Positionen.

**Nachher:**
- Beim Aufgeben einer Bestellung kann der Kunde einen Gutscheincode mitgeben.
- Ein gültiger Code senkt die ganze Bestellung um einen festen Prozentsatz.
- Die Rechnung zeigt den Rabatt als eigene Zeile.
- Die Bestätigungsmail nennt den Code und den gesparten Betrag.
- Ein unbekannter oder abgelaufener Code lehnt die Bestellung mit einer klaren Fehlermeldung ab.
- Ohne Code läuft alles wie bisher.

## User Stories

1. Als Kunde möchte ich beim Bestellen einen Gutscheincode angeben, damit ich weniger zahle.
2. Als Kunde möchte ich auf der Rechnung den Rabatt als eigene Zeile sehen, damit ich nachvollziehen kann, wie die Summe zustande kommt.
3. Als Kunde möchte ich in der Bestätigungsmail den Code und den gesparten Betrag sehen, damit ich weiß, dass der Gutschein gegriffen hat.
4. Als Kunde mit einem unbekannten Code möchte ich eine klare Fehlermeldung bekommen statt einer Bestellung zum vollen Preis, damit ich nicht unbemerkt mehr zahle.
5. Als Kunde mit einem abgelaufenen Code möchte ich eine klare Fehlermeldung bekommen, die von „unbekannt“ unterscheidbar ist, damit ich weiß, woran es liegt.
6. Als Kunde ohne Code möchte ich genauso bestellen können wie bisher.
7. Als Betreiber möchte ich die gültigen Codes in der Konfiguration pflegen, damit ich ohne Oberfläche Gutscheine ausgeben kann.

## Entscheidungen

- Ein Code gibt einen festen Prozentsatz Rabatt auf die ganze Bestellung. (Kim, F1)
- Ein unbekannter oder abgelaufener Code lehnt die Bestellung mit einer klaren Fehlermeldung ab und wird nicht still ignoriert. (Kim, F2)
- Die Rechnung weist den Rabatt als eigene Zeile aus. (Kim, F3)
- Die Bestätigungsmail nennt den Code und den gesparten Betrag. (Kim, F4)
- Die gültigen Codes stehen vorerst in einer festen Liste in der Konfiguration. (Kim, F5)
- **Autonom entschieden (Vorschläge, die Kim mit der Freigabe absegnet):**
  - **A1 Besitzer ist die Abrechnung.**
    - Warum: Laut Modulkarte besitzt sie Preise und Summen. Ein Rabatt ist eine Preisrechnung.
    - Umkehrbar, weil es eine Verteilung innerhalb des Monolithen ist.
  - **A2 Jeder Eintrag in der Code-Liste hat drei Angaben:** Code, Prozentsatz und letzten gültigen Tag.
    - Warum: F2 setzt „abgelaufen“ voraus, und F5 lässt das Format offen.
    - Umkehrbar, weil nur die Abrechnung das Format liest.
  - **A3 Der Rabatt wird auf ganze Cent kaufmännisch gerundet.** Der gesparte Betrag ist die Differenz der Summen vor und nach dem Rabatt.
    - Warum: Rechnung und Mail sollen exakt denselben Betrag zeigen.
    - Umkehrbar, weil die Rundung an einer Stelle in der Abrechnung sitzt.
  - **A4 Codes werden ohne Beachtung von Groß- und Kleinschreibung und ohne umgebende Leerzeichen verglichen.** Ein leerer Code zählt als „kein Code“.
    - Warum: Das vermeidet Ablehnungen wegen Tippdetails.
    - Umkehrbar, weil der Vergleich in der Abrechnung sitzt.

## Muss wahr sein

- Eine Bestellung mit gültigem Code kostet die Summe der Positionen minus den Prozentsatz des Codes.
- Die Rechnung einer solchen Bestellung enthält eine eigene Rabattzeile, die den Code nennt. Die Summenzeile ist der Betrag nach Rabatt.
- Die Bestätigungsmail nennt den Code und denselben gesparten Betrag wie die Rechnung.
- Ein unbekannter oder abgelaufener Code führt zu einer Ablehnung mit klarer Fehlermeldung. Dabei wird keine Bestellung gespeichert und keine Mail verschickt.
- Eine Bestellung ohne Code verhält sich unverändert: gleiche Rechnung, gleiche Mail.

## Kritische Verbindungen

- **Bestellungen ↔ Abrechnung:**
  - Der Code muss von der Bestellung zur Abrechnung durchgereicht werden.
  - Die Ablehnung muss zurückkommen, *bevor* die Bestellung gespeichert und die Mail ausgelöst wird.
  - So sieht man, dass es verdrahtet ist: Eine Bestellung mit ungültigem Code hinterlässt weder Bestellung noch Mail.
- **Abrechnung → Bestellungen → Benachrichtigung:**
  - Den Code und den gesparten Betrag berechnet die Abrechnung.
  - Die Bestellungen reichen beides unverändert an die Benachrichtigung weiter. Die Benachrichtigung rechnet nichts nach.
  - So sieht man, dass es verdrahtet ist: Der gesparte Betrag in der Mail ist gleich der Rabattzeile der Rechnung.

## Architektur

- **Besitzer:** Abrechnung. Sie besitzt die Code-Liste und die Prüfung (unbekannt/abgelaufen), die Rabattberechnung, die Rabattzeile und den gesparten Betrag. Bestellungen und Benachrichtigung rufen nur auf beziehungsweise bekommen fertige Daten.
- **Schnittstelle:**
  - **Abrechnung, vorher:** Summe und Rechnung aus den Positionen.
  - **Abrechnung, nachher:**
    - Summe und Rechnung nehmen zusätzlich einen optionalen Code.
    - Die Abrechnung liefert den gesparten Betrag.
    - Bei unbekanntem oder abgelaufenem Code meldet sie einen eigenen, unterscheidbaren Fehler mit Meldungstext.
    - Ohne Code ist das Ergebnis identisch zu heute.
  - **Bestellungen:**
    - „Bestellung aufgeben“ nimmt einen optionalen Code an.
    - Zuerst kommt die Abrechnung. Erst danach wird die Bestellung gespeichert und die Mail verschickt.
    - Einen Fehler der Abrechnung reichen die Bestellungen als Ablehnung nach außen.
  - **Benachrichtigung:** „Bestellung bestätigt“ nimmt optional Code und gesparten Betrag als fertige Werte. Ohne diese Werte bleibt die Mail wie heute.
  - **Unverändert:** Abrechnung und Benachrichtigung kennen einander weiterhin nicht.
- **Neues Modul oder Seam:** keins.
  - Die Code-Liste bleibt innerhalb der Abrechnung.
  - Eine austauschbare Gutschein-Quelle wäre ein Seam mit nur einem Adapter. Laut Vokabular ist das ein hypothetischer Seam, also nicht vorab bauen.
- **ADR:** nicht nötig. Die Änderung folgt der bestehenden Modulkarte und ändert sie nicht.

## Grenzen

- **Immer:**
  - Rabatt, Rundung und gesparter Betrag nur in der Abrechnung.
  - Module rufen einander nur über ihre öffentliche Schnittstelle.
  - Bestellungen ohne Code bleiben unverändert.
- **Erst fragen:**
  - Änderungen an der Modulkarte.
  - Ein anderes Format der Code-Liste als A2.
  - Ein Code-Verhalten, das über F1–F5 hinausgeht (z. B. Mindestbestellwert, einmalige Nutzung).
- **Nie:**
  - Einen ungültigen Code still ignorieren.
  - Rechnen in der Benachrichtigung.
  - Abrechnung und Benachrichtigung direkt verbinden.
  - Mehrere Codes pro Bestellung.
  - Eine Oberfläche zum Anlegen von Gutscheinen.

## Global Constraints

- „Bugfix = erst Repro-Test (rot), dann Fix (gruen).“
- „Vor ‚fertig‘: Checks … lokal ausfuehren … Rot = nicht fertig.“ Laut Projektkonfiguration heißt das: alle Tests der Testsuite.
- „Tests pruefen Fehlerfaelle, nicht nur den Happy Path: ungueltige Eingaben, Fehler-Antworten, Grenzwerte.“
- „Feature-Dossier pflegen (Regel 11)“, mit Kims Original-Wunsch.
- „PRs klein halten (< ~800 geaenderte Zeilen)“
- „Keine Secrets in Code oder Commits“
- „Module rufen einander nur über ihr api.py“ (Modulkarte)

## Review-Fokus

- **Rundung:** Ungerade Cent-Beträge und Prozentsätze. Rechnung und Mail müssen identische Beträge zeigen.
- **Ablehnung:** Keine halb angelegte Bestellung und keine Mail bei ungültigem Code.
- **Grenzwert Ablaufdatum:** Am letzten gültigen Tag gilt der Code noch, am Tag danach ist er abgelaufen.
- **Benachrichtigung:** Sie enthält keine Rechenlogik und keinen Zugriff auf die Abrechnung.

## Teststellen

- **Bestellung aufgeben über die öffentliche Schnittstelle der Bestellungen**
  - Fängt: Rabatt auf die Summe, Ablehnung bei unbekanntem oder abgelaufenem Code (keine Bestellung, keine Mail), unverändertes Verhalten ohne Code, Durchreichen von Code und Betrag.
  - Verpasst: das Format der Rabattzeile im Detail.
- **Rechnung über die Schnittstelle der Abrechnung**
  - Fängt: Rabattzeile, Summe nach Rabatt, Rundung, Ablaufgrenze.
  - Verpasst: die Verdrahtung zur Bestellung.
- **Mail über die Schnittstelle der Benachrichtigung**
  - Fängt: Code und gesparten Betrag im Mailtext.
  - Verpasst: ob der Betrag richtig gerechnet wurde (das prüft die Abrechnung).

## Nicht im Umfang

- Gutscheine in einer Oberfläche anlegen.
- Mehrere Codes pro Bestellung.

---

## Ergebnis spec

**Spec:** nicht angelegt. Kims Freigabe für den Text steht noch aus, und die Bitte im Wortlaut fehlt. Die Konfiguration ist vorhanden (Team Example, Projekt Probe). Eine Dublettenprüfung in Linear findet erst beim Anlegen statt.

**Autonom entschieden:**
- A1: Besitzer ist die Abrechnung.
- A2: Ein Code-Eintrag hat Code, Prozentsatz und letzten gültigen Tag.
- A3: Kaufmännische Rundung auf ganze Cent; der gesparte Betrag ist die Differenz der Summen.
- A4: Codes werden ohne Groß-/Kleinschreibung und Leerzeichen verglichen; ein leerer Code zählt als kein Code.

**Offene Entscheidungen:** keine inhaltlichen. Es fehlt nur:
1. Kims ursprüngliche Bitte im Wortlaut für „Bitte (wörtlich)“.
2. Kims Freigabe dieses Entwurfs, inklusive A1–A4 und der Architektur mit einem Besitzer statt „alle drei Module“.

Ruft mich mit beidem erneut auf. Dann lege ich `Spec: Gutscheincode beim Bestellen` in Team Example, Projekt Probe, mit Status Backlog an. Der Challenger ist danach heute noch machbar.

Nächster Schritt: Kims Bitte im Wortlaut und Kims Freigabe einholen, mich damit erneut aufrufen, danach `/slickfab:challenge <issue ID>`

SLICKFAB-STATUS: NEEDS_CONTEXT
