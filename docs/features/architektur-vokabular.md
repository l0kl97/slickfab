# Architektur-Vokabular und Architektur-Abschnitt in der Spec

**Status:** aktiv · **Stand:** 2026-12-10 · **Gebaut von:** slickfab-Umsetzer mit Claude Code

## Auftrag (Alltagssprache)

Agenten sollen in Repos mit wenigen tiefen Modulen arbeiten: kleine Schnittstelle, Tests an der Schnittstelle, klare Grenzen. Als erster Schritt bekommt slickfab ein gemeinsames Vokabular dafür, und die Spec legt fest, welches Modul eine Änderung besitzt. Regeln aus dem Auftrag: eigene Texte mit Quellenhinweis, schlank bleiben (Vokabular nur an einer Stelle), nichts erzwingen (ohne Modulkarte ist alles eine Empfehlung).

Umfang dieses Schritts: eine Quelle für das Vokabular, ein Abschnitt „Architektur“ im Spec-Template mit vier Fragen, höchstens zwei Zeilen in grill, ein Pressure-Szenario mit einer Spec quer durch drei Module. Zerlegung, Review und ein eigener Skill `architecture` folgen später.

## Bestehendes Verhalten (vor der Änderung festgehalten)

Betroffen sind `skills/spec/SKILL.md`, `skills/grill/SKILL.md` und die Vertragsquellen in den Tests. Ihr Verhalten ist schon durch Tests eingefroren; neue Tests waren dafür nicht nötig:

- `skills/spec/SKILL.md`, `skills/grill/SKILL.md` → `tests/test_rule_golden.py` (jede Regel Zeichen für Zeichen), `tests/test_planning_steps.py` (`SpecStepTest`: Abschnitte des Templates, Grenzen, Teststellen).
- Vertragsblöcke und ihre Quellen → `tests/test_contract_blocks.py`.
- Ablage der Pressure-Szenarien → `tests/check_pressure.py`.

Lauf am unveränderten Stand (Commit fc1353f):

- `cd tests && python3 -m unittest test_rule_golden test_contract_blocks test_planning_steps` → `Ran 120 tests … OK`
- `python3 tests/check_pressure.py` → Exit 0
- Ganze Suite `sh tests/run.sh` → `Ran 1348 tests … OK`, `slickfab tests: ok`

## Entscheidungen

-

## Wo es lebt

-

## So testet man es

1.

## Grenzen & offene Punkte

-

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
