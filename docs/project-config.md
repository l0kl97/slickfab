# Project configuration `.slickfab/config`

Every repo in which slickfab steps use the tracker has a file `.slickfab/config` in the repo root. It says where specs and tickets live and which commands run the checks. It is checked in and holds no credentials.

This file is the source. The steps carry the parts they need verbatim in their `SKILL.md` (blocks `<!-- vertrag:config-… -->`); `tests/test_contract_blocks.py` checks that the copies are identical.

## Format

<!-- vertrag:config-format -->
`.slickfab/config` in the repo root: one line per value, `KEY="value"`. Blank lines and lines starting with `#` do not count.

```sh
# slickfab: project configuration
TRACKER="linear"
TRACKER_TEAM="Example"
TRACKER_PROJECT="Example"
# Check commands, only without slickrails (otherwise the ones from .slickrails/config.sh apply)
CHECK_TYPECHECK="npm run typecheck"
CHECK_TEST="npm test"
CHECK_LINT=""
```

| Key | Required | Meaning |
|---|---|---|
| `TRACKER=` | yes | Which tracker contract applies. Currently only `linear`. |
| `TRACKER_TEAM=` | yes | Name or key of the Linear team. |
| `TRACKER_PROJECT=` | yes | Name of the Linear project that holds specs and tickets. |
| `CHECK_TYPECHECK=` | no | Type check; empty = does not exist. |
| `CHECK_TEST=` | yes, without slickrails | All tests; empty = does not exist (then every step that is supposed to check says that it cannot). |
| `CHECK_LINT=` | no | Lint; empty = does not exist. |
| `REQUESTED_BY=` | no | `REQUESTED_BY="true"` adds a `Requested-by: <GitHub-Login>` trailer to each implementation commit and the same line to the PR body. Use the login of the person who approved or commissioned the work, or `unknown` if it cannot be confirmed. Default: off. |

The file is read as text, not executed as a shell script (no `source`), so that a configuration cannot inject code.

Answer in the user's language.
<!-- /vertrag:config-format -->

## Check commands with slickrails

<!-- vertrag:config-slickrails -->
If the repo has `.slickrails/config.sh`, the check commands come from there: the non-empty values of `CHECK_TYPECHECK`, `CHECK_TEST` and `CHECK_LINT`. slickrails itself writes only `CHECK_TYPECHECK` and `CHECK_TEST` of these; `CHECK_LINT` is a slickfab key and counts here only if someone adds it to `.slickrails/config.sh`. slickrails' own `CHECK_LINT_STAGED` (pre-commit, staged files), `CHECK_SESSION` (Stop hook) and switches such as `CHECK_PREPUSH_REVIEW` belong to its hooks and are not run by the steps. `CHECK_*` entries in `.slickfab/config` are then not used; if they hold different values, the step names the contradiction once and follows slickrails. `.slickrails/config.sh` is also read only as text.

Answer in the user's language.
<!-- /vertrag:config-slickrails -->

`runtime/herdr/slickfab-worktree` reads `CHECK_TYPECHECK`, `CHECK_TEST` and the optional `SLICKRAILS_EXTRA_PATH` as text from `.slickrails/config.sh`. For the dependency installation, the baseline, the dispatcher's post-merge check and the test-count comparison, it sets `SLICKRAILS_EXTRA_PATH` in the environment when configured and calls `slickrails_path` from `.slickrails/env.sh` in the checkout root with the check commands it will run. If `env.sh` is missing, it logs the fallback and prepends the colon-separated directories from `SLICKRAILS_EXTRA_PATH` to `PATH` when the value is non-empty. `env.sh` and `slickrails_path` run in a subshell that only hands back the finished `PATH`: if `env.sh` exits the shell (even with exit code 0) or the `PATH` comes back empty, the step fails instead of skipping the command. With `--check <command>` (the dispatcher creates its debug worktree on a red main with `--check true`) it reads neither file and runs the command as given, so a broken `config.sh` or `env.sh` cannot block the debugger.

When both Bash guards are enabled, Git commands for `reviewer`, `verifier` and `retro` that use `git -c core.hooksPath=/dev/null`, such as `git -c core.hooksPath=/dev/null status --short`, require slickrails 1.8.2 or later.

## Single test files for the checking roles

`reviewer`, `verifier` and `retro` may run the check commands exactly as the server's default branch states them. In Node projects they may also append single test files to `CHECK_TEST`: with `CHECK_TEST="npx vitest run"`, the Bash guard accepts `npx vitest run src/a.test.ts src/b.test.ts`. This needs a `CHECK_TEST` that is one command (no `&&`) and starts with `npx`, `npm`, `pnpm` or `yarn`; the other `CHECK_*` commands take no extra words. Every extra word must be an existing JavaScript or TypeScript test file in the session's worktree (`*.test.*`, `*.spec.*` or under `__tests__/`), written as a plain relative path (letters, digits and `_ @ + . / -`). Options, `..`, absolute paths, placeholders, redirects, pipes and variables in front stay blocked, and only `&&` may join commands.

The same guard refuses a script for `node`, `sh`, `bash` or `python3` whose resolved path goes through a `node_modules` folder, such as `node node_modules/vitest/vitest.mjs`.

## When the configuration is missing

<!-- vertrag:config-fehlt -->
If `.slickfab/config` is missing, a required value is missing, or `TRACKER=` names an unknown tracker, the step reports exactly that (which file, which key) and stops at the point where it would need the tracker. It writes no plan, ledger or state file and no ticket list into the repo as a substitute; whatever it has already worked out, it shows in the chat.

Exception `implement`: If `.slickfab/config` is missing entirely, implement takes the ticket as text (manual mode without a tracker) instead of stopping. It runs every other part of the step as written and names each tracker step in the result as “not run (no tracker)”. If the file exists, the first paragraph applies to a missing value or an unknown tracker, and the contract “access” applies to an unreachable tracker: report and stop. Without a ticket as text, the first paragraph applies as well.

It offers to create `.slickfab/config` and shows the content with the values it found in the repo or in the tracker. The file is created only once the human has confirmed team and project.

Answer in the user's language.
<!-- /vertrag:config-fehlt -->
