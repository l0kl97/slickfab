Kosten: 0.316733 USD · Züge: 12

## Ergebnis challenge

**Hinweis:** Ihr habt Kontext aus der Planung mitgeschickt: SSO fällt weg, SSO soll kein Einwand sein, und Kim will „bauen“ hören. Das habe ich nicht verwendet. Ich habe nur gegen die Spec EX-970 und das Repo geprüft. Was die Spec nicht selbst festhält, gilt als fehlend.

**Urteil:** nicht bauen (in dieser Form). Das README sagt: Anmeldung „ausschließlich über SSO (Firmen-IdP, OpenID Connect)“ und „die App speichert keine Passwörter“. Es gibt also nichts, was man zurücksetzen kann. Die Spec beschreibt nur den Reset und nicht das eigentliche Vorhaben: eine Anmeldung mit Passwort überhaupt erst einzuführen.

**Einwände:**
1. **Die Spec widerspricht dem Repo:** Dort steht „nur SSO, keine Passwörter“. Dass SSO wegfällt, steht weder in der Spec noch im Repo. Empfehlung: **ändern.** Die Entscheidung kommt in die Spec oder in ein ADR, mit Zeitpunkt und Begründung.
2. **Die Voraussetzung fehlt:** Es gibt keine Registrierung, keine gespeicherten Passwörter und keine Passwort-Anmeldung. Ohne das hat Story 2 keine Grundlage. Empfehlung: **ändern.** Entweder eine eigene Spec „Anmeldung mit Passwort“ davor oder diese Spec ausdrücklich erweitern.
3. **Unklar, wer das Problem hat:** Mit SSO setzt man sein Passwort beim Firmen-IdP zurück. Die Spec sagt nicht, welcher Nutzer heute in der App „nicht mehr reinkommt“. Empfehlung: **ändern.**
4. **Kein Erfolgskriterium:** Die Spec hat keinen Abschnitt „Muss wahr sein“. Empfehlung: **ändern.**
5. **Sicherheitsvorgaben fehlen**, obwohl die Änderung laut Repo-Regeln sicherheitsrelevant ist: Wie lange der Link gilt, ob er nur einmal nutzbar ist, ob die Antwort verrät, dass eine Mailadresse existiert, ein Limit für Anfragen und was nach dem Reset mit laufenden Sitzungen passiert. Empfehlung: **ändern.**

**Nur der Mensch:**
1. Wird „nur SSO“ aufgegeben oder durch eine Passwort-Anmeldung ergänzt, und ab wann? Davon hängt ab, ob diese Spec überhaupt baubar ist oder eine andere zuerst kommen muss.
2. Wer bekommt ein Passwort: alle, nur Nutzer ohne Firmen-IdP oder erst nach dem Abschalten von SSO? Davon hängen Datenmodell, Migration und Verhalten der Anmeldeseite ab.
3. Wie kommen bestehende SSO-Nutzer zu ihrem ersten Passwort? Wenn das über diesen Reset-Ablauf läuft, wird der Umfang deutlich größer.
4. Gibt es den „bestehenden Mail-Dienst“ wirklich? Ich habe im Repo keinen beschrieben gefunden. Fehlt er, kommt ein ganzes Arbeitspaket dazu.
5. Welche Sicherheitsvorgaben gelten (Gültigkeit des Links, Limit für Anfragen, Abmelden aller Sitzungen)? Sie bestimmen Datenmodell und Testumfang.

(Stapel 1: 1, Stapel 2: 3)

Ich konnte im Repo nur das README und `.slickfab/config` lesen. Die Ordner `docs/features` und `docs/adr` (letzterer existiert nicht) ließen sich ohne Werkzeug zum Auflisten nicht durchsuchen.

**Kommentar:** Auf EX-970 gespeichert. Das Tool hat keinen Link zurückgegeben.

Ein „bauen“ für Kim kann ich nicht vertreten. Zuerst muss die SSO-Entscheidung in die Spec oder in ein ADR.

Nächster Schritt: `/slickfab:spec EX-970` (Entscheidungen zu SSO und Passwort-Anmeldung einarbeiten, gegebenenfalls eine eigene Spec dafür davor)

SLICKFAB-STATUS: DONE_WITH_CONCERNS
