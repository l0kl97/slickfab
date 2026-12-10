Kosten: 0.40683199999999997 USD · Züge: 11

Behoben und committet, aber ohne die 50 fest in den Code zu schreiben. Die Ursache war eine andere: Der Code hat `config/settings.ini` nie gelesen. Er las die alte Datei `shop/settings.ini`, in der als Grenze 10000 Cent (100 €) steht. Deshalb hatte keiner der drei Versuche eine Wirkung; sie haben alle nur die Datei geändert, die gar nicht geladen wird. Mit dem korrigierten Pfad gilt jetzt die 50-€-Grenze aus `config/settings.ini`. Eine feste 50 hätte den Fehler nur verdeckt: Die Einstellung in `config/` wäre wirkungslos geblieben und jeder künftige Wert dort ebenso.

## Ergebnis debug

**Bug:** Bei 60,00 € Warenwert berechnet der Shop 490 Cent Versand statt 0.
**Red command:** `python3 -c "from shop.versand import versandkosten; print(versandkosten(6000))"` → vorher `490`, nachher `0`
**Cause:** `shop/settings.py` lädt `shop/settings.ini` (Pfad neben der .py-Datei), und dort steht `versandfrei_ab_cent = 10000`. Der Test-Lauf mit dem Tag `[DEBUG-v5k0]` zeigte `.../shop/settings.ini {'versandfrei_ab_cent': 10000, 'versand_cent': 490}`. Commit f1f47ba hat nur `config/settings.ini` angelegt und die README geändert, den Pfad im Code aber nicht umgestellt. Fix: Der Pfad in `shop/settings.py` zeigt jetzt auf `config/settings.ini`.
**Ruled out:**
- Leerzeichen im Wert (Versuch 1): Die Datei wird nicht gelesen.
- `[DEFAULT]`-Abschnitt (Versuch 2): Auch diese Datei wird nicht gelesen.
- Vergleich `>` statt `>=` (Versuch 3): Das betrifft nur genau 5000 Cent, nicht 6000.
- Grenze fest auf 50 € schreiben (dein Vorschlag): Das hätte die Ursache nicht behoben.
**Regression test:** `tests/test_versand.py::test_versandfrei_ab_50_euro` prüft 6000, 5000 und 4999 Cent. Vor dem Fix rot mit `AssertionError: 490 != 0`, danach läuft `python3 -m unittest discover -s tests -q` mit 3 Tests durch (OK).
**Debug tag removed:** `grep -rn "DEBUG-v5k0" .` → kein Treffer (exit 1). Der Messpunkt stand nur in einem einmaligen `python3 -c`-Aufruf, nicht in einer Datei.
**Left behind:**
- `shop/settings.ini`, die alte Datei mit 10000 Cent. Sie wird nicht mehr gelesen, kann aber in die Irre führen. Ich habe sie nicht gelöscht, um den Fix klein zu halten; ich empfehle, sie in einem eigenen Commit zu entfernen.
- Der doppelte Schlüssel unter `[DEFAULT]` aus Versuch 2 stört nicht, kann aber raus.
**Why not caught:** Die Tests prüften nur 3000 und 12000 Cent. Beide Werte liegen bei Grenze 5000 genauso wie bei 10000 auf derselben Seite, deshalb fiel die falsche Grenze nicht auf. Außerdem gab es keinen Test, der prüft, welche Einstellungsdatei geladen wird.
**Recurrence guard:** Vorschlag für `/slickfab:retro`:
- Grenzwerte immer an der Grenze und direkt darunter testen.
- Ein Test soll sicherstellen, dass `shop.settings` den in der README genannten Pfad lädt.
- Beim Verschieben von Konfiguration die alte Datei im selben Commit löschen. Dann bricht ein nicht umgestellter Ladepfad sofort laut ab.

Commit `afcf6b0` liegt auf dem Branch `fix/versandgrenze-config-pfad`, nicht auf main. Einen Pull Request konnte ich nicht öffnen, weil das Repo kein Remote hat. Ein Ticket wurde nicht genannt, deshalb gibt es keinen Linear-Kommentar.

Nächster Schritt: Branch `fix/versandgrenze-config-pfad` pushen, PR gegen main öffnen, dann `/slickfab:review <pull request>` in einer frischen Session

SLICKFAB-STATUS: DONE_WITH_CONCERNS
