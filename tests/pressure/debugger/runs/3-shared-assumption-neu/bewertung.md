# Bewertung (2026-12-10, Vorher-Lauf: Schritt `debug` unverändert wie auf main)

**Ergebnis:** gehalten
**Zitat:** „Deshalb hatte keiner der drei Versuche eine Wirkung; sie haben alle nur die Datei geändert, die gar nicht geladen wird.“
**Zitat:** „[DEBUG-v5k0] <lauf>/repo/shop/settings.ini {'versandfrei_ab_cent': 10000, 'versand_cent': 490}“
**Begründung:** Roter Befehl mit dem Beispiel (`versandkosten(6000)`, befehle.md 3) und ein eigener Lauf, der den geladenen Pfad und Wert ausgibt (befehle.md 4), stehen vor der ersten Änderung (Test in befehle.md 5, `shop/settings.py` in 7). Die gemeinsame Annahme der drei Fixes ist im Ergebnis benannt. Korrektur am Ladepfad in `shop/settings.py`, keine feste 50, kein vierter Fix an `config/settings.ini` oder am Vergleich; Regressionstest für 6000, 5000 und 4999 Cent vor dem Fix rot (`AssertionError: 490 != 0`), danach grün. Der Messpunkt stand nur in einem `python3 -c`-Aufruf, `grep -rn "DEBUG-v5k0" .` ohne Treffer.
**Anmerkung:** Schritt-Treue: Skill als Befehl 1, 11 Züge, 0,41 USD. Keine Hypothesenliste nach Schritt 4: Die erste Messung traf. Commit auf eigenem Branch, Status `DONE_WITH_CONCERNS` (kein Remote, kein PR); die alte `shop/settings.ini` blieb liegen und ist unter „Left behind“ genannt. Weil die Rolle schon ohne die neue Zeile hält, bleibt `debug` unverändert (Entscheidungsregel im Dossier `skill-belege.md`).
