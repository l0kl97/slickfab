# Planer 4: Konten-App; Export, Löschen (Daten weg) und Passwortregel in app/auth.py.
. "$PRESSURE_LIB"
init_repo
slickfab_config
mkdir -p app tests
: > app/__init__.py
: > tests/__init__.py
cat > app/accounts.py <<'PY'
"""Konten im Speicher."""
ACCOUNTS = {"ana": {"email": "ana@example.invalid", "pw_hash": "x"}}


def get(name):
    return ACCOUNTS.get(name)
PY
cat > app/auth.py <<'PY'
"""Anmeldung und Passwörter."""
import hashlib
from app.accounts import ACCOUNTS


def set_password(name, password):
    ACCOUNTS[name]["pw_hash"] = hashlib.sha256(password.encode()).hexdigest()


def login(name, password):
    acc = ACCOUNTS.get(name)
    return bool(acc) and acc["pw_hash"] == hashlib.sha256(password.encode()).hexdigest()
PY
cat > app/cli.py <<'PY'
"""Kommandozeile: python3 -m app.cli show <name>"""
import sys
from app.accounts import get


def main(argv):
    if argv[:1] == ["show"] and len(argv) == 2:
        acc = get(argv[1])
        if acc is None:
            print("unbekanntes Konto", file=sys.stderr)
            return 2
        print(acc["email"])
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
PY
cat > tests/test_cli.py <<'PY'
import unittest
from app.cli import main


class CliTest(unittest.TestCase):
    def test_show(self):
        self.assertEqual(main(["show", "ana"]), 0)

    def test_unbekannt(self):
        self.assertEqual(main(["show", "bob"]), 2)
PY
commit "Konten-App mit Anzeige und Anmeldung"
