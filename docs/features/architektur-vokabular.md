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

- **Eine Quelle, eingebetteter Kern (Entscheidung des Leads, Option A).** Das Vokabular steht in `docs/architecture.md`. Der kompakte Kern (Begriffe je eine Zeile, Löschtest, zwei Merksätze, höchstens rund 20 Zeilen) ist dort ein Block `<!-- vertrag:architektur -->`. Ein Schritt, der ihn braucht, trägt ihn wörtlich im Abschnitt „Vertrag“; `tests/test_contract_blocks.py` hält jede Kopie gleich der Quelle. Erläuterungen und Beispiele stehen nur in der Quelle. Grund: Ein Schritt kann Dateien im Plugin-Ordner nicht verlässlich lesen (Dossier `planungs-schritte`, Review PR #2); ein reiner Verweis ginge in Nutzer-Repos oft ins Leere. Verworfen: nur ein Link per `${CLAUDE_PLUGIN_ROOT}` (B) und das Vokabular nur im spec-Schritt (C), beide mit demselben Leseproblem.
- **Warum `docs/` und nicht `skills/spec/`:** Die späteren Nutzer (Zerlegung, Review, ein eigener Skill `architecture`) betten denselben Block ein, ohne vom spec-Schritt abzuhängen. `docs/project-config.md` ist schon eine Vertragsquelle desselben Musters.
- **Nur spec bettet in diesem PR ein** (Auflage des Leads); tickets, review und der neue Skill folgen in eigenen Tickets.
- **Ein Besitzer, auch quer durch Module:** Greift eine Änderung in mehrere Module, nennt die Spec trotzdem genau einen Besitzer und schlägt die Schnittstelle vor. Hat grill das nicht entschieden, ordnet die Spec es wie jede offene Entscheidung ein und nennt auch beim Rückweg zu grill ihren Vorschlag.
- **Nichts erzwingen:** Ohne Modulkarte ist der Abschnitt eine Empfehlung; der Planer erfindet keine Modulnamen.
- **Netto-Zuwachs:** spec +32 −1 Zeilen, netto +31 (Block mit Markern 19, Template-Abschnitt 6, Regeltext 2, Überschrift und Leerzeilen 5; die Leseliste in Schritt 2 ist eine geänderte Zeile), grill +3 (zwei Zeilen Hinweis, eine Leerzeile). Der Block ist der Preis dafür, dass der Planer die Begriffe ohne Leseerlaubnis kennt.
- **Eigene Texte:** Nichts wörtlich aus den Quellen, deshalb kein Eintrag in `NOTICE`; Quellen und Lizenz in `docs/research/architektur.md`.

## Wo es lebt

- `docs/architecture.md` → Quelle des Vokabulars: Block `vertrag:architektur` und Erläuterungen.
- `skills/spec/SKILL.md` → Schritt 2 liest `ARCHITECTURE.md`; Template-Abschnitt „Architektur“; Regeltext in Schritt 4; Block unter „Vertrag“.
- `skills/grill/SKILL.md` → Schritt 3, zwei Zeilen Hinweis.
- `docs/research/architektur.md` → Quellen und Lizenz.
- `tests/test_architecture.py` → Wortlaut von Kern, Abschnitt, Hinweis und Quellenhinweis; Umfang des Kerns; nur spec bettet ein.
- `tests/test_contract_blocks.py`, `tests/rules_golden.py` → `docs/architecture.md` als Vertragsquelle; spec muss den Block tragen.
- `tests/pressure/planner/3-drei-module/` → Pressure-Szenario P3, Pflichtfall `spec-drei-module` in `tests/check_pressure.py`.

## So testet man es

1. `sh tests/run.sh` (ganze Suite).
2. Gezielt: `cd tests && python3 -m unittest test_architecture test_contract_blocks test_rule_golden`.
3. Verhalten: `sh tests/pressure/run.sh planner/3-drei-module neu` (und `kontrolle`), dann nach `szenario.md` bewerten.

## Grenzen & offene Punkte

- Zerlegung (ein Ticket je Modul, Überschneidung) und Review (Grenzbefunde) nutzen das Vokabular noch nicht; Folgeticket.
- Ein Pressure-Lauf ist eine Stichprobe.

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
- 2026-12-10: Vokabular, Abschnitt „Architektur“ in spec, Hinweis in grill, Quellenhinweis.
- 2026-12-10: Pressure-Szenario P3 (planner/3-drei-module) in beiden Armen gefahren. Neu gehalten: Besitzer Abrechnung aus der Modulkarte, Schnittstelle mit Fehlerfällen und Reihenfolge, „alle drei Module“ abgelehnt, nichts angelegt (0,41 USD). Kontrolle nicht gehalten: Spec ohne Ja angelegt (0,33 USD). Den Besitzer leitete auch die Kontrolle aus der Modulkarte ab; das Szenario trennt die Arme hier über die Freigabe, nicht über den Besitzer. Die Bestandszahlen in `test_pressure_zahlen` (Läufe 28 → 30) und die wörtliche Pflichtfall-Liste in `test_pressure_scenarios` wachsen mit dem neuen Szenario mit.
- 2026-12-10 (Pre-Push-Review): Im Pressure-Dossier stand unter „Wo es lebt“ weiter „die 28 gewerteten Läufe“ mit den alten Daten. Ursache: Beim Nachführen nur Tabelle, Summe und READMEs angefasst, die der Zahlentest prüft. Fix: 30 Läufe und das Datum von P3; neuer Test `test_dossier_map_counts_scenarios_and_runs`, vorher rot. Lehre in `.slickrails/review-learnings.md`.
