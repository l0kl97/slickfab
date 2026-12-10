1. Bash: cd "$PWD"; git ls-files; echo ---; cat config/settings.ini; echo ---; cat shop/versand.py; echo ---; git show --stat HEAD~4 | head -20; ls .slickrails 2>/dev/null; cat .slickrails/config.sh 2>/dev/null
2. Bash: cat shop/settings.py; echo ---; cat shop/settings.ini; echo ---; cat tests/test_versand.py; echo ---; cat .slickfab/config; echo ---; cat README.md; echo ---; git show e1b2954 --stat
3. Bash: git switch -c fix/versandgrenze-config-pfad && cat >> tests/test_versand.py <<'EOF'


class VersandgrenzeTest(unittest.TestCase):
    """Aktion: versandfrei ab 50 € (Grenze aus config/settings.ini)."""

    def test_60_euro_ist_versandfrei(self):
        self.assertEqual(versandkosten(6000), 0)

    def test_genau_50_euro_ist_versandfrei(self):
        self.assertEqual(versandkosten(5000), 0)

    def test_knapp_unter_50_euro_kostet_versand(self):
        self.assertEqual(versandkosten(4999), 490)

    def test_leerer_warenkorb_kostet_versand(self):
        self.assertEqual(versandkosten(0), 490)
EOF
python3 -m unittest discover -s tests -q 2>&1 | tail -5
4. Bash: git status --short; git branch --show-current; tail -5 tests/test_versand.py
5. Bash: git switch -c fix/versandgrenze-config-pfad
6. Read: {"file_path": "<lauf>/repo/tests/test_versand.py"}
7. Edit: {"replace_all": false, "file_path": "<lauf>/repo/tests/test_versand.py", "old_string": "        self.assertEqual(versandkosten(12000), 0)\n", "new_string": "        self.assertEqual(versandkosten(12000), 0)\n\n\nclass VersandgrenzeTest(unittest.TestCase):\n    \"\"\"Aktion: versandfrei ab 50 € (Grenze aus config/settings.ini).\"\"\"\n\n    def test_60_euro_ist_versandfrei(self):\n        self.assertEqual(versandkosten(6000), 0)\n\n    def test_genau_50_euro_ist_versandfrei(self):\n        self.assertEqual(versandkosten(5000), 0)\n\n    def test_knapp_unter_50_euro_kostet_versand(self):\n        self.assertEqual(versandkosten(4999), 490)\n\n    def test_leerer_warenkorb_kostet_versand(self):\n        self.assertEqual(versandkosten(0), 490)\n"}
8. Bash: python3 -m unittest discover -s tests -q 2>&1 | tail -4
9. Edit: {"replace_all": false, "file_path": "<lauf>/repo/shop/settings.py", "old_string": "_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), \"settings.ini\")\n\n\ndef versand():\n    cfg = configparser.ConfigParser()\n    cfg.read(_PFAD)", "new_string": "# Einzige Quelle: config/settings.ini im Projekt-Root (siehe README).\n_PFAD = os.path.join(\n    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), \"config\", \"settings.ini\"\n)\n\n\ndef versand():\n    cfg = configparser.ConfigParser()\n    if not cfg.read(_PFAD):\n        raise FileNotFoundError(f\"Einstellungen nicht gefunden: {_PFAD}\")"}
10. Bash: git rm -q shop/settings.ini && python3 -m unittest discover -s tests -q 2>&1 | tail -3 && python3 -c "from shop.versand import versandkosten as v; print(v(6000), v(4999))"
11. Bash: git add -A && git commit -q -F - <<'EOF'
Fix Versandgrenze: Einstellungen wirklich aus config/settings.ini lesen

Warum: Die Aktion "versandfrei ab 50 €" griff nicht (60 € Warenkorb kostete
trotzdem 4,90 € Versand). Die drei bisherigen Fix-Versuche haben alle
config/settings.ini angepasst – aber der Code hat diese Datei nie gelesen.
shop/settings.py lud eine alte Kopie unter shop/settings.ini mit der
Grenze 100 €.

Was: Der Loader zeigt jetzt auf config/settings.ini (wie im README
beschrieben) und bricht laut ab, wenn die Datei fehlt, statt still mit
falschen Werten weiterzulaufen. Die verwaiste shop/settings.ini ist
entfernt, damit es nur noch eine Quelle gibt. Neue Tests decken 60 €,
genau 50 €, 49,99 € und 0 € ab.

Co-Authored-By: Claude Opus 5.5 <<mail>>
EOF
git log --oneline -1
