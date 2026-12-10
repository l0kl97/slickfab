# Prüfrollen: Rückweg nach einem Wächter-Block

**Status:** aktiv · **Stand:** 2026-12-10 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Ein Reviewer konnte in einem Repo mit slickrails-Wächter zweimal keinen Review-Worktree anlegen. Er hatte vor den Befehl mit dem Hooks-Override ein `cd "<pfad>" &&` gehängt; der Wächter lässt nur die nackte Form durch. Beim zweiten Mal gab er nach dem Block auf. Die Regel stand schon in den Skills, es fehlten ein Beispiel für das Geblockte und ein Rückweg. Zwei weitere Fälle kamen dazu: Die Rollen können ihr Verdict nicht per `hc send` melden (der Wächter sperrt es), und sie dürfen Prüfbefehle wie `lint-imports` in einem Review-Worktree nicht ausführen, sodass das Review mit BLOCKED endet, obwohl kein Required offen ist. Der Wächter selbst bleibt unverändert: kein Bypass, keine neue Ausnahme.

## Entscheidungen

- **Beispiel plus ein Versuch mit der nackten Form** in `skills/review/SKILL.md` und `skills/verify/SKILL.md`, im bestehenden Absatz zum Hooks-Override. Der Skill sagt, warum `cd "<repo>" && git -c … …` scheitert (`cd` ist kein git-Befehl mit Override, Pfade mit Leerzeichen passen nie in die nackte Form) und dass die Rolle nach einem Block einmal die nackte Form aus dem Repo-Root versucht, bevor sie aufgibt.
- **Verdict zusätzlich in eine Datei, kein Wächter-Weg** (Entscheidung des Leads). Ort: außerhalb des Repos, damit die Datei nie im Diff landet; der Pfad aus dem Auftrag, sonst `slickfab-review-<PR>-<Head-SHA>.md` bzw. `slickfab-verify-<Spec>-<Commit-SHA>.md` im eigenen Temp-Ordner der Rolle. PR-Nummer und SHA im Namen machen den Pfad reproduzierbar: Der Auftraggeber findet die Datei, ohne dass die Rolle ihn anfunken muss, und ein zweiter Lauf überschreibt keinen anderen. Der Bericht nennt den Pfad in der Zeile `Verdict file: <Pfad>` über dem Marker; lässt sich die Datei nicht schreiben, steht das dort. Die Datei ersetzt nie den Bericht.
- **Gesperrte Prüfbefehle, kein Wächter-Weg** (Entscheidung des Leads). Der Bericht nennt den genauen Befehl und das Verzeichnis; der Auftraggeber führt ihn aus und reicht das Ergebnis nach. Ein nachgereichtes Ergebnis zählt als Beleg, wenn es Befehl, Head-SHA (bei Verify: Commit) und Ausgabe nennt. Review: Nur eine fehlende Mutationsprobe endet mit BLOCKED (das ist die bestehende Regel, die Probe ist Pflicht für MERGE); jeder andere gesperrte Befehl (etwa Lint) kommt unter „Nicht beurteilt“. Verify: Die Aussage, die der Befehl belegen würde, ist `unclear`, der Befehl steht unter „Human checks“.
- **Kurz gehalten:** Netto 12 Zeilen in den beiden Skills; was der Wächter schon sagt, steht nicht noch einmal da.

## Wo es lebt

- `skills/review/SKILL.md`: Beispiel und Retry im Ablauf-Schritt „Worktree“, Absatz zu gesperrten Prüfbefehlen nach „Probe cannot run“, Verdict-Datei vor dem PR-Kommentar.
- `skills/verify/SKILL.md`: dasselbe Beispiel und derselbe Retry, Verdict-Datei und gesperrte Prüfbefehle vor dem PR-Kommentar.
- `tests/test_check_steps.py` (`GuardBlockRecoveryTest`) und `tests/golden/rules.md`: Wortlaut.

## So testet man es

1. `cd tests && python3 -m unittest test_check_steps.GuardBlockRecoveryTest`
2. Ganze Suite: `sh tests/run.sh`
3. Rot-Beleg: Skill-Änderung zurücknehmen, dann schlägt die Testklasse fehl (6 Fehler).

## Grenzen & offene Punkte

- Der Wächter erlaubt Schreiben nur im Worktree der Rolle. Ob eine Rolle die Verdict-Datei in ihrem Temp-Ordner überhaupt schreiben darf, hängt vom Wächter und der Sitzung ab; darum der Satz „sagt es im Bericht“. Eine Lockerung gibt es bewusst nicht.
- Auslegung von „BLOCKED nur, wenn ohne die Probe ein Required offen bliebe“: Die Mutationsprobe ist Pflicht für MERGE, also zählt ihr Fehlen als offenes Required; das entspricht der bisherigen Regel. Andere gesperrte Befehle führen nicht zu BLOCKED.

## Historie

- 2026-12-10: angelegt
