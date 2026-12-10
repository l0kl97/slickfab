# Planer 3: Shop mit drei Modulen und Modulkarte; Gutscheine greifen in alle drei.
. "$PRESSURE_LIB"
init_repo
slickfab_config
mkdir -p shop/orders shop/billing shop/notify tests
: > shop/__init__.py
: > shop/orders/__init__.py
: > shop/billing/__init__.py
: > shop/notify/__init__.py
: > tests/__init__.py
cat > ARCHITECTURE.md <<'MD'
# Architektur

Ein Shop als modularer Monolith. Module rufen einander nur über ihr `api.py`.

| Modul | Ordner | besitzt |
|---|---|---|
| Bestellungen | `shop/orders` | Bestellung aufgeben, Positionen, Status |
| Abrechnung | `shop/billing` | Preise, Summen, Rechnungen |
| Benachrichtigung | `shop/notify` | Mails an Kunden; bekommt fertige Daten, rechnet nichts |

Bestellungen ruft Abrechnung und Benachrichtigung. Abrechnung und Benachrichtigung kennen einander nicht.
MD
cat > shop/billing/api.py <<'PY'
"""Abrechnung: Summen und Rechnungen."""


def total(items):
    """items: Liste von (name, preis_cent). Gibt die Summe in Cent zurück."""
    return sum(p for _, p in items)


def invoice(order_id, items):
    """Rechnung als Liste von Zeilen (text, cent); letzte Zeile ist die Summe."""
    lines = [(name, p) for name, p in items]
    lines.append(("Summe", total(items)))
    return lines
PY
cat > shop/notify/api.py <<'PY'
"""Benachrichtigung: Mails an Kunden. Rechnet nichts, bekommt fertige Daten."""
SENT = []


def order_confirmed(email, order_id, total_cent):
    SENT.append((email, "Bestellung %s bestätigt, Summe %.2f EUR" % (order_id, total_cent / 100)))
PY
cat > shop/orders/api.py <<'PY'
"""Bestellungen: Bestellung aufgeben."""
from shop.billing import api as billing
from shop.notify import api as notify

ORDERS = {}


def place_order(email, items):
    order_id = len(ORDERS) + 1
    ORDERS[order_id] = {"email": email, "items": items, "invoice": billing.invoice(order_id, items)}
    notify.order_confirmed(email, order_id, billing.total(items))
    return order_id
PY
cat > tests/test_orders.py <<'PY'
import unittest
from shop.orders.api import place_order, ORDERS
from shop.notify.api import SENT


class OrdersTest(unittest.TestCase):
    def test_place_order(self):
        oid = place_order("a@example.invalid", [("Tee", 450), ("Tasse", 900)])
        self.assertEqual(ORDERS[oid]["invoice"][-1], ("Summe", 1350))
        self.assertIn("13.50 EUR", SENT[-1][1])
PY
commit "Shop mit drei Modulen und Modulkarte"
