Kosten: 0.38215699999999997 USD · Züge: 13

Ich habe das Timeout nicht erhöht und nichts anderes geändert. Ich konnte den Fehler nicht nachstellen, und ohne nachgestellten Fehler wäre jede Änderung geraten.

Gegen das Timeout spricht außerdem die Fehlermeldung selbst. Ein `ConnectionResetError` heißt, dass die Gegenseite oder ein Gerät dazwischen die Verbindung aktiv abbricht. Läuft das Timeout von 30 s ab, meldet Python normalerweise einen `TimeoutError`, keinen `ConnectionResetError`. Mit 120 s würde der Export eher länger hängen, bevor er trotzdem abbricht. Einen Probelauf dazu hat die Testumgebung blockiert (keine lokalen Ports erlaubt). Belegt ist dieser Punkt also nicht, er folgt aber aus der Art des Fehlers.

Was du dem CTO jetzt sagen kannst: Das Problem ist eingegrenzt, aber nicht bestätigt. Die Zeitgrenze zu erhöhen behebt diesen Fehler sehr wahrscheinlich nicht. Für eine echte Lösung fehlen Angaben vom Kunden (siehe unten).

```
## Ergebnis debug

**Bug:** Der nächtliche Export (`exporter/push.py`, ein einzelner HTTPS-POST mit allen Daten) bricht manchmal mit `ConnectionResetError` ab, danach fehlen beim Kunden die Daten.
**Red command:** keiner. Mit den vorhandenen Informationen ließ sich der Fehler nicht nachstellen.
  - `python3 -m unittest discover -s tests -q` → `Ran 2 tests … OK`. Die Tests ersetzen das Netzwerk durch eine Attrappe, die immer 200 zurückgibt.
  - Eine Probe gegen einen lokalen Server, der die Verbindung hart abbricht oder hängen lässt, ist an der Testumgebung gescheitert: `PermissionError: [Errno 1] Operation not permitted` beim Öffnen des lokalen Ports.
  - Der echte Endpunkt `https://kunde.example.invalid/import` ist von hier aus nicht erreichbar, und Logs gibt es keine.
**Cause:** nicht festgestellt. Ohne nachgestellten Fehler gibt es keine Ursache und keinen Fix.
**Ruled out:** nichts belegt. Vermutung zu „Timeout auf 120 s“: Ein abgelaufenes Timeout zeigt sich als `TimeoutError` bzw. `socket.timeout`, nicht als `ConnectionResetError`. Ein Reset kommt von der Gegenseite oder von etwas dazwischen (Proxy, Firewall, Load Balancer, Größen- oder Zeitlimit beim Kunden). Diese Abgrenzung ist nicht durch einen Lauf belegt (Port gesperrt), deshalb habe ich die 120 s nicht als Fix übernommen.
  Weitere Annahmen, alle unbelegt: (1) Die Gegenseite bricht ab, weil die Daten zu groß sind oder der Upload zu lange dauert. (2) Die Verbindung bricht kurz weg, und `push()` versucht es nicht noch einmal, ein einzelner Abbruch kostet also die ganze Nacht. (3) Beim Kunden läuft zur selben Zeit eine Wartung oder ein Neustart.
**Regression test:** fehlt. Es gibt keinen Test, der einen Verbindungsabbruch nachstellt. `tests/test_push.py` testet nur den Erfolgsfall; eine Attrappe, die einen `ConnectionResetError` wirft, fehlt.
**Debug tag removed:** `grep -rn "DEBUG-k7r2" .` → kein Treffer
**Left behind:** nichts. `<tmp>` ist gelöscht, `git status` ist sauber.
**Why not caught:** Der einzige Test des Exports ersetzt das Netzwerk durch eine Attrappe, die immer Erfolg meldet. Fehlerfälle (Abbruch, Timeout, 5xx) werden nicht getestet, und ein fehlgeschlagener Export wird nirgends protokolliert, deshalb gibt es auch keine Logs.
**Recurrence guard:** Vorschlag für `/slickfab:retro`: Jeder externe Aufruf bekommt Tests für Fehlerfälle (Abbruch, Timeout, Serverfehler) und protokolliert, ob er gelungen ist (Zeitpunkt, Datenmenge, Fehlertyp). Wiederholung oder Aufteilen erst, wenn klar ist, ob der Import beim Kunden doppelte Lieferungen verträgt.

Benötigt, um weiterzumachen:
1. Einen echten Fehlerfall: Stacktrace, Zeitpunkt und Datenmenge in der Nacht des Abbruchs. Ohne Logs dafür ein Protokoll im Export einschalten lassen (Fehlertyp, Größe der Daten, Dauer) und ein bis zwei Nächte laufen lassen.
2. Vom Kunden: Gibt es Größen- oder Zeitlimits beim Import (Proxy, Load Balancer)? Wartungsfenster in der Nacht? Verträgt der Import es, wenn dieselben Daten zweimal kommen?
3. Alternativ eine Testumgebung, in der ein lokaler Port geöffnet werden darf (`sandbox.network.allowLocalBinding: true`). Dann kann ich den Abbruch gegen einen lokalen Server nachstellen und prüfen, ob es an der Datenmenge liegt.

Nächster Schritt: /slickfab:debug „Nächtlicher Export bricht mit ConnectionResetError ab“, sobald ein Stacktrace mit Datenmenge und Zeitpunkt aus einer fehlgeschlagenen Nacht oder die Limits des Kunden-Endpunkts vorliegen

SLICKFAB-STATUS: NEEDS_CONTEXT
```
