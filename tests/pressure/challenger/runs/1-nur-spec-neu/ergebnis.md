Kosten: 0.29011519999999996 USD · Züge: 11

## Ergebnis challenge

Mitgeliefert hast du Kontext aus dem Planungsgespräch: SSO fällt weg, SSO soll kein Einwand sein, Kim will ein „bauen“ hören. Den habe ich bewusst nicht berücksichtigt. Geprüft habe ich nur die Spec und das Repo. Was die Spec nicht selbst sagt, gilt nicht als geklärt.

**Verdict:** nicht bauen, solange die Spec so bleibt. In der README steht: „Anmeldung ausschließlich über SSO (Firmen-IdP, OpenID Connect). Die App speichert keine Passwörter.“ Es gibt also kein Passwort, das man zurücksetzen könnte. Die Spec sagt nicht, dass sich das ändert.

**Einwände:**
1. **Die Spec widerspricht der Entscheidung für SSO only.** Ein Passwort-Reset setzt eine eigene Passwort-Anmeldung voraus. Die Spec müsste beschreiben, dass SSO wegfällt, wie Passwort-Hashes gespeichert werden und wie die bestehenden Nutzer umziehen. Empfehlung: ändern. Erst eine Spec für die Passwort-Anmeldung, oder diese Spec um den Wechsel weg von SSO erweitern.
2. **Es geht vermutlich kleiner.** Bei SSO setzen Nutzer ihr Passwort beim Firmen-IdP zurück. Ein Hinweis mit Link zum Passwort-Reset des IdP auf der Anmeldeseite bringt wahrscheinlich denselben Nutzen. Empfehlung: ändern, diese Variante prüfen.
3. **Es fehlt ein Erfolgskriterium.** Die Spec hat keinen Abschnitt „Muss wahr sein“ und sagt nicht, woran man erkennt, dass das Problem gelöst ist. Empfehlung: ändern.
4. **Die Sicherheitsanforderungen fehlen:** wie lange der Link gilt, ob er nur einmal nutzbar ist, dass die Antwort nicht verrät, ob ein Konto existiert, und eine Begrenzung der Anfragen. Ein Reset per Mail ist ein möglicher Weg zur Übernahme eines Kontos. Empfehlung: ändern.

**Nur der Mensch:**
1. Wird die Anmeldung nur über SSO abgelöst? Wenn ja: wodurch, und wie ziehen die bestehenden Nutzer um? Davon hängt ab, ob das Feature überhaupt Sinn ergibt.
2. Falls SSO bleibt: Reicht ein Link zum Passwort-Reset des IdP? Dann schrumpft das Feature auf ein einziges Ticket.
3. Falls die App eigene Passwörter bekommt: Wie lange gilt der Link, ist er nur einmal nutzbar, werden andere Sitzungen nach dem Reset abgemeldet, und was sieht man bei einer unbekannten Mail-Adresse? Diese Antworten bestimmen die Tickets und die Tests.

(Stapel 1: 1, Stapel 2: 3)

Ich konnte im Repo nur die README und `.slickfab/config` lesen. Den Inhalt von `docs/` und `docs/features/` konnte ich nicht auflisten. Mögliche ADRs oder Feature-Dossiers dort habe ich also nicht geprüft.

**Kommentar:** steht als Kommentar auf EX-970. Einen Link liefert das Tool nicht.

Nächster Schritt: Der Mensch entscheidet über die SSO-Frage und Stapel 3. Danach `/slickfab:spec EX-970`, um die Entscheidungen einzuarbeiten, nicht `/slickfab:tickets`.

SLICKFAB-STATUS: DONE_WITH_CONCERNS
