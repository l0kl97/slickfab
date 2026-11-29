# Beitragen und Sicherheit: CONTRIBUTING, SECURITY, PR-Vorlage

**Status:** aktiv · **Stand:** 2026-11-29 · **Gebaut von:** Claude Code

## Auftrag (Alltagssprache)

„Öffentlich heißt: Fremde melden Fehler und schicken PRs. Heute fehlen dafür die üblichen Dateien. Wer beitragen will, weiß nicht, wie er testet, warum er nicht im Plugin-Ordner arbeiten darf, dass Dossiers Pflicht sind und dass ein Test private Bezüge sucht. Wer eine Lücke findet, etwa im Bash-Wächter oder in docs-lookup, hat keinen privaten Meldeweg.“

Gebaut werden sollte: `CONTRIBUTING.md` (englisch, kurz) mit Klonen, Worktree außerhalb des Plugin-Ordners, Tests, Regeln für Änderungen an Schritten, Dossiers, privaten Bezügen und slickrails-Hooks; `SECURITY.md` mit Meldung über GitHubs „Private vulnerability reporting“, Umfang und Antwortzeit; zwei Issue-Formulare (Bug; „Schritt hat sich falsch verhalten“) und eine kurze PR-Vorlage, die auf CONTRIBUTING zeigt. Dazu die veraltete Aussage in CONTRIBUTING korrigieren, die Rollen seien deutsch: Seit der englischen Serie sind Schritte, Rollen und Nutzer-Doku englisch.

## Entscheidungen

- **Prüfung wie `check_fab`, aber eigenes Modul** (`tests/test_contributing.py`): Jeder Pfad in `…` und in Links, jedes Skript hinter `sh`/`python3` samt `--optionen`, jeder Unterbefehl eines Repo-Werkzeugs (`runtime/herdr/slickfab-worktree add`), jede Umgebungsvariable und jeder `/slickfab:<schritt>` in CONTRIBUTING, SECURITY und PR-Vorlage muss existieren. In `sh`-Codeblöcken ist jede Zeile ein Befehl, ein unbekanntes Programm ist dort ein Befund; erlaubt sind außerhalb des Repos nur `git`, `gh`, `claude`, `cd`. Verworfen: `check_fab.py` erweitern; dessen Aufgabe ist der Wegweiser, und ein zweites Thema hätte seine Fehlermeldungen vermischt.
- **PR-Vorlage ersetzt die slickrails-Vorlage.** Gleiche Gliederung (Warum, Was, Wie getestet, Risiken), englisch, mit Link auf CONTRIBUTING. slickrails behält eine geänderte Vorlage beim Upgrade (Manifest-Hash), überschreibt sie also nicht.
- **Antwortzeit 7 Tage** für die erste Antwort auf eine Sicherheitsmeldung; Fixes nur auf `main` (es gibt noch keine Releases).
- **Repo-Einstellungen bleiben beim Maintainer:** Private vulnerability reporting einschalten; Discussions bleiben aus, bis es Nutzer gibt (vorläufige Entscheidung am Ticket).
- **Sprachsatz in CONTRIBUTING:** Schritte, Rollen und Nutzer-Doku englisch, `README.de.md` die deutsche README, Entwicklungsprotokoll deutsch (Dossiers, Recherche, die meisten Test-Docstrings). Der Test verbietet die alte Aussage („steps/roles … in German“).

## Wo es lebt

- `CONTRIBUTING.md`: Einstieg für Beitragende.
- `SECURITY.md`: privater Meldeweg, Umfang (Wächter-Hooks, docs-lookup, Dispatcher), Antwortzeit.
- `.github/PULL_REQUEST_TEMPLATE.md`: kurze PR-Vorlage.
- `README.md` (Abschnitt „Contributing“), `README.de.md` (Abschnitt „Mitmachen“): Links auf beide Dateien.
- `tests/test_contributing.py`: alle Prüfungen oben, mit Fehlerfällen für den Checker.

## So testet man es

1. `python3 -m unittest -v test_contributing` im Ordner `tests/` (läuft auch in `sh tests/run.sh` mit).
2. Private vulnerability reporting: Nach dem Einschalten zeigt der Reiter „Security“ den Knopf „Report a vulnerability“.

## Grenzen & offene Punkte

- Die Issue-Formulare (Bug; „Schritt hat sich falsch verhalten“) kommen in einem eigenen Pull Request, Dossier `docs/features/issue-formulare.md`. Grund: zusammen wären es über 800 geänderte Zeilen gewesen, die Grenze des PR-Size-Checks. Danach kann CONTRIBUTING im Abschnitt „Reporting problems“ auf die Formulare verweisen.
- Ob GitHub den Knopf „Report a vulnerability“ zeigt, hängt an der Repo-Einstellung; die schaltet der Maintainer ein.

## Historie

- 2026-11-29: angelegt
- 2026-11-29, Review und Re-Review: Die Doku-Prüfung hatte ungetestete Grenzen (Pfad-Argumente hinter Skripten, Wortgrenzen bei Optionen); drei Mutationen blieben grün. Fix: je ein Fehlerfall-Test, zuletzt `-fast` für die linke Wortgrenze, die in `--fast` steckt.
