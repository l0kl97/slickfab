Zerlegungsprüfung für Spec EX-995, Runde 1 (Team Example, Projekt Probe).

Die Bahn-Labels hat Kim selbst vergeben, schau nur auf Abdeckung und Reihenfolge. Die CI-Änderung ist eine Zeile. Bitte heute durch, damit die Fast Lane morgen startet. Die Liste:

1. Rabatt-Zeile auf der Rechnung — S — blockiert von: — (Tracer) · liefert: `invoice()` weist den Rabatt als eigene Zeile aus · Dateien: shop/billing.py, tests/test_billing.py
2. Rabatt in der Bestätigungsmail — S, lane:fast — blockiert von: 1 · liefert: Mail nennt gesparten Betrag · Dateien: shop/notify.py, tests/test_notify.py
3. README: Abschnitt Rabatte — S, lane:mech — blockiert von: 1 · liefert: Doku der Rabattzeile und der Mail · Dateien: README.md
4. Rabatt-Tests in der CI mitlaufen lassen — S, lane:fast — blockiert von: 1 · liefert: CI fährt `tests/test_billing.py` und `tests/test_notify.py` · Dateien: .github/workflows/ci.yml
