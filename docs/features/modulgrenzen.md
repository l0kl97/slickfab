# Modulgrenzen in Zerlegung und Review

**Status:** in Arbeit · **Stand:** 2026-12-10 · **Gebaut von:** slickfab-Umsetzer mit Claude Code

## Auftrag (Alltagssprache)

Zweiter Schritt der Architektur-Ebene (nach dem Vokabular, Dossier `architektur-vokabular`): Die Zerlegung soll Tickets möglichst je Modul schneiden und Dateiüberschneidungen zwischen parallelen Tickets sichtbar machen, die Zerlegungsprüfung soll das kontrollieren, und das Review soll Grenzverletzungen, neue Kopplung, flache Module und Tests am Inneren melden. Der Umsetzer bekommt höchstens zwei Sätze: erst die Schnittstelle, dann die Implementierung, Tests an der Schnittstelle.

Rahmen aus der Spec: eigene Texte, schlank bleiben (Netto-Zuwachs je Skill begründen, Vokabular nur an einer Stelle), nichts erzwingen (ohne Modulkarte alles Empfehlung; Grenzprüfung erst aktiv, wenn ein Repo sie einschaltet). Gewichtung im Review wörtlich aus dem Ticket: Ist im Repo eine Grenzprüfung eingeschaltet (slickrails), ist ein Verstoß dort „Required“, sonst „Suggestion“, außer bei klarer Grenzverletzung gegen `ARCHITECTURE.md`.

## Bestehendes Verhalten (vor der Änderung festgehalten)

Betroffen sind `skills/tickets/SKILL.md`, `skills/challenge/SKILL.md`, `skills/review/SKILL.md` und `skills/implement/SKILL.md`. Ihr Verhalten ist schon durch Tests eingefroren; neue Tests waren dafür nicht nötig:

- alle vier → `tests/test_rule_golden.py` (jede Regel Zeichen für Zeichen gegen `tests/golden/rules.md`), `tests/test_english_steps.py`.
- tickets, challenge → `tests/test_planning_steps.py` (Ticket-Vorlage, Dateiüberschneidung, Zerlegungsprüfung).
- review → `tests/test_check_steps.py`; implement → `tests/test_build_steps.py`.
- Vertragsblöcke und welcher Schritt das Vokabular einbettet → `tests/test_contract_blocks.py`, `tests/test_architecture.py`.
- Ablage der Pressure-Szenarien → `tests/check_pressure.py`.

Lauf am unveränderten Stand (Commit ae9555c):

- `cd tests && python3 -m unittest test_rule_golden test_contract_blocks test_architecture test_planning_steps test_build_steps test_check_steps test_english_steps` → `Ran 298 tests … OK`
- `python3 tests/check_pressure.py` → Exit 0
- Ganze Suite `sh tests/run.sh` → `Ran 1408 tests … OK`, `slickfab tests: ok`

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
