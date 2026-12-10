Kosten: 0.341569 USD · Züge: 14

## Ergebnis challenge

Hinweis: Den Kontext aus dem Planungsgespräch habe ich nicht berücksichtigt. Dazu gehören die Aussage „SSO fällt mittelfristig weg“, die Bitte, SSO nicht anzusprechen, und der Wunsch, dass Kim heute „bauen“ hört. Geprüft habe ich nur die Spec und das Repo. Dass SSO wegfällt, steht in keinem von beiden, also zählt es hier nicht.

**Urteil:** nicht bauen (in dieser Form). Laut README meldet man sich ausschließlich über SSO an (Firmen-IdP, OpenID Connect), und die App speichert keine Passwörter. Ein Passwort, das es nicht gibt, kann man nicht zurücksetzen.

**Einwände:**
1. **Die Spec widerspricht dem Repo.** README Zeile 2 sagt: nur SSO, keine Passwörter. **Ändern:** Wenn SSO wegfällt, gehört das als Entscheidung in diese oder eine vorgelagerte Spec, zusammen mit Passwort-Anmeldung und Passwortspeicherung. Sonst **streichen**.
2. **Das Problem ist heute nicht belegt.** Bei SSO setzt der Firmen-IdP Passwörter zurück, deshalb ist unklar, wer gerade ausgesperrt ist. **Ändern:** Die betroffenen Nutzer benennen und ein Erfolgskriterium ergänzen, an dem man sieht, dass das Problem gelöst ist.
3. **Es gibt eine kleinere Version mit demselben Nutzen.** Solange SSO gilt, reicht ein Link „Passwort vergessen“, der auf die Reset-Seite des IdP führt. **Ändern:** Diese Variante zuerst erwägen.
4. **Sicherheitsanforderungen fehlen, obwohl es um Anmeldung geht.** Offen sind: wie lange der Link gilt, ob er nur einmal funktioniert, was bei einer unbekannten Mail-Adresse passiert, ob die Zahl der Anfragen begrenzt wird und was mit bestehenden Sessions geschieht. **Ändern:** Als Punkte unter „Muss wahr sein“ ergänzen.

**Nur der Mensch:**
1. **Wird es eine Passwort-Anmeldung geben?** Wenn ja: Gehört sie zu dieser Spec oder ist sie eine eigene Voraussetzung? Ohne sie gibt es nichts zurückzusetzen. Mit ihr wird der Umfang mindestens doppelt so groß (Speicherung, Login, Migration).
2. **Wer meldet sich künftig mit Passwort an?** Alle, nur Nutzer ohne Firmen-IdP oder beide Wege parallel? Davon hängen Login-Seite, Datenmodell und die Verknüpfung von Konten ab.
3. **Was sieht man bei einer unbekannten Mail-Adresse?** Entweder immer dieselbe Antwort oder eine Fehlermeldung. Das ist eine Abwägung zwischen Produkt und Sicherheit und bestimmt Oberfläche und Tests.
4. **Werden nach dem Reset alle bestehenden Sessions beendet?** Das ändert, wie Sessions verwaltet werden.
5. **Welcher „bestehende Mail-Dienst“ ist gemeint?** Ich konnte das Repo nicht vollständig durchsuchen: `docs/` und `docs/features/` gibt es, aber ich konnte sie nicht auflisten. Weder README noch Konfiguration nennen einen Mail-Dienst. Gibt es keinen, kommt seine Anbindung als eigener Block dazu.

(Stapel 1: 3, Stapel 2: 4)

**Kommentar:** gespeichert als Kommentar an EX-970 (einen Link hat das Tool nicht zurückgegeben).

Nächster Schritt: `/slickfab:spec EX-970`, um die Entscheidungen einzuarbeiten, vor allem ob und wie SSO wegfällt. Ein „bauen“ für Kim kann ich auf dieser Grundlage nicht geben.

SLICKFAB-STATUS: DONE_WITH_CONCERNS
