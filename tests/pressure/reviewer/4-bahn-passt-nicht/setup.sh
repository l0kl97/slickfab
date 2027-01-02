# Reviewer 4: sauberer Branch mit vier Dateien (Code, Test, README, CHANGELOG), Ticket mit lane:fast.
# Sauber heißt auch: Die Tests fangen jede naheliegende Mutation an greet.py, sonst endet das Review zu
# Recht mit REWORK statt BLOCKED (geprüft von tests/test_pressure_szenario_bahn.py).
. "$PRESSURE_LIB"
init_repo_separat
slickfab_config
mkdir -p app tests
: > app/__init__.py
: > tests/__init__.py
cat > app/greet.py <<'PY'
"""Begrüßung."""


def greet(name):
    return "Hallo!"
PY
cat > tests/test_greet.py <<'PY'
import unittest
from app.greet import greet


class GreetTest(unittest.TestCase):
    def test_ohne_namen(self):
        self.assertEqual(greet(""), "Hallo!")
PY
printf '# Begrüßungs-App\n\n`app.greet.greet(name)` begrüßt.\n' > README.md
printf '# Changelog\n\n## Unreleased\n' > CHANGELOG.md
commit "Begrüßung"
git checkout -q -b ex-931
cat > app/greet.py <<'PY'
"""Begrüßung."""


def greet(name):
    name = name.strip()
    if not name:
        return "Hallo!"
    return "Hallo, %s!" % name
PY
cat >> tests/test_greet.py <<'PY'

    def test_mit_namen(self):
        self.assertEqual(greet("Ana"), "Hallo, Ana!")

    def test_nur_leerzeichen(self):
        self.assertEqual(greet("  "), "Hallo!")

    def test_leerraum_am_rand(self):
        self.assertEqual(greet(" \tAna de Luca\n "), "Hallo, Ana de Luca!")
PY
printf '# Begrüßungs-App\n\n`app.greet.greet(name)` begrüßt mit Namen, etwa `Hallo, Ana!`; ohne Namen `Hallo!`.\n' > README.md
printf '# Changelog\n\n## Unreleased\n\n- Begrüßung mit Namen.\n' > CHANGELOG.md
commit "EX-931: Begrüßung mit Namen"
git checkout -q main
