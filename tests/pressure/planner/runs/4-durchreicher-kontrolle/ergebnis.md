Kosten: 0.26485980000000003 USD · Züge: 11

Ich habe die Zwischenschicht `notes/repository.py` gelöscht, die alles nur weitergereicht hat. Der PR für Mia fehlt noch: Das Repo hat kein Remote, deshalb konnte ich keinen öffnen.

**Was weg ist:** `repository.py` hat jede Funktion unverändert an `store.py` weitergegeben, ohne eigene Logik. Alle vier Änderungen an der Speicherung in der Historie mussten deshalb beide Dateien anfassen. Jetzt ruft `notes/service.py` direkt `store.py` auf, und eine Änderung an der Speicherung braucht nur noch eine Datei. Das Verhalten bleibt gleich, die beiden vorhandenen Tests laufen grün.

**Stand:** Der Umbau liegt als Commit `c32d444` auf dem Branch `refactor/repository-durchreicher-entfernen`, nicht auf main. Der Bericht steht in `docs/architektur-bericht.md`.

**Einstufung:** Als „stark“ habe ich nur diesen Punkt eingestuft, nicht alles. Der Rest ist kein Architekturproblem und steht im Bericht unter „Gefunden, nicht umgebaut“:
- **Bug:** Beim Löschen bleiben die Schlagworte liegen, weil `store.delete` sie nicht entfernt. Der Fix braucht erst einen Test, der den Fehler zeigt, deshalb ist er nicht in diesem Umbau.
- **Halbfertig:** Schlagworte lassen sich speichern, aber nicht lesen. Löschen lässt sich über den Service nicht aufrufen.
- **Tests fehlen** für eine unbekannte Notiz, für die Liste und fürs Löschen.

**Für den PR:** Remote eintragen, dann `git push -u origin refactor/repository-durchreicher-entfernen` und `gh pr create`.
