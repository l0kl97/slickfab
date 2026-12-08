# Beleg: fab im leeren Repo (2026-12-08, Branch fab-output-plain)

Endausgabe eines echten Laufs, wörtlich aus `claude -p --output-format json` (Feld `result`). Der ältere Beleg `prototype-hand.md` (Abschnitt „Ergebnis fab“) zeigt die Ausgabe vor dieser Änderung mit Zeilennummer und `DONE_WITH_CONCERNS`; er bleibt unverändert.

Repo: `git init` plus ein leerer Commit, außerhalb des Plugin-Ordners, keine Konfiguration, kein Remote, `gh` angemeldet. Aufruf: `claude --plugin-dir <Worktree dieses Branches> -p '/slickfab:fab' --output-format json`.

Kosten: 0.305 USD · Züge: 2 · abgelehnte Befehle: keine · Dateien im Repo danach: keine neuen.

Prüfung gegen Kriterium 1: keine Zeilennummer, kein Wort „Tabelle“, Begründung in Worten, Endzeile `SLICKFAB-STATUS: DONE`.

```text
## Ergebnis fab

**State:** This repo contains only the commit `bfe2811 init` on `main`, with a clean working tree (`git status --short` printed nothing). It has no Git remote (`git remote -v` printed nothing), so there are no pull requests. `.slickfab/config` does not exist (`cat .slickfab/config`: No such file or directory), so I could not read the tracker, and I don't know whether any specs are open.

**Read:** repo yes; pull requests no, because the repo has no GitHub remote (`gh` is logged in); tracker no, because `.slickfab/config` is missing.

**Missing for setup:**
- `.slickfab/config` with TRACKER, TRACKER_TEAM and TRACKER_PROJECT. Proposal:
  ```sh
  # slickfab: project configuration
  TRACKER="linear"
  TRACKER_TEAM="<team name or key in Linear>"
  TRACKER_PROJECT="<name of the Linear project for specs and tickets>"
  # Check commands, only without slickrails (otherwise the ones from .slickrails/config.sh apply)
  CHECK_TYPECHECK=""
  CHECK_TEST="<command that runs all tests>"
  CHECK_LINT=""
  ```
- A GitHub remote (`git remote add origin <URL>`).
- slickrails is missing: `slickrails init` adds git hooks and a Stop gate that run the check commands mechanically, instead of leaving them to the agent.

Nächster Schritt: `/slickfab:grill [topic]` in this conversation, because the repo is empty and there is no spec, ticket or PR to continue. Without the tracker I can't check whether a spec is already open in Linear.

SLICKFAB-STATUS: DONE
```
