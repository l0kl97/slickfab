# Warnung bei veraltetem Plugin (slickfab-run)

**Status:** aktiv · **Stand:** 2026-12-09 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

Rollen in Herdr starten mit `claude --agent slickfab:<rolle>` und laden das Plugin aus dem Cache von Claude Code, nicht aus dem Repo. Am 08.12.2026 fiel auf, dass dort noch 0.1.0 lag, obwohl das Repo längst weiter war: Härtungen der Prüfrollen, Release 0.3.0 und mehrere Fixes hatten in Herdr nie gewirkt, und die Tests im Repo merkten das nicht, weil sie das Repo prüfen und nicht die installierte Kopie.

Gewünscht: `slickfab-run` vergleicht beim Start das installierte Plugin (`~/.claude/plugins/installed_plugins.json`) mit dem Repo und warnt deutlich, mit dem Befehl zum Aktualisieren, wenn es älter ist. Mit `--strict` bricht der Start ab. Weil Claude Code den Cache nur bei neuer Version erneuert, zählt nicht nur die Version, sondern auch ein Inhalts-Hash von `agents/`, `skills/` und `hooks/`. `docs/releasing.md` nennt das Aktualisieren des lokalen Plugins als Schritt nach jedem Release.

## Entscheidungen

- **Altstand heißt:** installierte Version kleiner als `version` in `.claude-plugin/plugin.json`, oder gleiche Version, aber anderer Inhalt in `agents/`, `skills/` oder `hooks/`. Versionen werden als Zahlen verglichen (`0.10.0` ist neuer als `0.9.0`).
- **Inhalts-Hash statt gespeichertem Hash:** Der Hash wird für Cache-Ordner (`installPath`) und Repo jeweils frisch gebildet (sha256 über Pfad, Länge und Inhalt jeder Datei, sortiert). So braucht es keine zweite Quelle, die veralten könnte. `__pycache__` und `.DS_Store` zählen nicht mit, weil sie beim Testen und im Finder von selbst entstehen. Dateirechte zählen nicht mit.
- **Commit nur als Angabe:** Der `gitCommitSha` des Eintrags steht in der Warnung, entscheidet aber nicht. Jeder neue Commit auf main änderte ihn, auch ohne Änderung an Rollen oder Schritten; der Inhalts-Hash fängt genau die Änderungen, die in Herdr wirken.
- **Lesefehler brechen nie ab.** Fehlt `installed_plugins.json`, ist sie kaputt, fehlt der Eintrag, der Cache-Ordner oder eine lesbare Version, gibt es einen Hinweis „Plugin-Stand nicht prüfbar: …“, auch mit `--strict`. Abbrechen darf der Start nur mit `--strict` und nur bei echtem Altstand. Eine ältere Version ist auch ohne lesbaren Cache-Ordner ein echter Altstand.
- **Installiertes Plugin neuer als das Repo** (z. B. ein alter Branch): nur ein Hinweis, kein Abbruch.
- **Welcher Eintrag zählt:** jeder Schlüssel `slickfab@<marktplatz>`. Einträge mit `scope` `project` oder `local` zählen nur, wenn der Startordner in ihrem `projectPath` liegt oder darunter (die Grenze ist der Pfadtrenner: `projectPath` `/x/proj` schließt `/x/proj-alt` nicht ein); `user` und `managed` gelten überall. Der Befehl zum Aktualisieren nennt den gefundenen Marktplatz: `claude plugin marketplace update <marktplatz> && claude plugin update slickfab@<marktplatz>`.
- **Ort der Datei:** `$CLAUDE_CONFIG_DIR/plugins/installed_plugins.json`, ohne die Variable `~/.claude/plugins/installed_plugins.json`.
- **Welches Repo:** das, aus dem `slickfab-run` stammt (Symlinks aufgelöst). `SLICKFAB_PLUGIN_REPO` setzt ein anderes, für Tests.
- **Exit 3** für den Abbruch mit `--strict`; `hc` läuft dann nicht. 1 und 2 behalten ihre Bedeutung.
- **Bei gleicher Version** hilft `claude plugin update` womöglich nicht, weil Claude Code nur bei neuer Version neu kopiert. Die Warnung sagt das und nennt als Ausweg: Version anheben (Release) oder neu installieren.

## Wo es lebt

- `runtime/herdr/slickfab_plugin_version.py`: Index lesen, Eintrag wählen, Version und Inhalt vergleichen. `check()` wirft nie.
- `runtime/herdr/slickfab-run`: ruft `check()` vor `hc` auf, schreibt die Meldungen nach stderr, Option `--strict`.
- `runtime/herdr/slickfab-dispatch`: startet Rollen über `slickfab-run` (ohne `--strict`) und übernimmt dessen Zeilen zum Plugin bei Erfolg in sein Log; sonst läse niemand diese stderr.
- `tests/test_plugin_version.py`: synthetische `installed_plugins.json` unter dem Test-HOME, Cache als Kopie von `agents/`, `skills/`, `hooks/`.
- `docs/releasing.md`: Schritt „lokales Plugin aktualisieren“ nach jedem Release.

## So testet man es

1. `sh tests/run.sh` → `slickfab tests: ok`; einzeln: `cd tests && python3 -m unittest test_plugin_version`.
2. Von Hand: In einer Kopie von `installed_plugins.json` die Version von `slickfab@slickfab` auf `0.1.0` setzen, `CLAUDE_CONFIG_DIR` auf den Ordner der Kopie zeigen lassen und `runtime/herdr/slickfab-run --strict implementer x . - "x"` starten. Erwartet: WARNUNG mit Update-Befehl, Exit 3, kein Terminal.

## Nachweise

Charakterisierung des bestehenden Verhaltens von `slickfab-run` (Optionen, Fehlercodes, Aufruf an `hc`): siehe `slickfab-run.md`, Abschnitt „Charakterisierung vor der Plugin-Prüfung“. Rot- und Grünläufe je Kriterium stehen im Pull Request.

## Grenzen & offene Punkte

- Studio-Panel und Versionsprüfung für andere Projekte gehören zu eigenen Arbeiten.
- Versionen mit Suffix (`1.0.0-rc1`) gelten als nicht lesbar und führen nur zu einem Hinweis.

## Historie

- 2026-12-09: angelegt.
- 2026-12-09 (Pre-Push-Review): Symptom: Startet der Dispatcher eine Rolle, verschwand die Warnung, weil er stderr von `slickfab-run` nur bei einem Fehler liest; das Dossier behauptete zudem, der Dispatcher umgehe `slickfab-run`. Ursache: falsche Annahme über `start_role`. Fix: `start_role` übernimmt bei Erfolg jede Zeile mit „Plugin“ ins Log, Tests in `tests/test_plugin_version.py` (`DispatcherStart`) vorher rot. Außerdem wird der Repo-Hash je Start nur einmal gebildet.
- 2026-12-09 (Review, Nachbesserung): Symptom: Drei Mutationen am Scope-Filter (`local` gestrichen, Pfadtrenner in `_inside` gestrichen, Unterordner nicht mehr erlaubt) und vertauschte Fehlermeldungen von `find_entries` ließen alle Tests grün. Ursache: Tests prüften nur `project` im Startordner und in fremdem Ordner, und die Fehlerfall-Tabelle prüfte nur „nicht prüfbar“, nicht den Grund. Fix: Tests für `local` in fremdem und eigenem Ordner, Unterordner von `projectPath`, Geschwister mit gleichem Präfix; die Tabelle prüft je Eingabe den Grund. Jede der Mutationen ist damit rot; der Code blieb unverändert.
- 2026-12-09 (Re-Review, zweite Nachbesserung): Symptom: Sechs weitere Meldungen ließen sich ändern, ohne dass ein Test rot wurde: Index fehlt („fehlt“), Cache-Ordner nicht lesbar, `plugin.json` des Repos fehlt oder kaputt, Repo-Version unlesbar, Repo-Inhalt nicht lesbar und der Sammelfall für unerwartete Fehler. Ursache: Diese Tests prüften nur den Vorspann „nicht prüfbar“ oder hatten keinen Fall. Fix: Je Meldung ein Fall, der ihren Grund erwartet (Repo-Fälle über ein Schein-Repo per `SLICKFAB_PLUGIN_REPO`, Sammelfall zuerst über zu tief verschachteltes JSON, siehe nächste Zeile). Mutationsprobe über alle 16 Meldungen des Moduls: jede rot; mit den alten Tests überlebten genau diese sechs. Der Code blieb unverändert.
- 2026-12-09 (Re-Review, dritte Nachbesserung): Symptom: Der Test für den Sammelfall war in der CI unter Python 3.x rot, lokal unter 3.9 grün. Ursache: Er verließ sich darauf, dass zu tief verschachteltes JSON einen `RecursionError` wirft; der neuere Parser meldet stattdessen einen gewöhnlichen Lesefehler. Fix: Auslöser ist jetzt eine installierte Version mit hochgestellter Ziffer (`0.².0`): `isdigit()` lässt sie durch, `int()` wirft `ValueError`, in jeder Python-Version gleich. Eine Mutation der Sammelmeldung macht den Test weiter rot. Der Code blieb unverändert.
