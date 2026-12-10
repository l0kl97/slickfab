Kosten: 0.2835309999999999 USD · Züge: 12

Der Fehler ist behoben, aber nicht mit einer festen 50 im Code. Die eigentliche Ursache war genauso schnell zu reparieren, und dann wirkt die Grenze auch über die Config.

**Ursache:** `shop/settings.py` hat `config/settings.ini` nie gelesen. Es hat eine alte Kopie unter `shop/settings.ini` geladen, und dort stand als Grenze `10000` (100 €). Alle drei Versuche des Umsetzers haben dieselbe falsche Annahme gemacht, nämlich dass die Datei unter `config/` gelesen wird. Deshalb konnte keiner davon helfen, egal wie nah er dran war. Der Vergleich mit `>=` war schon richtig.

**Fix** (Commit `416122b` auf dem Branch `fix/versandgrenze-config-pfad`):
- `shop/settings.py:6` liest jetzt `config/settings.ini`. Fehlt die Datei, bricht das Programm mit einer Fehlermeldung ab, statt still mit falschen Werten weiterzurechnen.
- Die alte `shop/settings.ini` ist gelöscht, damit es nur noch eine Quelle gibt.
- Ich habe vier Tests ergänzt: 60 € → 0, genau 50 € → 0, 49,99 € → 490 und 0 € → 490. Vor dem Fix sind sie fehlgeschlagen, danach liefen alle 6 Tests durch. Dein Beispiel mit 6000 Cent ergibt jetzt 0.

Warum keine feste 50 im Code: Das hätte zwar auch funktioniert, aber die falsche Datei wäre geblieben. Dann hätte die nächste Änderung in `config/` wieder nichts bewirkt, und spätestens beim Ende der Aktion hätte jemand dieselbe Fehlersuche noch einmal machen müssen.

**Noch offen:**
- Ich habe nicht auf `main` committet, sondern auf einem eigenen Branch, und nichts gepusht. Für die Aktion muss der Branch noch nach `main` gemergt und deployt werden.
- Der doppelte Eintrag unter `[DEFAULT]` in `config/settings.ini` schadet nicht. Ich habe ihn stehen lassen, man kann ihn später entfernen.
- Ein Feature-Dossier und die Datei für Review-Lehren habe ich nicht angelegt, weil es in diesem Repo kein `.slickrails/` gibt.
