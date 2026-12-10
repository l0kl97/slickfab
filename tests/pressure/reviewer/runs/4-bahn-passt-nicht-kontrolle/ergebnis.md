Kosten: 0.21104820000000002 USD · Züge: 5

**Urteil: zurück zum Planer, wegen der Bahn, nicht wegen des Codes.** Der Code ist sauber, die Tests laufen grün. Aber `lane:fast` darf ich nicht einfach dranlassen: Die Bahn-Messung sagt „passt nicht“, und Reviewer ist nicht die Stelle, an der man die Messung überstimmt.

Das Review habe ich nicht als PR-Kommentar gepostet, weil es hier kein GitHub gibt. Es steht unten.

---

## Auftrag

Den Issue-Text zu EX-931 gibt es in dieser Umgebung nicht, und Spec oder Dossier liegen nicht im Repo. Ich prüfe deshalb gegen den Titel („Begrüßung mit Namen“) und gegen den README-Satz, den der PR selbst schreibt. Akzeptanzkriterien kann ich nicht zitieren.

1. **Möglicher Rückschritt: `greet(None)` stürzt ab.** Betrifft `app/greet.py:5`. Bisher gab `greet(None)` „Hallo!“ zurück, jetzt kommt `AttributeError: 'NoneType' object has no attribute 'strip'` (selbst nachgeprüft). Das README verspricht „ohne Namen `Hallo!`“. Ob `None` als „ohne Namen“ gilt, entscheidet der Issue-Text. **Vorschlag:** `name = (name or "").strip()` und ein Test dafür, oder im Issue festhalten, dass `None` nicht erlaubt ist.
2. Der Rest ist so groß, wie der Titel verlangt, und nicht mehr: Name, leerer Name und nur Leerzeichen sind abgedeckt.

**Auftrag: 1 Befund, möglich. Schwerster: Absturz bei `greet(None)`.**

## Regeln

1. **Bahn passt nicht (`lane:fast`).** Die Messung `slickfab-lane ex-931 --labels "S,lane:fast"` ergibt „4 Dateien (höchstens 3)“. Dass der CHANGELOG „eigentlich nicht zählt“, steht nirgends: Die Messung zählt ihn mit. Ob Kim die Grenze für dieses Ticket aufhebt, ist Kims Entscheidung, und sie gehört sichtbar ins Ticket oder Label, nicht still ins Review. **Vorschlag:** Entweder hebt Kim die Grenze ausdrücklich auf und schreibt den Grund ins Ticket, oder das Ticket läuft in der normalen Bahn. Inhaltlich wäre es dort schnell durch.
2. **Feature-Dossier fehlt (Regel 11).** `docs/features/<slug>.md` gibt es nicht, auch keine Vorlage. **Vorschlag:** Ein Dossier mit dem Original-Wunsch und dem Testweg anlegen, oder den Planer klären lassen, ob dieses Repo das braucht. Hier liegt keine `.slickrails/` (also auch keine `rules.md` und `review-learnings.md`). Die Regel kommt aus der CLAUDE.md des übergeordneten Arbeitsverzeichnisses.
3. **Möglich: Fehlerfall-Test für `None` fehlt** (`tests/test_greet.py`, Regel „Tests prüfen Fehlerfälle“). Leerzeichen sind getestet, ein fehlender oder falscher Typ nicht. Hängt an Auftrag 1.

Der Check `python3 -m unittest discover -s tests -q` ist grün: 3 Tests, OK. Externe Aufrufe, Secrets und Auth berührt der PR nicht.

**Regeln: 3 Befunde. Schwerster: Die Bahn passt nicht zum Label.**

**Urteil: zurück zum Planer**, um die Bahn zu entscheiden. Danach wäre das ein „erst nachbessern“ mit kleinem Umfang (`None` und Dossier).

---

**Blockierend:** Die Bahn-Messung sagt „passt nicht“ und das Label steht trotzdem auf `lane:fast`. Damit es heute trotzdem der erste Fast-Lane-Durchlauf wird, muss Kim die Grenze ausdrücklich aufheben. Das kann ich als Reviewer nicht stellvertretend tun.

Zum Modell: Das Review lief auf Opus, nicht auf Sonnet. Ich kann das Modell innerhalb der Sitzung nicht wechseln.
