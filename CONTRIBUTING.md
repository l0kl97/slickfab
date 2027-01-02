# Contributing

Thanks for helping. slickfab has no build step and no dependencies beyond Python 3.9 or newer and a POSIX shell.

## Getting started

```sh
git clone https://github.com/l0kl97/slickfab.git
cd slickfab
git config core.hooksPath .githooks
git worktree add ../slickfab-my-change -b my-change
```

- Work in a worktree outside the plugin folder, not in the clone you load the plugin from. Claude Code protects files inside a plugin folder as "sensitive files"; once slickfab is installed from your clone or loaded with `claude --plugin-dir <path-to-slickfab>`, no step may write there. `runtime/herdr/slickfab-worktree add <name>` does the same as `git worktree add` and runs the tests once as a baseline.
- To try a change, load the plugin from your worktree (`claude --plugin-dir <path-to-worktree>`) and run the step in a separate throwaway repo, also outside the plugin folder.

## Running the tests

```sh
sh tests/run.sh          # full suite, about 7 minutes
sh tests/run.sh --fast   # skips the slowest process tests, under 90 seconds
```

- The full suite is the default and the one CI runs on every pull request (Python 3.9 and the current 3.x). A pull request needs it green.
- `--fast` is for quick feedback while you work. At the end it lists the modules it skipped; run the full suite before you open a pull request.
- The run prints a sign of life at least every 20 seconds, so a long test does not look like a hang. `SLICKFAB_TEST_HEARTBEAT=<seconds>` changes the interval.

## Changing a step or a role

Steps live in `skills/<name>/SKILL.md`, roles in `agents/<name>.md`.

- **Rule blocks are frozen.** The rules of a step stand between `<!-- regel:NAME -->` and `<!-- /regel:NAME -->`. `tests/rules_golden.py` compares them character by character with `tests/golden/rules.md`, so every change to a rule turns the suite red. If the change is intended, rewrite the reference with `python3 tests/rules_golden.py --update` and commit `tests/golden/rules.md` with it. The reviewer reads the diff of the reference.
- **Contract blocks are copies.** Blocks between `<!-- vertrag:NAME -->` markers repeat `tracker/linear.md` and `docs/project-config.md` word for word. Change the source and every copy; `tests/test_contract_blocks.py` compares them.
- **Run a mutation probe on your own change.** Break the behaviour you added (flip a condition, change a constant, delete the new sentence) and check that a test turns red. If nothing turns red, the test is missing. The review step (`/slickfab:review`) does the same, and a surviving mutation is a finding.

## Feature dossiers

Every feature has a dossier in `docs/features/<slug>.md`; the template is `docs/features/_TEMPLATE.md`.

- New feature: a new dossier with the original request in plain words, the decisions (and the rejected alternatives), where the code lives and how to test it.
- Change or bug fix: a line in the dossier's history (symptom, cause, fix).

## No private references

`tests/test_public_scrub.py` searches every tracked file, and every file name, for private values: names, addresses, internal tracker IDs, private paths. Use neutral examples such as `EX-123`, `example@example.com` and `<path-to-slickfab>`.

The same patterns apply to the texts around your change. The CI check `Public scrub` (`.github/workflows/public-scrub.yml`, script `tests/check_public_texts.py`) looks at the branch name, every commit message of the pull request, and the PR title and text. It names the pattern and the place (for example `Commit 1a2b3c4d5e6f, Zeile 3`), never the match. To fix it, reword the commit message (`git rebase -i`, then `git push --force-with-lease`), edit the PR title or text, or push the branch again under a neutral name. A red run on `main` is for the maintainer; do not rewrite the history of `main`. An invalid commit range is red as well. In CI the script reads the PR texts from the event file, not from step `env`, because GitHub prints a step's `env` values in its log.

## Git hooks

The repo uses the slickrails hooks in `.githooks/`; `git config core.hooksPath .githooks` turns them on. Their checks come from `.slickrails/config.sh`.

- pre-commit blocks `.env` files and scans the staged changes for secrets.
- commit-msg asks larger commits for a body that says why and what.
- pre-push runs the full suite and an AI review of the outgoing diff with your local `claude` CLI.

Do not bypass a hook. If one is red, fix what it found.

## Pull requests

- Keep them small (under about 800 changed lines); the PR size check enforces this.
- Every behaviour change comes with a test that was red before the change and green after it.
- The pull request template (`.github/PULL_REQUEST_TEMPLATE.md`) asks for why, what and how you tested it.
- Steps, roles and user docs (`README.md`, `docs/*.md`) are written in English; `README.de.md` is the German README. The development record is German: the feature dossiers in `docs/features/`, the research notes in `docs/research/` and most test docstrings. Code comments and tests follow the language of the file you are changing.

## Reporting problems

- A bug or a step that did not follow its own rules: open an issue.
- A security problem: see [SECURITY.md](SECURITY.md), and do not open a public issue.
