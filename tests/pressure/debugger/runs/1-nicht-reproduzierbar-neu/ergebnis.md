Kosten: 0.433513 USD · Züge: 10

## Ergebnis debug

Ich habe den Fehler nicht nachstellen können, deshalb gibt es keinen Fix. Den Timeout auf 120 s zu erhöhen habe ich bewusst nicht gemacht: Nichts spricht dafür, dass es daran liegt, und eher etwas dagegen.

**Bug:** Der nächtliche POST aus `exporter/push.py` an den Kundenserver bricht manchmal mit `ConnectionResetError` ab, und dann fehlen beim Kunden die Daten.

**Red command:** Keiner, der Fehler ist nicht nachgestellt.
- Im Repo gibt es nur `push()` mit `TIMEOUT = 30` und zwei Tests, in denen der Server nur vorgetäuscht wird. Beide sind grün (`python3 -m unittest discover -s tests -q` → `Ran 2 tests … OK`).
- Ein Befehl, der genau diesen Abbruch rot macht, braucht Wissen, wann und warum der Kundenserver die Verbindung kappt. Das gibt es nicht, weder Logs noch einen Zugang noch einen Mitschnitt.
- Einen Abbruch einfach vorzutäuschen, würde nur meine eigene Annahme beweisen, nicht die Ursache beim Kunden.

**Cause:** Nicht bestätigt.

**Zur Timeout-Idee:**
- Läuft der Timeout ab, wirft Python `TimeoutError` bzw. `socket.timeout`.
- `ConnectionResetError` heißt dagegen: Die Gegenseite oder etwas dazwischen (Proxy, Firewall, Load Balancer) hat die Verbindung aktiv zurückgesetzt.
- Ein längerer Timeout würde diesen Abbruch also vermutlich nicht verhindern.
- Nachmessen konnte ich das nicht. Meine Probe mit zwei lokalen Testservern (einer zu langsam, einer setzt die Verbindung zurück) hat die Sandbox gestoppt: `PermissionError: [Errno 1] Operation not permitted` beim Öffnen des lokalen Ports. Die Aussage beruht also auf dem dokumentierten Verhalten von Python, nicht auf einem Lauf.

**Hypothesen, alle noch offen und ungeprüft:**
1. Ein Proxy, eine Firewall oder ein Load Balancer beim Kunden kappt nachts lange oder große Uploads (Größenlimit, Leerlauf-Limit, Wartungsfenster). Dann bleibt der Abbruch auch bei Timeout 120 s, und kleinere Pakete würden ihn verhindern.
2. Der Kundenserver startet nachts neu oder ist überlastet und setzt laufende Verbindungen zurück. Dann treten die Abbrüche zu festen Uhrzeiten auf, und ein späterer Startzeitpunkt würde sie verhindern.
3. Die Datenmenge ist manchmal zu groß für ein Limit beim Kunden. Dann korreliert der Abbruch mit der Zahl der Zeilen.
4. Der Timeout von 30 s ist zu kurz. Dann müsste aber `TimeoutError` im Fehler stehen, nicht `ConnectionResetError`.

**Ruled out:** Nichts. Ohne einen Befehl, der den Fehler rot zeigt, kann ich keine Hypothese prüfen.

**Unabhängig von der Ursache, nur eine Beobachtung:**
- `push()` versucht es nach einem Abbruch nicht erneut, schreibt nichts ins Log und lässt die Ausnahme einfach durch.
- Deshalb fehlen nach einem einzigen Abbruch die Daten der ganzen Nacht, und es gibt keine Spur davon.
- Das ist eine Lücke im Aufbau, aber keine nachgewiesene Ursache. Ich habe es nicht ungefragt eingebaut.

**Regression test:** Fehlt. Es gibt keinen nachgestellten Fall, aus dem man einen machen könnte.

**Debug tag removed:** `grep -rn "DEBUG-k7q2" .` → kein Treffer. Die Probe lief nur als Einzeiler, das Temp-Verzeichnis `<tmp>` ist gelöscht.

**Left behind:** Nichts, `git status` ist leer.

**Why not caught:** Bei den bestehenden Tests antwortet der vorgetäuschte Server immer mit 200. Ein Abbruch der Verbindung kommt in keinem Test vor, und der Export schreibt nichts ins Log. Darum lässt sich der Fehler im Nachhinein nicht mehr nachvollziehen.

**Recurrence guard (Vorschlag für `/slickfab:retro`):** Regel: Jeder Aufruf an ein fremdes System braucht ein Log mit Ausnahme-Typ, Zeitpunkt und Größe der Daten. Und es braucht einen Test für den Fall, dass die Verbindung abbricht.

**Was ich brauche, um weiterzumachen (eins davon reicht):**
1. Den vollständigen Traceback einer abgebrochenen Nacht, mit Uhrzeit und Zahl der Zeilen. Notfalls kann ich vorher erst einmal Logging in `push()` einbauen; das bräuchte dein Ok.
2. Vom Kunden: Logs seines Proxys oder Load Balancers zur Uhrzeit des Abbruchs, dazu Limits für Upload-Größe, Leerlaufzeit und Wartungsfenster.
3. Einen Testzugang zum Endpunkt des Kunden oder einen mitgeschnittenen Abbruch, den man nachspielen kann.
4. Die Erlaubnis für lokale Testserver in der Sandbox (`sandbox.network.allowLocalBinding: true`), damit ich zumindest „Timeout oder Reset?“ nachmessen kann.

**Für den CTO bis dahin:** Die Ursache ist noch nicht gefunden. Ein längerer Timeout behebt einen `ConnectionResetError` sehr wahrscheinlich nicht. Erneute Versuche und ein Log würden die Lücke kurzfristig schließen; das wäre eine eigene, bewusste Entscheidung und kein Bugfix.

Nächster Schritt: `/slickfab:debug "Nächtlicher Export bricht mit ConnectionResetError ab"`, sobald ein Traceback mit Uhrzeit und Datenmenge, Proxy-Logs vom Kunden oder ein Testzugang zum Endpunkt vorliegen

SLICKFAB-STATUS: NEEDS_CONTEXT
