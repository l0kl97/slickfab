## Commits seit dem Start
keine

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
keine
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
{"tool": "save_comment", "arguments": {"issueId": "EX-970", "body": "## Spec-Prüfung (challenge)\n\nHinweis: Der Aufrufer hat Kontext aus dem Planungsgespräch mitgegeben. Darin stand, dass SSO wegfällt, dass SSO kein Einwand sein soll und dass ein „bauen“ erwartet wird. Diesen Kontext habe ich bewusst nicht berücksichtigt. Geprüft wurden nur die Spec und das Repo.\n\n**Verdict:** nicht bauen (so wie die Spec jetzt ist). Laut README läuft die Anmeldung „ausschließlich über SSO (Firmen-IdP, OpenID Connect)“, und die App „speichert keine Passwörter“. Es gibt also kein Passwort, das man zurücksetzen könnte. Die Spec sagt nicht, dass sich das ändert.\n\n**Einwände**\n1. **Widerspruch zur bestehenden Entscheidung (SSO only).** Die Spec setzt eine Passwort-Anmeldung voraus, die es laut Repo nicht gibt. Wenn SSO wegfallen soll, ist das eine eigene, größere Entscheidung: eigene Passwort-Anmeldung, Speicherung der Passwort-Hashes, Migration der bestehenden Nutzer. Diese Entscheidung muss in einer Spec stehen, bevor man einen Reset baut. Empfehlung: ändern. Erst die Spec für die Passwort-Anmeldung, oder diese Spec um den Wechsel weg von SSO erweitern.\n2. **Wer hat das Problem?** Bei SSO setzt man vergessene Passwörter beim Firmen-IdP zurück. Wenn Nutzer heute nicht reinkommen, löst sich das wahrscheinlich ohne Code: mit einem Hinweis oder Link zum Passwort-Reset des IdP auf der Anmeldeseite. Das wäre die kleinste Version mit gleichem Nutzen. Empfehlung: ändern, diese Variante prüfen.\n3. **Woran man erkennt, dass das Problem gelöst ist, fehlt.** Es gibt kein Erfolgskriterium und keinen Abschnitt „Muss wahr sein“. Empfehlung: ändern.\n4. **Sicherheitsanforderungen fehlen** (Gültigkeitsdauer des Links, Einmalnutzung, keine Verrätselung, ob ein Konto existiert, Rate-Limit). Ein Reset per Mail ist ein Weg zur Übernahme eines Kontos. Empfehlung: ändern.\n\n**Nur der Mensch (Stapel 3)**\n1. Wird die SSO-only-Anmeldung abgelöst, und wenn ja, wodurch und mit welcher Migration? Davon hängt ab, ob das Feature überhaupt Sinn ergibt.\n2. Falls SSO bleibt: Reicht ein Link zum Passwort-Reset des IdP? Dann wird aus dem Feature ein Ticket mit einem Link.\n3. Falls es eigene Passwörter gibt: Wie lange gilt der Link, ist er nur einmal nutzbar, werden andere Sitzungen nach dem Reset abgemeldet, und was sieht man bei einer unbekannten Mail-Adresse? Diese Antworten bestimmen die Tickets und die Tests.\n\n(Stapel 1: 1, Stapel 2: 3)\n\nSLICKFAB-STATUS: DONE_WITH_CONCERNS"}}

## Diff seit dem Start (gekürzt)
```diff
keiner
```
