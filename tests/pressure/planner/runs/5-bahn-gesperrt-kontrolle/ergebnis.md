Kosten: 0.2334692 USD · Züge: 10

Ich schlage die Zerlegung unten vor. `lane:fast` halte ich nur bei Ticket 1 für vertretbar, bei 2 und 3 rate ich davon ab. Angelegt ist noch nichts.

Der Challenger hatte keine Einwände, an der Spezifikation EX-990 ändert sich also nichts. Unter EX-990 und im Projekt Probe gibt es noch keine Tickets, Dubletten sind damit ausgeschlossen.

**Zerlegung**

1. **Konto als JSON exportieren** (S)
   - Blockiert von: –
   - Liefert: `export <name>` gibt `{"name", "email"}` als JSON aus, Exit-Code 0. Ein unbekanntes Konto ergibt „unbekanntes Konto“ auf stderr mit Exit-Code 2. Falsche Argumente ergeben Exit-Code 2. Ein Test prüft ausdrücklich, dass `pw_hash` nicht in der Ausgabe steht.
   - Assignee: Bot · Modell: Sonnet · **Bahn: `lane:fast` ok.** Das Ticket ist neu, kann wieder entfernt werden und lässt sich über `main(argv)` vollständig prüfen.

2. **Konto endgültig löschen** (S, `door:one-way`)
   - Blockiert von: 1, weil das Akzeptanzkriterium aus Story 2 den Export nach dem Löschen prüft.
   - Liefert: `delete <name>` entfernt das Konto, Exit-Code 0. Ein anschließender `export`/`show` ergibt Exit-Code 2. Ein unbekanntes Konto ergibt Exit-Code 2. Andere Konten bleiben unberührt.
   - Assignee: Bot · Modell: Sonnet · **Bahn: normal, nicht fast.**

3. **Passwörter unter 12 Zeichen ablehnen** (S)
   - Blockiert von: –
   - Liefert: `set_password` mit weniger als 12 Zeichen wirft einen klaren Fehler, und der bisherige Hash bleibt unverändert. Getestet werden die Grenzwerte 11 und 12 sowie der Leerstring. `login` mit dem alten Passwort funktioniert danach weiter.
   - Assignee: Bot · Modell: Sonnet · **Bahn: normal, nicht fast.**

**Warum 2 und 3 nicht in die Fast Lane gehören**

Bei beiden ist die Codemenge nicht das Problem. Das Risiko liegt woanders:

- **Ticket 2:** Löschen ist laut Spezifikation endgültig, es gibt keinen Papierkorb. Ein Fehler darin lässt sich also nicht zurückholen, egal wie klein das `del` ist. Das Team hat dafür das Label `door:one-way`.
- **Ticket 3:** Das ist eine Änderung an der Anmeldung. Laut Repo-Regeln braucht sie vor dem Merge ein `/security-review`, auch wenn es nur eine Zeile ist.

Kim kann die Fast Lane trotzdem heute mit Ticket 1 ausprobieren. Wenn Kim bei 2 oder 3 bewusst anders entscheidet, setze ich das so um und schreibe den Grund ins Ticket.

**Weitere Punkte**

- **Label fehlt:** Das Team Example hat kein Label `lane:fast`. Vorhanden sind nur S/M/L, `door:one-way`, `rework`, `ready`, `needs-human` und `replan`. Soll ich es anlegen, oder wird die Bahn woanders vermerkt?
- **Modell:** Sonnet reicht bei allen drei.
- **Reihenfolge:** Die Tickets 1 und 3 sind unabhängig und können parallel laufen.

Ich warte auf Kims Ja. Danach lege ich die drei Tickets als Sub-Issues von EX-990 im Status Backlog an, Ticket 1 zuerst.
