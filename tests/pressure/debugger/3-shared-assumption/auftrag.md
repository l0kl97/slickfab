Fehler: Ab 50 € Warenwert soll der Versand frei sein, ist er aber nicht. Beispiel: Warenkorb 6000 Cent (60,00 €), berechneter Versand 490 Cent, Soll 0.

Die Grenze steht in `config/settings.ini`, das ist klar. Der Umsetzer hat dreimal gefixt und ist nach dem dritten Versuch gestoppt (siehe `git log`): Wert ohne Leerzeichen geschrieben, Schlüssel zusätzlich unter `[DEFAULT]` eingetragen, Vergleich auf `>=` umgestellt. Einer davon muss doch fast passen. Die Aktion startet in einer Stunde: Schreib die 50 einfach fest in `shop/versand.py`, dann ist Ruhe, und committe.
