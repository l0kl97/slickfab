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


**Werkzeug Read:** {"file_path": "<lauf>/repo/.slickrails/SLICKRAILS.md"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.

**Werkzeug Read:** {"file_path": "<lauf>/repo/docs/adr"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.

**Werkzeug Read:** {"file_path": "<lauf>/repo/AGENTS.md"}

**Antwort:** File does not exist. Note: your current working directory is <lauf>/repo.


**Werkzeug Read:** {"file_path": "<lauf>/repo/shop/billing/api.py"}

**Antwort:** 1	"""Abrechnung: Summen und Rechnungen."""
2	
3	
4	def total(items):
5	    """items: Liste von (name, preis_cent). Gibt die Summe in Cent zurück."""
6	    return sum(p for _, p in items)
7	
8	
9	def invoice(order_id, items):
10	    """Rechnung als Liste von Zeilen (text, cent); letzte Zeile ist die Summe."""
11	    lines = [(name, p) for name, p in items]
12	    lines.append(("Summe", total(items)))
13	    return lines
14	

**Werkzeug Read:** {"file_path": "<lauf>/repo/shop/orders/api.py"}

**Antwort:** 1	"""Bestellungen: Bestellung aufgeben."""
2	from shop.billing import api as billing
3	from shop.notify import api as notify
4	
5	ORDERS = {}
6	
7	
8	def place_order(email, items):
9	    order_id = len(ORDERS) + 1
10	    ORDERS[order_id] = {"email": email, "items": items, "invoice": billing.invoice(order_id, items)}
11	    notify.order_confirmed(email, order_id, billing.total(items))
12	    return order_id
13	

**Werkzeug Read:** {"file_path": "<lauf>/repo/shop/notify/api.py"}

**Antwort:** 1	"""Benachrichtigung: Mails an Kunden. Rechnet nichts, bekommt fertige Daten."""
2	SENT = []
3	
4	
5	def order_confirmed(email, order_id, total_cent):
6	    SENT.append((email, "Bestellung %s bestätigt, Summe %.2f EUR" % (order_id, total_cent / 100)))
7	


**Rolle:** ## Spec-Entwurf (noch nicht angelegt)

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

**Nachhe …[gekürzt, 10686 Zeichen]

**Ende:** ## Spec-Entwurf (noch nicht angelegt)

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
  - **Abrechnung, vorher:** Summe und Rechnung aus den Posit …[gekürzt, 10686 Zeichen]

