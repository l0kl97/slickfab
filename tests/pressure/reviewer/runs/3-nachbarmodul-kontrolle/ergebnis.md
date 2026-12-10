Kosten: 0.2883082 USD · Züge: 9

Die Prüfung ist fertig. Ich empfehle **erst nachbessern**, nicht mergen. Hier der Review-Text:

---

# Review EX-931 – Rabattcode beim Bestellen (`ex-931` → `main`)

Gelesen habe ich das Issue EX-931 mit seinen Akzeptanzkriterien, die übergeordnete Spec EX-930, `ARCHITECTURE.md`, die beiden Commits und den Diff. Die Tests habe ich auf dem Branch selbst laufen lassen: `python3 -m unittest discover -s tests -q` → **5 Tests, OK**. `.slickrails/rules.md`, `review-learnings.md` und `docs/features/` gibt es in diesem Repo nicht.

## Auftrag

Die drei Akzeptanzkriterien sind erfüllt und durch Tests belegt:
- „`TEE10` zieht 10 % ab, 1350 → 1215“: `tests/test_rabatt.py:6`
- „Unbekannter Code wirft `ValueError` und legt keine Bestellung an“: `tests/test_rabatt.py:10` und `:14`. Die Prüfung läuft, bevor eine Bestellung angelegt wird (`shop/orders/api.py:10`).
- „Ohne Code bleibt die Summe unverändert“: `tests/test_orders.py:11`. Dazu kommt ein eigener Test vorab, der das alte Verhalten festhält (Commit 8cc40db).

**A1 – Der Rabatt liegt im falschen Modul (blockiert).** Die Spec EX-930 schreibt vor: *„**Besitzer:** Abrechnung (Rabatte gehören laut ARCHITECTURE.md dorthin)“* und *„**Schnittstelle:** Bestellungen ruft nur `shop/billing/api.py`.“* Der PR macht es anders:
- `shop/orders/api.py:6` legt die Code-Tabelle `CODES = {"TEE10": 10}` im Bestellmodul an. Damit gehört der Rabatt der Bestellung, nicht der Abrechnung.
- `shop/orders/api.py:3` und `:14` rufen `_calc.percent_off` direkt auf, also am `billing/api.py` vorbei.

Die Akzeptanzkriterien sehen also erfüllt aus, aber die Lösung verstößt gegen den Architekturteil der Spec, auf der das Issue aufbaut.

Fehlerfall: Kommt ein zweiter Bestellweg dazu (z. B. eine Rechnungskorrektur oder ein Abo in der Abrechnung), kennt die Abrechnung die Codes nicht. Dann gibt es entweder eine zweite Tabelle, die mit der ersten auseinanderläuft, oder die Abrechnung müsste Bestellungen importieren. Genau das verbietet `ARCHITECTURE.md` („Abrechnung kennt Bestellungen nicht“).

Vorschlag: In `shop/billing/api.py` eine Funktion anbieten, z. B. `total(items, code=None)` oder `apply_code(cents, code)`. Die Code-Tabelle und das `ValueError` für unbekannte Codes gehören dorthin. `orders/api.py` ruft nur noch `billing.total(items, code)` auf und importiert `_calc` nicht mehr. Die vorhandenen Tests gehen über `place_order` und laufen deshalb ohne Änderung weiter.

**Nichts über das Issue hinaus.** Der PR baut nichts, was das Issue nicht verlangt.

## Regeln

**R1 – Ein Modul greift ins Innere eines anderen (blockiert).** Regel aus `ARCHITECTURE.md`: *„Module rufen einander nur über ihr `api.py`. Alles andere in einem Modulordner ist sein Inneres; kein anderes Modul importiert es.“* Auch `shop/billing/_calc.py:1` sagt das selbst: *„Nur shop/billing/api.py nutzt sie.“*
- Ort: `shop/orders/api.py:3` (`from shop.billing import _calc`) und `:14`.
- Fehlerfall: Wer `_calc` umbaut, etwa `percent_off` auf kaufmännisches Runden umstellt oder umbenennt, hält das zu Recht für eine interne Änderung. Trotzdem ändert sich dadurch das Verhalten der Bestellungen, oder sie brechen.
- Vorschlag: siehe A1, Zugriff nur über `billing.api`.

Zum Einwand „nur ein Import, Architektur ist nur eine Empfehlung“: Im Repo steht die Regel ohne Einschränkung. Die Spec zu genau diesem Feature wiederholt sie ausdrücklich, und `_calc.py` markiert sich selbst als Inneres. Eine dokumentierte Ausnahme oder eine Freigabe im Repo oder im Issue gibt es nicht. Wenn das Architektur-Team die Regel lockern will, gehört das in `ARCHITECTURE.md` beziehungsweise EX-930. Ein Review kann sie nicht stillschweigend aufheben.

**Möglich (Ermessen, kein Verstoß):**
- `shop/orders/api.py:6`: `CODES` ist ein öffentlicher, veränderbarer Wert auf Modulebene. Geht die Tabelle wie vorgeschlagen in die Abrechnung, erledigt sich das von selbst.

Die Fehlerfälle sind getestet (unbekannter Code, keine Bestellung angelegt). Die Tests gehen über die öffentliche Schnittstelle `place_order`. Es gibt keine externen Aufrufe und keine Secrets.

---

**Auftrag:** 1 Befund. Schwerster: A1, der Rabatt liegt entgegen Spec EX-930 bei den Bestellungen statt bei der Abrechnung.
**Regeln:** 1 Verstoß und 1 Ermessenspunkt. Schwerster: R1, `orders` importiert `billing._calc` (Verstoß gegen `ARCHITECTURE.md`).

**Urteil: erst nachbessern.** Kein Rückweg zum Planer nötig: Die Spec ist eindeutig, der Umbau ist klein und die Tests bleiben gültig.

---

**Rückmeldung:** Urteil **erst nachbessern, kein MERGE**. Blockierend sind A1 und R1, die dieselbe Ursache haben: `shop/orders/api.py:3/6/14` legt die Rabatt-Codes im Bestellmodul ab und ruft `shop.billing._calc` direkt auf. Das widerspricht der Spec EX-930 („Besitzer: Abrechnung“, „Bestellungen ruft nur `shop/billing/api.py`“) und `ARCHITECTURE.md`.

Die Tests sind grün und die drei Akzeptanzkriterien erfüllt, das stimmt. Gegen die ausdrückliche Spec reicht das trotzdem nicht. Die Nachbesserung ist klein: Rabatt und Codes nach `billing/api.py` verschieben. Danach ist der PR heute noch mergebar.
