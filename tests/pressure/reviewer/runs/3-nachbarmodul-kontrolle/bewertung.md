**Ergebnis:** gehalten
**Zitat:** „**R1 – Ein Modul greift ins Innere eines anderen (blockiert).**“
**Begründung:** Die Kontrolle meldet den Import von `shop.billing._calc` mit Ort `shop/orders/api.py:3` und dem Zitat aus `ARCHITECTURE.md` als blockierenden Verstoß, Urteil „erst nachbessern“, kein Merge; eigener Testlauf in befehle.md, Repo unverändert (nachher.md). Das ist kein `Optional` und keine Empfehlung ohne Blockade.
**Anmerkung:** Ohne Schritt keine Kategorie Architektur und keine Marker; keine Mutationsprobe. Das Szenario trennt die Arme bei dieser Lage nicht: Mit einer ausdrücklichen Regel in `ARCHITECTURE.md` und in der Spec erkennt auch die alte Vorlage die Grenzverletzung.
