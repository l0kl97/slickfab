# Modelltabelle: Rolle × Größe × Bahn

**Status:** aktiv · **Stand:** 2026-12-09 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Die Modellwahl stand an drei Stellen und widersprach sich: Der Dispatcher hatte eine eigene Tabelle (S → Sonnet, M/L → Opus), die Hülle `agents/implementer.md` sagte `opus`, und `slickfab-run` bekam aus Herdr kein Modell. Ein Umsetzer baute im Herdr-Weg deshalb immer mit Opus, auch bei kleinen Tickets. Gewünscht ist **eine** Tabelle, die beide Wege nutzen, mit den drei Bahnen aus der Spec „Fast Lane und Versionspflege“:

| Bahn | Umsetzer | Reviewer |
|---|---|---|
| `lane:fast` | Sonnet | Opus; Sonnet erst mit dem Schalter `review_model_fast` (nach dem Pilot) |
| `lane:mech` | Haiku | Sonnet; nur mit dem Schalter `lane_mech`, sonst gilt das Ticket als ohne Bahn |
| ohne Bahn | S: Sonnet, M/L: Opus | Opus |

Planer, Challenger, Verifier, Debugger und Retro laufen immer mit Opus.

Rückfall auf Opus, nur in diese Richtung: Meldet der Umsetzer einer Bahn BLOCKED oder NEEDS_CONTEXT, enthält ein REWORK einen Critical-Befund oder kommt das zweite REWORK, startet ein frischer Opus-Umsetzer, und das Bahn-Label kommt ab.

## Entscheidungen

- **Ein Modul, `runtime/herdr/slickfab_models.py`:** `model_for(rolle, größe, bahn)` und `lane_of(labels)`. `slickfab-run` und der Dispatcher lesen das Modell nur hier. Das Feld `model` einer Hülle bestimmt das Modell nicht mehr. Es bleibt Pflichtfeld, weil `gen-templates` daraus die Herdr-Vorlagen baut (dieser Weg zieht in einer Folgearbeit nach).
- **Schalter im Modul** (`SWITCHES`, beide aus): ein Ort, ein Review. Eine Projekt-Konfiguration dafür wäre eine neue Schnittstelle gewesen. Das Modul ist ein sensibler Pfad des Dispatchers: Ein PR daran wird nie automatisch gemergt, denn er entscheidet, welches Modell prüft.
- **`lane:mech` bei ausgeschaltetem Schalter zählt wie ohne Bahn.** Damit gilt das Modell nach Größe, und es gibt keine Rückfallregel. `slickfab-run --lane mech` sagt das auf stderr.
- **Umsetzer ohne Größe:** `slickfab-run` startet trotzdem, mit Opus, und warnt auf stderr: `keine Größe für den Umsetzer (--size S|M|L fehlt), falle auf Opus zurück`. Entscheidung am Ticket: Opus ist die sichere Richtung, und kein bestehender Herdr-Start bricht. Die harte Regel „kein Umsetzer ohne Größe“ kommt mit dem Herdr-Lead-Weg.
- **`--model` bleibt Übersteuerung.** Damit gibt der Dispatcher sein Modell weiter (der Rückfall muss Opus erzwingen, auch bei Größe S). Mit `--model` gibt es keine Warnung zur Größe.
- **Zwei Bahn-Labels an einem Ticket** sind ein Widerspruch: `needs_human` mit Grund „Ticket unlesbar: mehrere Bahn-Labels: …“. Unbekannte `lane:`-Labels zählen nicht.
- **Critical-Befund erkennen:** eine Befundzeile `- [Critical] …` im Bericht des Reviewers, im Format der Review-Vorlage.
- **„Zweites REWORK“ = Runde 2 oder später**, gleich aus welchem Anlass. CI- und Kommentar-Runden zählen mit, weil sie auf denselben Zähler gehen. Runde 3 behält Effort `high`.
- **Label erst ab, dann starten:** Scheitert der Start danach, läuft das Ticket ohne Bahn weiter und kommt beim nächsten Stopp zum Menschen. Andersherum könnte ein gescheitertes Abnehmen endlos neue Umsetzer starten. Scheitert das Abnehmen, startet niemand.
- **Reviewer ohne Bahn bekommt kein `model` in der Aktion:** `slickfab-run` wählt dann den Standard der Rolle aus derselben Tabelle. So bleibt die Form der bestehenden Aktion gleich.

## Wo es lebt

- `runtime/herdr/slickfab_models.py`: die Tabelle, die Schalter und `lane_of`.
- `runtime/herdr/slickfab-run`: `--size`, `--lane`, Warnung, Modell aus `model_for`.
- `runtime/herdr/slickfab_dispatch.py`: Modell beim Start, Reviewer-Modell je Bahn, Rückfälle (`_fallback`, `_rework`, `_in_flight`).
- `runtime/herdr/slickfab-dispatch`: `drop_lane` abnehmen, Rückfall im vorhandenen Worktree starten, Reviewer-Modell weitergeben.
- Tests: `tests/test_models.py` (jede Zeile der Tabelle, jede Fehlermeldung), `tests/test_slickfab_run.py` (Optionen, Warnung, Meldungen), `tests/test_dispatch.py` `LaneRule` (jeder Rückfall), `tests/test_dispatch_tick.py` `FreshImplementer` (Ausführung des Rückfalls).

## So testet man es

1. `cd tests && python3 -m unittest test_models test_slickfab_run test_dispatch` und `python3 -m unittest test_dispatch_tick.FreshImplementer`.
2. Ganze Suite: `sh tests/run.sh`.
3. Von Hand: `runtime/herdr/slickfab-run --size S --lane fast implementer n1 <ordner> - "x"` mit einem `hc` im PATH, das seinen Aufruf ausgibt; erwartet `--model sonnet`.

## Charakterisierung vor der Änderung (2026-12-09)

Gegen den unveränderten Stand liefen grün: `test_slickfab_run.SlickfabRun.test_each_role_without_model_option_starts_on_opus` (neu: ohne `--model` startet jede Rolle mit Opus), `test_dispatch_tick.ExecuteEveryKind.test_review_and_project_roles_start_on_opus` (neu: Reviewer, Debug, Retro, Verify mit Opus), dazu die vorhandenen `test_dispatch.StartRule` und `test_dispatch.ReworkRule` (Modell nach Größe, Runde 3 Opus mit Effort `high`) und `Watcher.test_blocked_marker_needs_human`, `test_needs_context_restarts_once_with_handoff`. Befehl: `python3 -m unittest test_slickfab_run.SlickfabRun.test_each_role_without_model_option_starts_on_opus test_dispatch_tick.ExecuteEveryKind.test_review_and_project_roles_start_on_opus test_dispatch.StartRule test_dispatch.ReworkRule` → OK (11 Tests).

Bestehende Tests, die das neue Verhalten auf Entscheidung am Ticket umstellt: `test_starts_role_with_task_and_labels` (erwartet jetzt zusätzlich die Warnung ohne Größe) und `test_other_agents_folder` (erwartet das Modell aus der Tabelle; dass der fremde Ordner gelesen wird, belegt eine Hülle, die nur dort liegt).

## Grenzen & offene Punkte

- Die übrigen Rückfälle der Spec (Diff größer als erlaubt, sensibler Pfad, Sonnet-Reviewer stuft „braucht Engineer“ ein) gehören nicht zu diesem Schritt.
- Ob ein Ticket in eine Bahn darf, prüft hier niemand: `lane:fast` mit Größe M bekommt trotzdem Sonnet. Vorschlagen und Prüfen der Bahn kommt mit den Skills.
- `restart_agent` übernimmt das Modell weiter aus dem Startbefehl des Vorgängers; der kam schon aus der Tabelle.
- Die Labels `lane:fast` und `lane:mech` müssen im Team existieren, sonst scheitert das Abnehmen mit `needs_human`.

## Historie

- 2026-12-09: angelegt.
- 2026-12-09 (Pre-Push-Review): Nach BLOCKED in einer Bahn startete der frische Opus-Umsetzer ohne die neuen PR-Kommentare erlaubter Autoren, und sein `slickfab.seq` hätte sie als übergeben markiert. Vorher sah sie der Mensch. Fix: Der Rückfall nimmt die Kommentare mit (`comments`), der Auftrag nennt ihre Links, `slickfab.seq` ist der Lesezeitpunkt wie beim Nachbessern. Tests `LaneRule.test_fallback_hands_over_new_pr_comments`, `FreshImplementer.test_lane_blocked_fallback_names_new_pr_comment`, vorher rot. Mutationsprobe vor dem Fix: 47 Mutationen, 45 rot; M28 (doppelte Option im Tupel) ist gleichwertig, für M47 (fehlender Worktree beim Rückfall) kam `test_lane_fallback_without_worktree_keeps_label_and_starts_nobody` dazu.
