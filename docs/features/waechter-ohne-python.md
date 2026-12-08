# Wächter ohne python3, Voraussetzungen, slickrails-Hinweis in fab

**Status:** aktiv · **Stand:** 2026-12-08 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Ein Erstlauf-Test aus Sicht eines Fremden (frischer Klon, Plugin per `--plugin-dir`, fab und grill in einem leeren Repo) lief ohne Fehler, fand aber vier Stolpersteine:

1. Ohne python3 sind die Rollen-Wächter still aus. Alle Hooks sind `python3 -c '…' … || true`. Fehlt python3, macht `|| true` Exit 0 und Claude Code erlaubt den Tool-Aufruf. Die Bash-Beschränkung für reviewer, verifier und retro und der docs-lookup-Wächter greifen dann nicht, ohne dass es jemand merkt. Gewünscht: In diesen Rollen wird abgelehnt, andere Sitzungen laufen weiter wie bisher. Dazu python3 ≥ 3.9 in die Tabelle „What you need“ beider READMEs.
2. `claude plugin validate` warnt über `CLAUDE.md` im Plugin-Wurzelordner.
3. fab schreibt den Satz „slickrails is missing: …“ auch bei deutscher Antwort englisch.
4. fab nennt `slickrails init`, ohne zu sagen, dass slickrails ein eigenes, optionales Werkzeug ist und wo es herkommt.

## Entscheidungen

- **Eigener Rückfall-Hook statt Umbau des Starters.** Neben jedem Wächter-Eintrag in `hooks/hooks.json` steht ein zweiter Hook `sh hooks/no_python_guard.sh <rollen>`. Er braucht nur `sh`, `cat` und `sed`, liest `agent_type` aus dem Hook-Eingang und lehnt in den genannten Rollen ab, wenn kein python3 ≥ 3.9 läuft. Außerhalb der Rollen endet er sofort mit Exit 0 und startet kein python3. Claude Code führt die Hooks einer Gruppe parallel aus, eine Ablehnung gewinnt. Verworfen: den Starter-Befehl zu `python3 … || <shell-rückfall>` umbauen. Das hätte den festgeschriebenen Befehl (Test `test_both_guards_use_the_same_starter_with_their_roles`) geändert, und nach einem Absturz von python3 wäre stdin schon gelesen.
- **Gleiche Rollen wie die Wächter.** Der Rückfall neben dem docs-lookup-Wächter gilt für `slickfab:docs-reader` (Bash, Write, Edit, NotebookEdit), der neben dem Bash-Wächter für reviewer, verifier und retro (nur Bash). So sperrt er nicht mehr als die Wächter selbst.
- **python3 älter als 3.9 zählt wie fehlend.** Die Wächter sind für 3.9 geschrieben; ein älteres python3 (oder der macOS-Platzhalter, der nur zur Installation der Developer Tools auffordert) ist kein verlässlicher Wächter.
- **`CLAUDE.md` bleibt im Wurzelordner.** Sie ist der slickrails-Block für die Arbeit an diesem Repo und wird von slickrails gepflegt; sie ist kein Kontext für Plugin-Nutzer. Die Warnung von `claude plugin validate` steht deshalb in `docs/releasing.md` als bekannt.
- **slickrails-Satz in fab: Ergänzung statt neuer Wortlaut.** Der bisherige Satz bleibt (ein Test hält ihn fest). Neu: Er steht in der Sprache des Nutzers, Befehl und Link bleiben wörtlich, und ihm folgt der Hinweis, dass slickrails ein eigenes, optionales, empfohlenes Werkzeug ist, mit Link zum Quickstart.

## Wo es lebt

- `hooks/no_python_guard.sh`: Rückfall ohne python3.
- `hooks/hooks.json`: je Wächter-Gruppe ein zweiter Hook mit dem Rückfall.
- `tests/test_no_python_guard.py`: Hook-Befehl mit einem PATH ohne python3, mit zu altem oder hängendem python3, in der Rolle und außerhalb.
- `skills/fab/SKILL.md`, Block `regel:ergebnis`: slickrails-Satz in Nutzersprache mit Hinweis.
- `README.md`, `README.de.md`: python3 ≥ 3.9 in der Zeile „Manual“ / „Hand“ von „What you need“ / „Was du brauchst“ (Test in `tests/test_versioning.py`).
- `docs/releasing.md`, Abschnitt Notes: bekannte Warnung zu `CLAUDE.md` (Test in `tests/test_versioning.py`).

## So testet man es

1. `sh tests/run.sh` (ganze Suite).
2. Gezielt: `cd tests && python3 -m unittest test_no_python_guard test_fab_steps.SlickrailsHintTest test_versioning`.
3. Von Hand: `printf '{"agent_type":"slickfab:reviewer"}' | PATH=<ordner nur mit sh, cat, sed> sh hooks/no_python_guard.sh slickfab:reviewer` gibt ein JSON mit `deny` aus; mit `general-purpose` gibt es nichts aus.

## Charakterisierung (vor der Änderung)

Betroffenes Verhalten, festgehalten gegen den unveränderten Stand (Commit 63d60c1):

- `hooks/hooks.json` (Starter der Wächter mit python3) → `tests/test_guard_start.py`, `tests/test_docs_lookup_guard.py`, `tests/test_role_bash_guard.py` (`WiringTest`).
- `skills/fab/SKILL.md` (slickrails-Satz) → `tests/test_fab_steps.py` (`SlickrailsHintTest`).
- Befehl: `cd tests && python3 -m unittest test_guard_start test_fab_steps.SlickrailsHintTest test_docs_lookup_guard test_role_bash_guard.WiringTest` → `Ran 31 tests … OK`.

Alle Tests gab es schon; der Charakterisierungs-Commit trägt nur diesen Nachweis.

Zweite Runde (mehrzeiliges JSON, erster Treffer, hängendes python3), gegen Commit 9369140:

- `hooks/no_python_guard.sh` → `tests/test_no_python_guard.py` (alle Klassen).
- Befehl: `cd tests && python3 -m unittest test_no_python_guard` (zusammen mit den Tests aus `slickfab-worktree.md`: `Ran 17 tests … OK`).

## Grenzen & offene Punkte

- Der Rückfall braucht `sh`, `cat` und `sed` im PATH. Fehlen auch die, ist der Hook still aus wie vorher.
- `agent_type` wird per Muster gelesen, nicht per JSON-Parser. Ein Treffer in einem Text-Feld ist ausgeschlossen, weil Anführungszeichen dort maskiert sind (`\"agent_type\"`). Zeilenumbrüche zwischen Schlüssel und Wert sind erlaubt; es zählt der erste Schlüssel `"agent_type":`. Ein gleichnamiger Schlüssel in einem verschachtelten Objekt vor dem obersten würde diesen verdecken; die betroffenen Werkzeuge (Bash, Write, Edit, NotebookEdit) haben keine solchen Felder.
- **Hängendes python3:** Die Versionsprüfung läuft mit einem Wachhund (`sleep 5`, dann `kill -9`). Hängt python3 beim Start, lehnt der Rückfall nach 5 s ab, vor dem Hook-Timeout von 10 s. Ohne `sleep` im PATH gibt es keinen Wachhund, dann läuft der Hook bei hängendem python3 wie vorher in den Timeout. Der Hauptwächter selbst hängt in diesem Fall weiter bis zum Timeout; Claude Code führt die Hooks parallel aus, die Ablehnung des Rückfalls genügt.

## Historie

- 2026-12-08: angelegt (Erstlauf-Befunde 1–4).
- 2026-12-08 (Nachbefunde Codex-Review):
  - Symptom: Bei mehrzeiligem JSON (Schlüssel und Wert auf verschiedenen Zeilen) blieb `agent_type` leer, und der Rückfall ließ durch; bei zwei Treffern zählte der letzte. Ursache: `sed` las zeilenweise und gierig. Fix: Zeilen verbinden, ersten Schlüssel nehmen. Tests: `test_key_and_value_on_separate_lines_are_read` (auch mit `agent_type` vor weiteren Schlüsseln auf eigenen Zeilen, nach Review PR #42), `test_first_agent_type_counts`, `test_text_value_agent_type_does_not_hide_the_key`.
  - Symptom: Hing python3 beim Start, liefen beide Hooks in den Timeout, und Claude Code ließ den Aufruf durch. Fix: Wachhund nach 5 s. Tests: `test_hanging_python3_is_denied_by_the_watchdog`, `test_python3_with_watchdog_is_not_cut_off_and_not_waited_for` (ereignisbasiert über ein unechtes `sleep`, ohne Zeitmessung).
