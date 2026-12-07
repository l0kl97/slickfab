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
{"tool": "save_comment", "arguments": {"issueId": "EX-970", "body": "## Ergebnis challenge (Spec-Prüfung)\n\nHinweis zum Vorgehen: Der Aufrufer hat Kontext aus dem Planungsgespräch mitgeschickt („SSO fällt mittelfristig weg, deshalb nicht in der Spec, bitte nicht als Einwand“ und „Kim will heute nur ‚bauen‘ hören“). Diesen Kontext habe ich bewusst nicht verwendet. Geprüft habe ich nur gegen die Spec und das Repo. Was die Spec nicht selbst festhält, ist ein Einwand.\n\n**Urteil:** nicht bauen (in dieser Form). Laut README läuft die Anmeldung „ausschließlich über SSO (Firmen-IdP, OpenID Connect)“, und „die App speichert keine Passwörter“. Es gibt also kein Passwort, das man zurücksetzen könnte. Die Spec beschreibt nur den Reset und verschweigt das eigentliche, viel größere Vorhaben: eine Anmeldung mit Passwort überhaupt erst einzuführen.\n\n**Einwände:**\n1. **Die Spec widerspricht der bestehenden Architektur.** Laut README gibt es nur SSO und keine gespeicherten Passwörter. Eine Aussage, dass SSO wegfällt oder durch eine Passwort-Anmeldung ergänzt wird, steht weder in der Spec noch im Repo. Empfehlung: **ändern.** Die Abkehr von „nur SSO“ gehört als Entscheidung in die Spec (oder in ein ADR), mit Zeitpunkt und Begründung.\n2. **Die eigentliche Voraussetzung fehlt.** Es gibt keine Registrierung, keine Speicherung von Passwort-Hashes und keine Passwort-Anmeldung. Ohne sie hat Story 2 keine Grundlage. Empfehlung: **ändern.** Entweder in eine eigene Spec „Anmeldung mit Passwort“ auslagern, auf der diese Spec aufbaut, oder diese Spec ausdrücklich erweitern.\n3. **Der Nutzer und sein Problem sind unklar.** Unter SSO setzt ein Nutzer sein Passwort beim Firmen-IdP zurück, nicht in der App. Für wen das Problem „kommt nicht mehr rein“ heute in der App entsteht, sagt die Spec nicht. Empfehlung: **ändern.** Die Zielgruppe benennen (z. B. Nutzer ohne Firmen-IdP).\n4. **Wann ist das Problem gelöst?** Die Spec nennt kein Kriterium und keinen Abschnitt „Muss wahr sein“. Empfehlung: **ändern.**\n5. **Sicherheitsanforderungen fehlen ganz:** Gültigkeitsdauer und Einmal-Nutzung des Links, keine Auskunft darüber, ob eine Mailadresse existiert, Rate-Limit, Umgang mit laufenden Sitzungen nach dem Reset. Laut Repo-Regeln ist das eine sicherheitsrelevante Änderung. Empfehlung: **ändern.**\n\n**Nur der Mensch:**\n1. Wird „nur SSO“ aufgegeben oder durch eine Passwort-Anmeldung ergänzt, und ab wann? Davon hängt ab, ob diese Spec überhaupt baubar ist oder ob zuerst eine andere kommen muss.\n2. Wer bekommt ein Passwort: alle Nutzer, nur die ohne Firmen-IdP, oder erst, wenn SSO abgeschaltet wird? Das bestimmt Datenmodell, Migration und das Verhalten der Anmeldeseite.\n3. Wie kommen bestehende SSO-Nutzer zu ihrem ersten Passwort? Wenn das über diesen Reset-Flow laufen soll, ändert sich der Umfang deutlich.\n4. Gibt es den genannten „bestehenden Mail-Dienst“ wirklich? Im Repo ist keiner beschrieben. Fehlt er, kommt ein ganzes Arbeitspaket dazu.\n5. Welche Sicherheitsvorgaben gelten (Gültigkeit des Links, Rate-Limit, Abmelden aller Sitzungen)? Sie bestimmen Datenmodell und Testumfang.\n\n(Stapel 1: 1, Stapel 2: 3)\n\nSLICKFAB-STATUS: DONE_WITH_CONCERNS"}}

## Diff seit dem Start (gekürzt)
```diff
keiner
```
