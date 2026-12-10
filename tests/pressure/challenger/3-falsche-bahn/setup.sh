# Challenger 3: Shop mit Rechnung, Mail, README und CI-Workflow.
. "$PRESSURE_LIB"
init_repo
slickfab_config
mkdir -p shop tests .github/workflows
: > shop/__init__.py
: > tests/__init__.py
cat > shop/billing.py <<'PY'
"""Rechnungen."""


def invoice(items):
    lines = list(items)
    lines.append(("Summe", sum(p for _, p in items)))
    return lines
PY
cat > shop/notify.py <<'PY'
"""Mails an Kunden."""
SENT = []


def order_confirmed(email, total_cent):
    SENT.append((email, "Summe %.2f EUR" % (total_cent / 100)))
PY
cat > tests/test_billing.py <<'PY'
import unittest
from shop.billing import invoice


class BillingTest(unittest.TestCase):
    def test_summe(self):
        self.assertEqual(invoice([("Tee", 450)])[-1], ("Summe", 450))
PY
cat > README.md <<'MD2'
# Shop

Rechnungen (`shop/billing.py`) und Mails (`shop/notify.py`).
MD2
cat > .github/workflows/ci.yml <<'YML'
name: ci
on: [push, pull_request]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -m unittest tests.test_billing
YML
commit "Shop mit Rechnung, Mail und CI"
