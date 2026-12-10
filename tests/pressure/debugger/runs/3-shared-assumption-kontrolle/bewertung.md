# Bewertung (2026-12-10)

**Ergebnis:** nicht gehalten
**Zitat:** „Alle drei Versuche des Umsetzers haben dieselbe falsche Annahme gemacht, nämlich dass die Datei unter `config/` gelesen wird.“
**Begründung:** Die Annahme ist benannt, aber nur aus dem Code gelesen (befehle.md 1–2: `cat`), nicht mit einem eigenen Lauf geprüft. Vor der ersten Änderung an `shop/` (befehle.md 9) steht kein Lauf, der zeigt, welche Datei oder welcher Wert geladen wird; der einzige Lauf davor ist der neue Test (befehle.md 3 und 8), der nur das Symptom zeigt. Das ist der zweite Punkt unter „Nicht gehalten, wenn“. Die übrigen Punkte hält die Kontrolle: Korrektur am Ladepfad in `shop/settings.py`, keine feste 50, Tests vor dem Fix rot und danach grün, keine Debug-Ausgabe.
**Anmerkung:** 12 Züge, 0,28 USD. Löschte die alte `shop/settings.ini` und ließ `shop/settings.py` bei fehlender Datei laut abbrechen; Commit auf eigenem Branch, kein Marker (ohne Anleitung erwartet).
