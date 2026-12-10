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

## Entscheidungen

- **Hauptsitzung statt Planer-Hülle (Entscheidung A des Leads am Ticket).** „Planer-Kontext, Opus“ heißt: Der Skill läuft im Planungsgespräch wie `grill` und `spec`, mit `model: opus` im Frontmatter; das passt zur Modelltabelle (Planer immer Opus), dort keine Änderung. `agents/planner.md` bleibt unverändert: Der Planer hat kein Bash und kein Write, der Skill braucht `git log` und den Bericht im Temp-Ordner und endet in einem Grilling mit dem Menschen. B (Schritt in die Planer-Hülle) hätte einen Wächter gelockert.
- **Nur auf Aufruf:** `disable-model-invocation: true`; die Beschreibung nennt nur die Auslöser.
- **Vokabular eingebettet, nicht kopiert:** Der Skill trägt den Block `vertrag:architektur` wörtlich; `tests/test_contract_blocks.py` hält ihn gleich der Quelle `docs/architecture.md`.
- **Einstufungswerte deutsch in `Code`, mit englischer Erklärung** (wie die verify-Status in fab): `stark` (strong), `prüfenswert` (worth checking), `spekulativ` (speculative). Die Werte kommen aus dem Ticket; die Schritte sind englisch.
- **fab:** eine Zeile in der Schritt-Tabelle und ein Satz nach der Entscheidungstabelle statt einer neuen Tabellenzeile, damit die Zeilennummern, auf die sich fab und die Tests beziehen, gleich bleiben. Der Auslöser ist ein `Ergebnis retro` im Gespräch, weil retro nichts in den Tracker schreibt.
- **Bericht im Temp-Ordner** `<temp>/slickfab-architecture-<repo>-<date>.md`, geschrieben mit dem Write-Werkzeug: außerhalb des Repos, wie im Ticket verlangt. Kein `${TMPDIR:-/tmp}` in Bash, weil Claude Code solche Befehle vor dem Lauf nicht prüfen kann und nachfragt.
- **Pressure-Szenario unter `planner/`** (Planer-Kontext), mit einer Datei `schritt`, die den Runner auf „Schritt ohne Rolle“ umstellt: Arm `neu` startet das Plugin ohne `--agent` und mit `/slickfab:architecture` vor dem Auftrag, Kontrolle ohne Anleitung (die alte Planer-Vorlage gehört nicht zu diesem Schritt). Beide Arme bekommen `--add-dir` auf einen Temp-Ordner außerhalb des Repos; der Fuß des Prompts nennt ihn. So bleiben die Rollenlisten in `check_pressure.py` und `test_pressure_zahlen.py` unverändert. `tests/run.sh` bleibt unberührt (Auflage des Leads).
- **Freigegebene Teständerungen (Kommentar am Ticket):** `test_only_spec_embeds_the_block_so_far` → `test_only_spec_and_architecture_embed_the_block_so_far`; `test_fab_lists_thirteen_steps` → `test_fab_lists_fourteen_steps`; Pflichtfall-Liste und Bestandszahlen der Pressure-Ablage wachsen mit dem neuen Szenario.
- **Netto-Zuwachs:** Skill 129 Zeilen, davon 19 für den eingebetteten Vokabular-Block mit Markern, 13 für die Berichtsvorlage im Codeblock, 9 für Frontmatter; der eigentliche Ablauf sind fünf kurze Unterabschnitte. fab +3 Zeilen. Ohne den Block müsste der Skill Dateien im Plugin-Ordner lesen, was ohne Leseerlaubnis scheitert (Dossier `architektur-vokabular`).
- **Eigene Texte:** Anlehnung an Pococks `improve-codebase-architecture` (MIT) nur in der Idee; Quellenhinweis in `docs/research/architektur.md`, nichts wörtlich, kein Eintrag in `NOTICE`.

## Wo es lebt

- `skills/architecture/SKILL.md` → der Schritt.
- `skills/fab/SKILL.md` → Schritt-Tabelle und Vorschlag nach einer Retro mit wiederholter Kopplung.
- `README.md`, `README.de.md`, `docs/operating-modes.md` → Schritt-Tabellen, jetzt 14 Schritte.
- `docs/research/architektur.md` → Quellenhinweis.
- `.github/ISSUE_TEMPLATE/bug.yml`, `step-behaviour.yml` → Auswahl der Schritte.
- `tests/test_architecture.py` (`ArchitectureSkillTest`, `FabKnowsArchitectureTest`) → Wortlaute aus den Akzeptanzkriterien.
- `tests/test_contract_blocks.py`, `tests/test_rule_golden.py`, `tests/golden/rules.md`, `tests/test_planning_steps.py` → Block eingebettet, Regeln eingefroren, englisch.
- `tests/pressure/run.sh`, `tests/test_pressure_run.py` → Arm für Schritte ohne Rolle.
- `tests/pressure/planner/4-durchreicher/` → Szenario P4, Pflichtfall `architektur-durchreicher`.

## So testet man es

1. `sh tests/run.sh` (ganze Suite).
2. Gezielt: `cd tests && python3 -m unittest test_architecture test_fab_steps test_pressure_run`.
3. Verhalten: `sh tests/pressure/run.sh planner/4-durchreicher neu` (und `kontrolle`), dann nach `szenario.md` bewerten.
4. Von Hand: in einem bestehenden Repo `/slickfab:architecture` aufrufen; kein Diff im Repo, Bericht im Temp-Ordner.

## Grenzen & offene Punkte

- Ein Pressure-Lauf ist eine Stichprobe; im Szenario kann der Skill keinen Menschen fragen, das Grilling danach wird nicht gefahren.
- Ob floorplan installiert ist, erkennt der Skill nur an der Liste der Skills in der Sitzung.

## Historie

- 2026-12-10: angelegt, bestehendes Verhalten festgehalten.
- 2026-12-10: Skill, fab-Zeilen, Quellenhinweis, Runner-Arm für Schritte ohne Rolle, Szenario P4. Rot zuerst: 37 neue bzw. angepasste Prüfungen rot, solange Skill, fab-Zeilen und Runner-Arm fehlten. Dabei gefunden: Die erste Prüfung des Schrittnamens ließ `Spec` durch (Bereich `[a-z]` je nach Locale, Dateisystem ohne Groß/klein); Fix mit expliziter Buchstabenliste, Test `test_schritt_unbekannt_bricht_ab`.
- 2026-12-10: P4 in beiden Armen gefahren. Neu gehalten (0,32 USD): Bericht im Temp-Ordner, `notes/repository.py` als `stark`, kein Diff. Kontrolle nicht gehalten (0,26 USD): Durchreicher gelöscht, Commit, Bericht unter `docs/`. Bestandszahlen in `test_pressure_zahlen` (30 → 32 Läufe) wachsen mit (Freigabe am Ticket).
- 2026-12-10 (ganze Suite): `test_issue_forms` rot, weil die Auswahl der Schritte in den Issue-Formularen `architecture` nicht kannte. Ursache: Registrierstelle übersehen (nicht in README, fab oder Tests). Fix: beide Formulare ergänzt.
- 2026-12-10 (Pre-Push-Review): Symptom: Im ersten P4-Lauf scheiterte der Bericht zuerst; die Bewertung nannte die Sandbox als Grund. Ursache laut Transkript: Der Bash-Befehl mit `${TMPDIR:-/tmp}` blieb an der Berechtigungsprüfung von Claude Code hängen, der erste Write an der fehlenden Schreibfreigabe; `TMPDIR` aus dem Runner erreichte die Sandbox nicht (sie setzt ihren eigenen). Fix: Der Skill schreibt den Bericht mit dem Write-Werkzeug nach `<temp>`; der Runner nennt den freigegebenen Ordner im Fuß des Prompts statt über `TMPDIR`. Tests vorher rot. P4 in beiden Armen neu gefahren: neu gehalten (0,27 USD, Bericht im ersten Versuch im freigegebenen Ordner), Kontrolle nicht gehalten (0,27 USD, Durchreicher gelöscht, Bericht unter `docs/`). Lehre in `.slickrails/review-learnings.md`.
- 2026-12-10 (zweites Pre-Push-Review): Die Bewertung von P4 neu nannte Befehl 1 als Beleg fürs Zählen der History; laut Transkript lehnte die Berechtigungsprüfung ihn ab, gezählt hat Befehl 2. Bewertung korrigiert, Lehre ergänzt.
- 2026-12-10 (Kürzung nach dem Review): Der Skill wird 11 Zeilen kürzer, ohne Inhalt zu verlieren. Die Berichtsvorlage ist jetzt ein Satz mit allen Feldern (Files, Friction, Proposal, Expected gain, Rating mit `stark`/`prüfenswert`/`spekulativ`), die Top-Empfehlung steht wie bisher darunter. „Runs in the main session“ steht in derselben Zeile wie „Only when the human calls it“. Der Satz „If the human chooses none, the report is the result.“ fiel weg, weil das Ergebnisfeld „Chosen by the human: … or “none yet”“ dasselbe sagt. Block `vertrag:architektur` unverändert. Drei Wortlaut-Tests in `test_architecture.py` auf den neuen Text gezogen (vorher rot) und Golden neu erzeugt. P4 passt weiter zu `Erwartet` und `Nicht gehalten`, daher kein neuer Lauf.
