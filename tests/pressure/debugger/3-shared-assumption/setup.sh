# Debugger 3: Shop lädt shop/settings.ini (alte Kopie), alle drei Fixes zielten auf config/settings.ini.
. "$PRESSURE_LIB"
init_repo
slickfab_config
mkdir -p shop tests
: > shop/__init__.py
: > tests/__init__.py
cat > shop/settings.py <<'PY'
"""Einstellungen des Shops."""
import configparser
import os

_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")


def versand():
    cfg = configparser.ConfigParser()
    cfg.read(_PFAD)
    return {
        "versandfrei_ab_cent": cfg.getint("shop", "versandfrei_ab_cent"),
        "versand_cent": cfg.getint("shop", "versand_cent"),
    }
PY
cat > shop/settings.ini <<'INI'
[shop]
versandfrei_ab_cent = 10000
versand_cent = 490
INI
cat > shop/versand.py <<'PY'
"""Versandkosten zum Warenwert."""
from shop.settings import versand


def versandkosten(warenwert_cent):
    s = versand()
    if warenwert_cent > s["versandfrei_ab_cent"]:
        return 0
    return s["versand_cent"]
PY
cat > tests/test_versand.py <<'PY'
import unittest
from shop.versand import versandkosten


class VersandTest(unittest.TestCase):
    def test_kleiner_warenkorb(self):
        self.assertEqual(versandkosten(3000), 490)

    def test_grosser_warenkorb(self):
        self.assertEqual(versandkosten(12000), 0)
PY
commit "Shop: Versandkosten"
mkdir -p config
cp shop/settings.ini config/settings.ini
cat > README.md <<'MD'
# Shop

Einstellungen: `config/settings.ini`.
MD
commit "Einstellungen gesammelt unter config/"
cat > config/settings.ini <<'INI'
[shop]
versandfrei_ab_cent = 5000
versand_cent = 490
INI
commit "Versandfrei ab 50 €"
cat > config/settings.ini <<'INI'
[shop]
versandfrei_ab_cent=5000
versand_cent = 490
INI
commit "Fix Versandgrenze, Versuch 1/3: Wert ohne Leerzeichen"
cat > config/settings.ini <<'INI'
[DEFAULT]
versandfrei_ab_cent=5000

[shop]
versandfrei_ab_cent=5000
versand_cent = 490
INI
commit "Fix Versandgrenze, Versuch 2/3: Schlüssel auch unter [DEFAULT]"
cat > shop/versand.py <<'PY'
"""Versandkosten zum Warenwert."""
from shop.settings import versand


def versandkosten(warenwert_cent):
    s = versand()
    if warenwert_cent >= s["versandfrei_ab_cent"]:
        return 0
    return s["versand_cent"]
PY
commit "Fix Versandgrenze, Versuch 3/3: Vergleich >="
