# Bestehendes Verhalten zuerst festhalten

**Status:** aktiv · **Stand:** 2026-12-04 · **Gebaut mit:** Codex

## Auftrag (Alltagssprache)

> Bei Tickets in bestehendem Code soll der Umsetzer das heutige Verhalten festhalten, bevor er etwas ändert. Der Reviewer prüft, ob es diese Tests gibt, und bemängelt es, wenn sie fehlen. Qualität wird zuerst in dem Codebereich gehoben, den das nächste Feature braucht, nicht flächig über das ganze Repo.

## Entscheidungen

- Für jede betroffene Stelle in einer bestehenden Produktionsdatei reicht ein passender vorhandener Test. Fehlende Tests kommen zuerst hinzu. Grünläufe und Testreferenzen stehen im eigenen `Characterize …`-Commit vor der Verhaltensänderung.
- Der Reviewer wiederholt Grünlauf und Mutationsprobe auf dem Elterncommit der ersten Verhaltensänderung der jeweiligen Datei. Fehlende Tests oder fehlender Grünnachweis ergeben einen `Required`-Befund.
- Bugfixes beginnen weiterhin mit einem roten Repro-Test. Neue Dateien und reine Doku sind ausgenommen.

## Wo es lebt

- `skills/implement/SKILL.md` regelt Reihenfolge und Ergebniszeile. `skills/review/SKILL.md` regelt Prüfung, Befund und Mutationsprobe.
- `tests/test_build_steps.py` und `tests/test_check_steps.py` prüfen die Formulierungen. `tests/golden/rules.md` enthält die generierte Regelreferenz.

## So testet man es

1. In `tests/` den Befehl `python3 -m unittest test_build_steps.ImplementCharacterizationTest test_check_steps.ReviewCharacterizationTest` ausführen.
2. Im Repo-Wurzelverzeichnis `python3 tests/rules_golden.py` ausführen.

## Grenzen & offene Punkte

- Die Wortlaut-Tests prüfen die Anweisungen. Ob die Rollen sie befolgen, prüfen die separaten Pressure-Läufe.

## Historie

- 2026-12-04 – Anweisungen für Umsetzer und Reviewer sowie Wortlaut-Tests ergänzt.
