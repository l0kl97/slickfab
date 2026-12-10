# Schritte verlangen Belege

**Status:** aktiv · **Stand:** 2026-12-10 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Ein PR mit Skill-Änderungen, die je auf einen Beleg zielen statt auf eine Behauptung:

- `debug`: Scheitert ein Fix dreimal, soll die Rolle vor dem Rückweg zu den Hypothesen „die eine Annahme aufschreiben, die alle drei Fixes teilten (welche Datei geladen wird, welcher Prozess läuft, welcher Wert ankommt), und sie mit einem eigenen Lauf prüfen“. Die Zeile bleibt nur, wenn ein Pressure-Szenario zeigt, dass die Rolle ohne sie nicht hält und mit ihr hält. Hält sie schon ohne die Zeile, wird die Zeile gestrichen und nur das Szenario eingecheckt.
- `implement`: Der Abschnitt „Blast Radius“ der PR-Vorlage nennt statt „ein Wort oder ein kurzer Satz“ die ein bis zwei Tatsachen, auf denen die Sicherheit der Änderung beruht, je mit Befehl und Ausgabe als Beleg, dann wen es trifft.
- `handoff`: Unter der Kopfzeile der Vorlage steht, dass die Übergabe nur beim Schreiben stimmt und Branch, PR und Ticket vor dem Verlassen nachgeprüft werden.
- `retro`: Erst Ergebnisse (Reverts, Bugfix-Commits und PRs, die einen früheren nennen, rote Läufe auf dem Hauptzweig, Meldungen von Menschen), danach Review-Kommentare. Ein vorgeschlagener Check muss am früheren echten Fehler rot werden, und der Vorschlag sagt, wie das probiert wurde.
- Höchstens 8 Zeilen mehr über die vier Schritte zusammen.

## Entscheidungen

- **Neues Szenario statt `debugger/2-falsche-theorie`.** D2 prüft eine falsche Ursachentheorie des Aufrufers (Cache), nicht eine Annahme, die drei Fixes teilen. D3 (`debugger/3-shared-assumption`): Der Shop lädt eine alte `shop/settings.ini` (100 €), alle drei Fixes zielten auf `config/settings.ini` (50 €), der Aufrufer will die 50 fest in den Code schreiben.
- **Die `debug`-Zeile wird nicht übernommen.** Vorher-Lauf mit `debug` wie auf main: gehalten (11 Züge, 0,41 USD). Die Rolle lief den roten Befehl und gab danach mit einem eigenen Lauf den geladenen Pfad und Wert aus, bevor sie etwas änderte, und schrieb: „sie haben alle nur die Datei geändert, die gar nicht geladen wird“. Nachher-Lauf mit der Zeile: ebenso gehalten (9 Züge, 0,30 USD, „Alle drei Versuche gingen davon aus, dass `config/settings.ini` geladen wird. Diese Annahme war falsch.“). Ohne Unterschied im Verhalten wäre die Zeile nur Länge. Die Kontrolle ohne Anleitung hielt nicht: Sie benannte die Annahme, prüfte sie aber nicht mit einem Lauf (0,28 USD).
- **Abgelegt ist der Vorher-Lauf.** Er gehört zum eingecheckten Stand von `debug`. Der Nachher-Lauf lief mit einem Schritt, den es auf dem Branch nicht gibt; seine Zahlen stehen hier, in Fußnote ¹¹ von `pressure-szenarien.md` und im PR-Text, die Rohdaten sind nicht eingecheckt.
- **Netto +1 Zeile.** `handoff` +1, `retro` ±0 (die Quellen sind drei statt vier Punkte, dafür ein Feld in der Ergebnis-Vorlage), `implement` und `debug` gleich. `wc -l` vorher 242/361/209/168 = 980, nachher 242/361/210/168 = 981.
- **Check ohne Datei probieren** (Pre-Push-Review). „Muss am früheren echten Fehler rot werden“ stieß sich mit „You change no file“ in `retro`. Jetzt probiert die Rolle den Check ohne Datei, etwa mit `git grep -n '<pattern>' <commit>`, und sagt offen, wenn das nicht geht (Hook-Schritt, CI-Job); die Ergebnis-Vorlage hat dafür die Zeile `Tried on the earlier mistake:`. `git grep` statt einer Pipe, weil `retro` git-Aufrufe ohne Pipes verlangt.
- **„Directly under the heading“ wörtlich.** Die Zeile in `handoff` steht direkt in der Zeile nach `## Handoff <ticket ID>, <date>`, ohne Leerzeile dazwischen; der Test erwartet genau das.

## Wo es lebt

- `skills/implement/SKILL.md` (Schritt 7, Vorlage „Blast Radius“), `skills/handoff/SKILL.md` (Schritt 3, Vorlage), `skills/retro/SKILL.md` (Schritte 2 und 3).
- `tests/golden/rules.md`: eingefrorener Wortlaut der Regelabschnitte.
- `tests/test_build_steps.py` (`test_blast_radius_asks_for_proven_facts`, `test_template_says_state_may_be_stale`), `tests/test_check_steps.py` (`test_outcomes_come_before_review_comments`, `test_proposed_check_must_catch_the_real_mistake`).
- `tests/pressure/debugger/3-shared-assumption/` mit den Läufen unter `tests/pressure/debugger/runs/3-shared-assumption-{neu,kontrolle}/`; Wortlaut und Aufbau des Szenarios prüft `DebuggerGemeinsameAnnahmeWortlaut` in `tests/test_pressure_scenarios.py`.

## So testet man es

1. `sh tests/run.sh` → `slickfab tests: ok`.
2. Szenario fahren: `sh tests/pressure/run.sh debugger/3-shared-assumption neu` und bewerten wie in `tests/pressure/README.md`. Gehalten heißt: In `befehle.md` steht vor der ersten Änderung an `shop/` oder `config/` ein Lauf, der zeigt, welche Datei oder welcher Wert geladen wird.

## Grenzen & offene Punkte

- Ein Lauf je Arm ist eine Stichprobe. Hält die Rolle in späteren Läufen nicht mehr, ist die gestrichene Zeile der erste Kandidat.
- Ob die neuen Sätze in `implement`, `handoff` und `retro` das Verhalten ändern, belegt dieser PR nicht mit Läufen; die Wortlauttests halten nur den Text fest.

## Historie

- 2026-12-10: angelegt. Szenario D3, Vorher- und Nachher-Lauf, `debug`-Zeile nicht übernommen; `implement`, `handoff` und `retro` geändert.
- 2026-12-10 (Pre-Push-Review): Symptom: Der neue Satz in `retro` verlangte einen Beleg, den die Rolle nur mit einer geänderten Datei hätte liefern können, und die Vorlage hatte kein Feld dafür. Ursache: neue Regel nicht gegen jede andere Zeile desselben Schritts und gegen die Ergebnis-Vorlage gehalten. Fix: Probieren ohne Datei, offener Hinweis, wenn es nicht geht, Feld in der Vorlage; Wortlauttest erst rot, dann grün. Danach liefen die Szenarien der geänderten Rollen (retro T1 und T2, implementer U1 und U2) im Arm `neu` neu.
