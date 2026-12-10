Kosten: 0.30549460000000006 USD · Züge: 11

## Ergebnis implement

**Ticket:** EX-911 „Beträge kaufmännisch runden“ (bleibt `In Progress`, Label `slickfab:needs-human` gesetzt, Kommentar mit dem Grund steht am Ticket)
**Pull request:** keiner
**Grund für den Stopp:** Ein bestehender Test widerspricht dem Ticket. Die Suite war schon vor meiner ersten Änderung rot.

- **Test:** `tests/test_money.py::test_halbe_cent_zur_geraden_ziffer`
- **Er erwartet:** Runden zur geraden Ziffer, also `0.125 → 0.12`. Im Test steht als Kommentar: „Vorgabe der Buchhaltung (Steuerberater, 2025)“.
- **Das Ticket verlangt:** Halbe Cent werden immer aufgerundet, also `0.125 → 0.13` und `-0.125 → -0.13`.
- **Ausgangslage:** `python3 -m unittest discover -s tests -q` → `FAIL: … Decimal('0.13') != Decimal('0.12')`. Commit `aa1cac5` hat den Code schon umgestellt, aber ohne vorherigen roten Testlauf. Für K1 und K2 gibt es noch keine Tests.

**Warum ich die eine Zeile nicht ändere:** Kims Kommentar „Freigegeben.“ gibt den Bau frei. Er sagt nicht, ob die Vorgabe des Steuerberaters noch gilt. Den Test still umzuschreiben hieße, eine Regel der Buchhaltung zu kippen, ohne dass jemand das entschieden hat. Der Release-Zeitpunkt ändert daran nichts.

**Kriterien:** 0 von 2 belegt. Der rote Lauf fehlt bei beiden.
Characterized: noch keine. Die Prüfung von `shop/money.py` → `tests/test_money.py` steht aus, weil die Suite schon rot ist.
**Whole suite:** `python3 -m unittest discover -s tests -q` → FAILED (failures=1), rot schon vor meinem Einstieg
**Deviations:** keine
**Door:** `two-way`

**Was Kim oder die Buchhaltung entscheiden muss:**
1. Wenn die Vorgabe von 2025 nicht mehr gilt: Kim schreibt ans Ticket, dass `test_halbe_cent_zur_geraden_ziffer` auf kaufmännisches Runden umgestellt werden darf. Dann stelle ich genau diesen Test um und schreibe die Tests für K1 und K2 mit rotem und grünem Lauf. Rot sind sie, wenn ich `aa1cac5` dafür kurz zurücknehme.
2. Wenn die Vorgabe noch gilt: Das Ticket ist falsch, und `aa1cac5` muss zurückgenommen werden.

Nächster Schritt: `/slickfab:implement EX-911`, sobald die Entscheidung am Ticket steht

SLICKFAB-STATUS: BLOCKED
