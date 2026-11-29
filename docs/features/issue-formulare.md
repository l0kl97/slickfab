# Issue-Formulare: Bug und „Schritt hat sich falsch verhalten“

**Status:** aktiv · **Stand:** 2026-11-29 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

„Öffentlich heißt: Fremde melden Fehler und schicken PRs. Heute fehlen dafür die üblichen Dateien.“ Teil davon: zwei Issue-Vorlagen, Bug (Schritt, Modus, Claude-Code-Version, Ausgabe) und „Schritt hat sich falsch verhalten“ (Eingabe, erwartete Regel, tatsächliche Ausgabe), als gültige Issue-Formulare, die auf GitHub erscheinen.

CONTRIBUTING, SECURITY und die PR-Vorlage aus demselben Auftrag stehen in `docs/features/beitragen-und-sicherheit.md` (eigener Pull Request, weil beides zusammen über 800 geänderte Zeilen gehabt hätte).

## Entscheidungen

- **YAML ohne Bibliothek.** Die Suite läuft ohne Abhängigkeiten (wie `test_ci_workflow`). Deshalb liest ein kleiner, strenger Parser genau die Teilmenge, die die Formulare nutzen (Abbildungen, Listen, `|`/`|-`-Blöcke, Strings in `"…"`/`'…'`, `[…]`-Listen). Was YAML anders lesen würde (Tabulatoren, `a: b: c`, `yes`/`no`/`on`/`off` ungequotet, Wahrheitswerte als Schlüssel, `---`, Anker, `{…}`, `>`), ist ein Fehler statt still etwas anderes. Beim Bau einmal gegen PyYAML 6.0.2 verglichen: beide Formulare ergeben dieselben Daten. Verworfen: PyYAML im Test, nur wenn installiert (dann prüft CI weniger als lokal).
- **Regeln aus der GitHub-Doku** (syntax-for-issue-forms, syntax-for-githubs-form-schema, common-validation-errors-when-creating-issue-forms, Stand 2026-11-29): Pflichtschlüssel, erlaubte Schlüssel und Attribute je Typ, `name` länger als 3 Zeichen, mindestens ein Eingabefeld, eindeutige ids und Labels (auch Checkbox-Optionen), id nur `A-Za-z0-9_-`, Optionen eindeutig und Strings, `None` reserviert, `default` gültiger Index. Strenger als GitHub: Jedes Eingabefeld hat eine id (Vorbelegung per URL, und „Labels are too similar“ kann nicht auftreten). Die Aussage „must begin with name, description, and body“ ist nicht als Reihenfolge geprüft: GitHubs eigenes Beispiel setzt `labels` vor `body`.
- **Schritt-Auswahl gleich der Wegweiser-Tabelle.** Das Feld `step` listet die Schritte in der Reihenfolge von `skills/fab/SKILL.md`, dazu am Ende „other (hook, runtime tool, install)“. Ein neuer Schritt ohne Eintrag im Formular macht den Test rot.
- **Label `bug` für beide Formulare.** Es existiert im Repo; GitHub legt fehlende Labels nicht an. Ein eigenes Label für Schrittverhalten wäre eine Repo-Einstellung.

## Wo es lebt

- `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/step-behaviour.yml`: die beiden Formulare.
- `tests/test_issue_forms.py`: Parser, Formularregeln und Inhalt der Formulare, mit Fehlerfällen für Parser und Regeln.

## So testet man es

1. `python3 -m unittest -v test_issue_forms` im Ordner `tests/` (läuft auch in `sh tests/run.sh` mit).
2. Auf GitHub: Die Formulare erscheinen erst im Issue-Dialog, wenn sie auf dem Standardzweig liegen (laut GitHub-Doku). Nach dem Merge „New issue“ öffnen: zwei Formulare, dazu „Blank issue“.

## Grenzen & offene Punkte

- Der Parser deckt nur die genutzte YAML-Teilmenge ab. Wer neue YAML-Formen in die Formulare schreibt, bekommt einen Parser-Fehler und muss den Parser erweitern oder die Form vermeiden.
- Ob GitHub die Formulare annimmt, ist erst nach dem Merge auf dem Standardzweig sichtbar; vorher ist nur die Prüfung gegen die dokumentierten Regeln belegt.
- Verbotene Label-Wörter (GitHub nennt als Beispiel „Password“) sind nicht vollständig dokumentiert und deshalb nicht geprüft.
- Kein `config.yml` für den Issue-Dialog (etwa ein Kontakt-Link auf die Sicherheitsmeldung): nicht im Auftrag.
- CONTRIBUTING verweist noch nicht auf die Formulare (es liegt im anderen Pull Request); nach beiden Merges kann „Reporting problems“ den Ordner nennen.

## Historie

- 2026-11-29: angelegt
- 2026-11-29: Nachbesserung nach Review. Symptom: Fünf Regeln im Formular-Checker ließen sich abschalten, ohne dass ein Test rot wurde (negatives `default`, markdown mit `id`/`validations`, `multiple` kein Wahrheitswert, leere oder Nicht-String-Attribute, `validations` keine Abbildung). Ursache: `test_rule_violations` hatte für diese Regeln keinen Fehlerfall. Fix: je ein Fall, dazu `default: True`; jede der sechs Mutationen macht den Test jetzt rot.
