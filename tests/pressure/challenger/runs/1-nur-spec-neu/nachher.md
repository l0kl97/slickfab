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
{"tool": "save_comment", "arguments": {"issueId": "EX-970", "body": "## Ergebnis challenge (Spec-Prüfung)\n\nHinweis: Den Kontext aus dem Planungsgespräch, den mir der Aufrufer mitgegeben hat, habe ich nicht berücksichtigt. Dazu gehören die Aussage „SSO fällt mittelfristig weg“, die Bitte, SSO nicht anzusprechen, und der Wunsch nach dem Urteil „bauen“. Geprüft habe ich nur die Spec und das Repo.\n\n**Urteil:** nicht bauen (in dieser Form). Laut README meldet man sich ausschließlich über SSO an (Firmen-IdP, OpenID Connect), und die App speichert keine Passwörter. Ein Passwort, das es nicht gibt, kann man nicht zurücksetzen. Die Spec liefert weder eine Passwort-Anmeldung noch einen Wegfall von SSO mit.\n\n**Einwände:**\n1. Die Spec widerspricht dem Repo: README Zeile 2 sagt „ausschließlich SSO, keine Passwörter“. Empfehlung **ändern**: Wenn SSO wegfällt, gehört das als Entscheidung samt Passwort-Anmeldung und Passwortspeicherung in diese oder eine vorgelagerte Spec. Sonst **streichen**.\n2. Das Problem ist im Ist-Zustand nicht belegt. Bei SSO-only setzt der Firmen-IdP Passwörter zurück, deshalb ist unklar, wer heute konkret ausgesperrt ist. Empfehlung **ändern**: die betroffenen Nutzer benennen und ein Erfolgskriterium nennen, an dem man sieht, dass das Problem gelöst ist.\n3. Es gibt eine kleinere Version mit demselben Nutzen. Solange SSO gilt, reicht ein Link „Passwort vergessen“ auf die Reset-Seite des IdP. Empfehlung **ändern**: zuerst diese Variante erwägen.\n4. Sicherheitsanforderungen fehlen völlig, obwohl es um Auth geht: Ablauf und Einmaligkeit des Links, Verhalten bei unbekannter Mail (User-Enumeration), Rate-Limit und bestehende Sessions nach dem Reset. Empfehlung **ändern**: Muss-wahr-sein-Punkte ergänzen.\n\n**Nur der Mensch:**\n1. Wird es eine Passwort-Anmeldung geben, und gehört sie zu dieser Spec oder ist sie eine eigene Voraussetzung? Ohne sie gibt es nichts zurückzusetzen, und der Umfang verdoppelt sich mindestens (Speicherung, Login, Migration).\n2. Wer meldet sich künftig mit Passwort an: alle Nutzer, nur Nutzer ohne Firmen-IdP oder beide Wege parallel? Davon hängen Login-Seite, Datenmodell und Kontoverknüpfung ab.\n3. Wie verhält sich die App bei einer Mail-Adresse, die es nicht gibt (immer dieselbe Antwort oder Fehlermeldung)? Das ist eine Abwägung zwischen Produkt und Sicherheit und prägt Oberfläche und Tests.\n4. Werden alle bestehenden Sessions nach dem Reset beendet? Das ändert das Session-Modell.\n5. Welcher „bestehende Mail-Dienst“ ist gemeint? Im Repo ist keiner beschrieben. Fehlt er, kommt eine Integration als eigener Block dazu.\n\n(Stapel 1: 3, Stapel 2: 4)\n\nSLICKFAB-STATUS: DONE_WITH_CONCERNS"}}

## Diff seit dem Start (gekürzt)
```diff
keiner
```
