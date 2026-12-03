# Versionierung und Releases

**Status:** aktiv · **Stand:** 2026-11-29 · **Gebaut von:** slickfab-Implementer mit Claude Code

## Auftrag (Alltagssprache)

In `plugin.json` stand `"version": "0.1.0"`. Claude Code erkennt ein Update an dieser Version: Solange sie gleich bleibt, behalten Nutzer die zwischengespeicherte Fassung, auch bei neuen Commits. Wer slickfab installiert hat, bekam also keine Übersetzung und keinen Fix. Dazu ist Auto-Update bei Marketplaces von Drittanbietern standardmäßig aus. Es gab keinen Tag, kein Release und kein CHANGELOG.

Gewünscht: eine Quelle für die Version, ein `CHANGELOG.md` nach Keep a Changelog (erster Eintrag fasst den bisherigen Stand samt englischer Fassung zusammen), ein Release-Ablauf als kurze Checkliste in `docs/`, ein Abschnitt „Update“ in beiden READMEs, das erste Release nach der Englisch-Serie. Tag und GitHub Release legt der Maintainer an, weil sie nach außen wirken.

## Entscheidungen

- **Erste öffentliche Version `0.2.0`**, `1.0.0` erst nach dem Autopilot-Pilot. Vorab auf dem Ticket entschieden.
- **Version nur in `plugin.json`.** Der Marketplace-Eintrag bekommt keine eigene: `plugin.json` gewinnt beim Installieren ohnehin, und `claude plugin validate` warnt bei Abweichung. Ein Test verbietet `version` im Eintrag. Verworfen: beide pflegen und per Test gleich halten (zwei Stellen für einen Wert).
- **Keine Version weglassen** (dann gälte der Commit-SHA, jeder Push auf `main` wäre ein Update, Nutzer bekämen halbfertige Stände).
- **Tag-Schema `vX.Y.Z`** wie bei slickrails. `claude plugin tag` legt `slickfab--vX.Y.Z` an; das Schema ist für Marketplaces mit mehreren Plugins gedacht und wird hier nicht genutzt.
- **Ein CHANGELOG-Eintrag `0.2.0`**, kein nachgetragener `0.1.0`: 0.1.0 war nie veröffentlicht. Datum ist der Bautag; die Checkliste sagt, dass es am Release-Tag gesetzt wird.
- **Checkliste und CHANGELOG englisch** (Nutzer-Doku, `test_user_docs`), das Dossier deutsch.

## Wo es lebt

- `.claude-plugin/plugin.json`: die eine Version.
- `CHANGELOG.md`: Keep a Changelog 1.1.0, `[Unreleased]` oben, Vergleichslinks unten.
- `docs/releasing.md`: warum die Version zählt, Checkliste in fester Reihenfolge, Tag-Schema.
- `README.md`, `README.de.md`: Abschnitt „Update“ nach „Install“/„Installieren“.
- `LAUNCH.md`: Stand der Version, Update-Punkt abgehakt; Release-Punkt bleibt offen, bis der Tag steht.
- `tests/test_versioning.py`: Version = oberste Release im CHANGELOG, kein `version` im Marketplace-Eintrag, CHANGELOG-Form, Reihenfolge der Checkliste, Update-Abschnitt in beiden READMEs.

## So testet man es

1. `python3 -m unittest tests.test_versioning` (läuft in `sh tests/run.sh` mit).
2. `claude plugin validate .` meldet keine Versionsabweichung.
3. Update-Weg real (so am 2026-11-29 gefahren): Repo-Stand in ein Wegwerf-Git-Repo kopieren, über einen lokalen Smart-HTTP-Server (`git http-backend`, nur 127.0.0.1) bereitstellen, mit eigener `CLAUDE_CONFIG_DIR` `claude plugin marketplace add http://127.0.0.1:<port>/src.git` und `claude plugin install slickfab@slickfab`. Ein Commit ohne neue Version: `already at the latest version (0.2.0)`. Version auf 0.2.1: `updated from 0.2.0 to 0.2.1`. `file://` nimmt die CLI nicht an, und ein Marketplace über lokalen Pfad lädt die Dateien unabhängig von der Version, prüft den Weg also nicht.

## Grenzen & offene Punkte

- Tag `v0.2.0` und GitHub Release legt der Maintainer an (Checkliste, letzte zwei Punkte).
- Die Beschreibungen in `plugin.json` und `marketplace.json` sind noch deutsch (eigener Punkt in `LAUNCH.md`).
- Der Test prüft die Form der Checkliste, nicht, ob sie bei einem Release befolgt wurde.

## Historie

- 2026-11-29: angelegt
- 2026-12-03: Review-Befund: Die Markdown-Prüfungen in `tests/test_versioning.py` lasen Codeblöcke mit. Ein `## [9.9.9]` in einem Codeblock galt als oberste Release, ein `## ` darin beendete den Update-Abschnitt. Ursache: Überschriften und Checkboxen wurden zeilenweise gesucht, ohne Codeblöcke zu kennen. Fix: eine gemeinsame Hilfsfunktion `in_code_block` (``` und ~~~, schließt nur mit gleicher Art und Länge); Release-Köpfe, `## `-Zeilen, Checkboxen und das Abschnittsende zählen nur außerhalb. Tests je Zaunart, vorher rot. Dazu `CHANGELOG.md` für 0.2.0 auf den Stand von main ergänzt und auf den Release-Tag datiert.
