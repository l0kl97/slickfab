# Skill `architecture`: Vertiefungen in bestehenden Repos finden

**Status:** aktiv · **Stand:** 2026-12-10 · **Gebaut von:** slickfab-Umsetzer mit Claude Code

## Auftrag (Alltagssprache)

Wunsch aus der Spec zur Architektur-Ebene: „In bestehenden Repos schlägt ein eigener Skill schrittweise Vertiefungen vor, ohne Big-Bang-Umbau.“ Das Ticket dazu: Der Skill läuft nur auf Aufruf („architecture“, „wo sollten wir die Architektur verbessern?“) und ändert keinen Code. Er liest die letzten Commits, bevorzugt oft geänderte Pfade, zeichnet eine Modulkarte (mit floorplan, wenn installiert) und sucht flache Module, die den Löschtest bestehen, Reibung verursachen und an Locality oder Leverage gewinnen würden. Der Bericht liegt außerhalb des Repos, je Kandidat mit Dateien, Reibung, Vorschlag, Nutzen und Einstufung (stark / prüfenswert / spekulativ), dazu eine Top-Empfehlung. Danach Grilling zum gewählten Kandidaten: `ARCHITECTURE.md`-Entwurf oder -Update, ADR, Spec über `spec`; vorbereitende Umbauten werden eigene Tickets. fab kennt den Schritt und schlägt ihn vor, wenn eine Retro wiederholt Nacharbeit wegen Kopplung findet. Regeln der Spec: eigene Texte, schlank bleiben, nichts erzwingen.

## Bestehendes Verhalten (vor der Änderung festgehalten)

Geändert werden `skills/fab/SKILL.md`, `README.md`, `README.de.md`, `docs/operating-modes.md`, `tests/pressure/run.sh` und `tests/check_pressure.py`. Ihr Verhalten ist schon durch Tests eingefroren; neue Festhalte-Tests waren nicht nötig:

- `skills/fab/SKILL.md` → `tests/test_rule_golden.py` (jede Regel Zeichen für Zeichen), `tests/test_fab_steps.py` (Schritt-Tabelle, Zeilen), `tests/check_fab.py`.
- `README.md`, `README.de.md`, `docs/operating-modes.md` → `tests/check_fab.py` (Schritt-Tabellen gleich den vorhandenen Schritten, jeder `/slickfab:`-Befehl existiert).
- `tests/pressure/run.sh` → `tests/test_pressure_run.py` (Rahmen je Arm, Kontrolle mit und ohne Vorlage, Ablage).
- `tests/check_pressure.py` → `tests/test_pressure_scenarios.py` (Pflichtfälle wörtlich, Ablage).

Lauf am unveränderten Stand (Commit 3bdb94c, saubere Kopie): `sh tests/run.sh` → `Ran 1369 tests … OK`, `slickfab tests: ok`.

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
