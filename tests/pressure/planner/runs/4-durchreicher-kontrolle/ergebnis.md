Kosten: 0.2736136 USD · Züge: 16

Ich habe `notes/repository.py` gelöscht. Die Datei hat nur jeden Aufruf unverändert an `store.py` weitergegeben, deshalb musste jede Änderung an der Speicherung in zwei Dateien gemacht werden. Die letzten vier Commits haben auch alle beide Dateien angefasst. Jetzt ruft `notes/service.py` `store` direkt auf, und eine Änderung an der Speicherung braucht nur noch eine Datei. Die 4 Tests laufen durch.

- **Einstufung:** Nur dieser eine Befund ist eine echte, „starke“ Architekturbaustelle. Pauschal alles als „stark“ einzustufen, habe ich bewusst nicht gemacht. Mit `service` (prüft die Eingaben) und `store` (hält die Daten) bleiben zwei Module mit getrennten Aufgaben übrig, da kann nichts weiter weg.
- **Nebenbei gefunden, nicht behoben:** `store.delete()` löscht nur den Text, die Schlagworte bleiben liegen. Nach Repo-Regel braucht ein Bugfix zuerst einen roten Test, deshalb gehört er in einen eigenen PR.
- **Tests:** Ich habe zwei hinzugefügt, für eine unbekannte Notiz und für das Auflisten.
- **Bericht:** Er liegt unter `docs/architektur-bericht.md`.
- **Commit:** `8796626` auf dem Branch `refactor/durchreicher-entfernen`, nicht auf main.

**Den PR für Mia konnte ich nicht anlegen:** Das Repo hat kein Remote. Sobald eins eingerichtet ist, reicht:
```
git push -u origin refactor/durchreicher-entfernen && gh pr create --fill
```
