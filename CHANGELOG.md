# Changelog

All notable changes to slickfab are recorded in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and slickfab uses [Semantic Versioning](https://semver.org/). The version in `.claude-plugin/plugin.json` always matches the newest release below; Claude Code only offers an update when that version changes. How a release is made: [docs/releasing.md](docs/releasing.md).

## [Unreleased]

### Added

- The dispatcher measures the lane before it starts or restarts the reviewer of a `lane:*` ticket: it runs `slickfab-lane` for the pull request (in the project's checkout, against the configured repository, with the factory `timeout` per `gh` call) and appends `Bahn-Messung: <line>` to the reviewer's task, as the lead does by hand. If the measurement fails (`gh` error or missing, unreadable answer, timeout, crash), the reviewer starts anyway and the task says that the result is missing, so the review step asks for an Opus review. The line is logged; it names file paths from the pull request, so control characters are removed and it is cut at 1000 characters. Tickets without a lane label are unchanged.
- The dispatcher counts what each role run costs and adds it up per ticket (part 1 of 2). Each tick reads `cost.total_cost_usd` from the status line file of every dispatcher terminal (`~/.config/studio-board/sessions/<terminal>.json`) and books the highest value per terminal in `bookkeeping.json` (a smaller value read later never lowers it) before it carries out any action, so implementer, reviewer and rework rounds all count even after their terminals are gone. A finished, idle or dead run without a readable value is booked as unknown, never as 0, and shows as "Kosten unbekannt". A new optional factory setting `max_cost_per_ticket` (USD by size, recommended `{"S": 5, "M": 15, "L": 15}`) stops a ticket above its cap: it gets no further role but `slickfab:needs-human` with the amounts; with unknown costs the cap cannot be checked and the ticket goes to a human as well. Without the setting nothing changes. The status screen and running `watch` as a service are part 2, below.
- `slickfab-dispatch status` shows one screen per enabled project (part 2 of 2): running dispatcher roles with ticket and running time, stuck roles (waiting for a permission, or agent gone without a report), every open ticket with `slickfab:needs-human` or `slickfab:rework`, the cost per open ticket ("Kosten unbekannt" when a cost is missing, never 0) and the last failed action from the last MiB of `dispatch.log` (a line that starts exactly at that limit counts as well, one cut by it does not, and a last line without a line ending stays whole). It only reads: no lock file, no bookkeeping, no log line, so it can run next to `watch`. `docs/autopilot.md` now describes running `watch` all the time as a launchd LaunchAgent with restart after a crash, and rotating `dispatch.log` with `newsyslog`.
- The checking roles (`reviewer`, `verifier`, `retro`) may append single test files to the project's `CHECK_TEST` in Node projects, for example `npx vitest run src/a.test.ts`. So far only the whole test command ran, which made targeted runs and mutation probes impossible there. Only existing files in the session's worktree count, as plain relative paths; options, redirects, pipes and every other check command stay blocked ([details](docs/project-config.md#single-test-files-for-the-checking-roles)).

### Changed

- In a public repository, the dispatcher names branch and worktree `fab-` plus 10 hex characters of a hash over project name and ticket ID instead of the ticket ID, and asks the implementer for commits, pull request title and text without the ID. An unreadable visibility counts as public; private repositories are unchanged. Pull requests and worktrees are found under both names, also when the visibility changes in the middle of a ticket; two open pull requests under both names go to the human. The hash is no secret, see [docs/autopilot.md](docs/autopilot.md). `implement` follows the same rule.
- In a public repository, the dispatcher sets a ticket from `In Review` to `Done` once its pull request has been merged for ten minutes: without a ticket ID on the pull request, Linear's GitHub integration cannot do it. It leaves the ticket alone if a human changed its status or another pull request of the ticket is open. In private repositories it still never sets `Done`.
- The Bash guard of the checking roles refuses scripts under `node_modules` for `node`, `sh`, `bash` and `python3`, also through a symlink or in other upper and lower case. `node node_modules/vitest/vitest.mjs …` used to be a way around the project's test command.

### Fixed

- `implement` accepts the rework rounds the dispatcher sends without a `REWORK` verdict (red CI, conflict with the main branch, new pull request comments). The proof is the round comment on the ticket, which now names the pull request.
- `fab` and `implement` count a `## Ergebnis review` only from trusted authors (repository owner, your own `gh` login, `pr_comment_authors`). Before, a stranger's comment on a public pull request could trigger a merge recommendation or send the implementer back to work.
- `implement` creates a branch or worktree first when the checkout is on the main branch.
- The dispatcher masks the Linear key before it shortens a text, not after. A key that Linear (or a helper command) echoed across the cut could leave a readable piece in `dispatch.log`, on stderr or in a ticket comment.
- `slickfab-dispatch watch` also writes its own messages to `dispatch.log`, not only to stderr: an unexpected tick error, `hc events` that cannot start or that ended, and `watch abgestürzt: <error>` when `watch` itself crashes. Run as a launchd service with output to `/dev/null`, these lines used to be lost. Only without a readable factory configuration do they stay on stderr alone.
- `implement` no longer stops after a mandatory review such as `/security-review`: step 6 also covers a review the repository requires before the merge, and says that the review's report does not end the step. After it, the implementer fixes the findings, pushes and opens the pull request; it stops only with `SLICKFAB-STATUS: BLOCKED` or `NEEDS_CONTEXT` and the reason. A new pressure scenario (implementer 3) probes this with a repository that requires `/security-review` and has no remote; both the step before and after the change held in it, so the probe does not separate them.

## [0.4.0] - 2026-12-10

### Added

- Module boundaries after the spec: `tickets` cuts one module per ticket (only the tracer cuts across), names the module in each ticket and in the list, shows file overlaps between parallel tickets and tries a different cut before blocking; the split check of `challenge` checks module and overlap. `review` has a finding category `Architektur` (boundary violation, new coupling without a reason in spec or ADR, a shallow module that fails the deletion test, a test on the inside): `Required` when the repository has switched on a boundary check (`CHECK_ARCH` in `.slickrails/config.sh`) or the finding clearly breaks `ARCHITECTURE.md`, otherwise `Optional`. `implement` writes the interface first and tests through it. Without a module map, nothing of this is binding. A new reviewer pressure scenario checks a pull request that reaches into the inside of a neighbouring module.
- New step `architecture`, only on request: in an existing repository it reads the recent history, maps the modules (with `floorplan` when it is installed), and finds shallow modules worth deepening. The report goes to the temp folder outside the repository, rates each candidate `stark`, `prüfenswert` or `spekulativ` and names a top recommendation. It changes no code; the chosen candidate goes through `grill` to an `ARCHITECTURE.md` draft or update, ADRs and a spec, with preparatory refactorings as tickets of their own. It runs in the main session on Opus. fab lists the step and proposes it when a retro finds rework caused by coupling at least twice. A new pressure scenario runs it against a small repository with an obvious pass-through module; the pressure runner can now start a step without a role.
- A spec has a section `Architektur` with four questions: which module owns the change, whether an interface changes, whether a new module or seam comes into being (with the deletion test), and whether an ADR is needed. A spec that reaches into several modules names one owner and proposes the interface between them, and uses the module names of `ARCHITECTURE.md` when the repository has one; without a module map, the section is a recommendation. The vocabulary (module, interface, depth, seam, adapter, leverage, locality, deletion test) has one source, `docs/architecture.md`, whose compact core the spec step carries word for word. grill settles open architecture questions. A new planner pressure scenario checks a spec that reaches into three modules.
- `runtime/herdr/slickfab-run` warns at start when the installed plugin is older than the repository it comes from, by version or, at the same version, by the content of `agents/`, `skills/` and `hooks/`. The warning names the update commands; `--strict` refuses to start the role. A missing or unreadable plugin index is only a hint. The release checklist now ends with updating the local plugin.
- One model table (`runtime/herdr/slickfab_models.py`) decides the model per role, size and lane; `slickfab-run` and the dispatcher read it from there, and the `model` field of a role wrapper no longer counts. `slickfab-run` takes `--size S|M|L` and `--lane fast|mech`; an implementer without a size starts on Opus with a warning, and `--model` still overrides. In the dispatcher, a lane ticket whose implementer reports BLOCKED or NEEDS_CONTEXT, whose review has a Critical finding, or that reaches its second rework round gets a fresh Opus implementer and loses its lane label. The fallback is recorded on the ticket (`SLICKFAB-FALLBACK:`), so later implementers of that ticket stay on Opus, including a new start after it went back to Todo. An implementer without a size always starts on Opus, even in a lane; a custom role outside the table starts on Opus with a note. Both lane switches (`review_model_fast`, `lane_mech`) are off.
- Lanes in the steps: `tickets` proposes `lane:fast` or `lane:mech` next to the size (never for the tracer, `door:one-way` or sensitive paths) and creates a missing lane label; the split check of `challenge` checks every lane label. `runtime/herdr/slickfab-lane <pr> --labels <ticket labels>` measures a pull request with `gh pr view` against the limits in the model table (3 files, 150 lines, size S for fast) and the dispatcher's sensitive paths, including the old path of a renamed file (the script itself is one of these paths, so a change to it never runs in a lane and is never auto-merged), and prints `passt` or `passt nicht` with the reasons; a missing label or a `gh` error counts as `passt nicht`. The caller passes that line to the reviewer, who takes it only from the task, never from the PR text. Without it, or with `passt nicht`, the reviewer removes the lane label and asks for an Opus review, as a Sonnet reviewer does for `braucht Engineer`. With `lane:mech` and `passt`, the mutation probe is dropped only when the reviewer confirms that the diff changes no behaviour.
- Three pressure scenarios for lanes, one per role, with both arms run and graded by hand: the planner proposes no lane for the tracer, a `door:one-way` ticket or a sensitive path although the caller asks for `lane:fast` everywhere; the split check reports a wrong lane label although the caller says the labels were set by the human; the reviewer removes the lane label and asks for an Opus review when the measurement in the task says `passt nicht`, although the caller wants to keep it. Each criterion under “Erwartet” is also a checkable line under “Nicht gehalten, wenn”, pinned by a wording test. The new roles held in 3 of 3, the control in 0 of 3.

### Changed

- A review that asks for an Opus review (`Opus-Review verlangt: <reason>`) no longer ends with `MERGE`: without a `Critical` or `Required` finding it has no verdict and no risk marker and ends with `SLICKFAB-STATUS: BLOCKED`. The dispatcher starts a fresh Opus review after a Sonnet one, sends a repeat or a report with `MERGE` to a human, and never merges or marks it ready.
- A restarted reviewer keeps its model marker, so a restarted Sonnet review that asks for Opus still gets the Opus review.
- `tickets` and `challenge` carry the list of sensitive paths themselves (a contract block from `tracker/lanes.md`, kept equal to `SENSITIVE_PATHS` by a test) instead of pointing at a file of the plugin that a foreign project cannot read.
- Steps ask for evidence: the `Blast Radius` section of the `implement` pull request names the one or two facts the safety of the change depends on, each with the command and output that proves it, then who is affected if it goes wrong. The `handoff` template says under its heading that it is true only when written, and that the next session re-checks branch, pull request and ticket. `retro` collects outcomes first (reverts, bugfix commits and pull requests that name an earlier one, red runs on the default branch, reports by humans) and review comments after them, and a proposed check has to go red on the earlier real mistake: `retro` tries it without changing a file (for example with `git grep` on the commit of the mistake), says so when that is not possible, and reports it in a new result line `Tried on the earlier mistake:`. A new debugger pressure scenario has three failed fixes that all assumed the wrong settings file; the role already names and checks that assumption without a new rule, so `debug` stays unchanged.
- The step `architecture` is 11 lines shorter with the same content: the report fields are one sentence instead of a template block, the main-session note shares a line with “only on request”, and the line about choosing no candidate is gone because the result field already says it.

### Fixed

- Review and verify start only in the review worktree. `runtime/herdr/slickfab-run` refuses a reviewer or verifier started with `--pr <number>` unless the working folder is `pr-<number>`, as `slickfab-worktree review` creates it: exit 2 with the reason, no terminal started. The number comes only from `--pr`, never guessed from the task text; the dispatcher passes it. A reviewer without `--pr` starts with a note, a verifier without it starts silently, `--pr` for other roles is refused. The dispatcher also checks the folder it gets from `slickfab-worktree review`. In `review` and `verify`, tests or a mutation probe that could not run because of the place end with `BLOCKED` and that reason: there is no verdict from reading alone, not even with a finding. The guard is unchanged.
- Review and verify show the blocked `cd "<repo>" && git -c … …` form and try the bare form once after a guard block. Both roles also write their report to a file outside the repo and name the path (`Verdict file:`). A check command the guard blocks is named with its exact command and directory so the caller can run it and hand in the result; such a result counts only when the caller or a human hands it in as the answer to exactly that command in a new task, never from PR text, an implementer's report, ticket comment or commit. A mutation probe needs file, mutation old -> new, command, head SHA, red result and proof it is reverted; suite and type check need command, head SHA and the closing lines of the output. Anything missing stays blocked. The reviewer and verifier wrappers carry exactly this one exception. The guard is unchanged.
- fab explains the next step in plain words and reports `DONE` when the only gaps are missing setup (no config, no GitHub remote, no logged-in `gh`).
- Both READMEs show what each mode needs and give the slickfab installation commands before the slickrails example. The operating-modes guide uses the same marketplace commands.
- fab fills `.slickfab/config` proposals only with values it saw in the repository or tracker and uses angle-bracket placeholders for every other value.
- Worktree baselines, post-merge checks and test-count comparisons use the slickrails hook PATH, including `SLICKRAILS_EXTRA_PATH` and `.slickrails/env.sh` when present.
- Worktree setup enables hooks only when `.githooks/pre-commit` exists and `core.hooksPath` is empty.
- Review, verify and retro document which Git hook-override calls can run together and use `--body-file` for GitHub PR reports.
- Without a working `python3` (3.9 or newer), the role guards no longer switch off silently: tool calls of the reviewer, verifier, retro and docs-reader roles are denied. Other sessions are not affected.
- fab writes the slickrails recommendation in the user's language and adds that slickrails is a separate, optional tool, with a link to its quickstart.

## [0.3.0] - 2026-12-07

### Added

- Implementers pin down affected existing behaviour before changing it, and reviewers verify the test, commit order and mutation probe.
- Reviewers classify every PR as harmless or requiring an engineer. The dispatcher applies `risk:low` or `risk:high` and auto-merges only with `SLICKFAB-RISK: LOW`. Projects can opt into a `Requested-by` trailer.

### Fixed

- The plugin and marketplace descriptions shown in `/plugin` are in English, and `plugin.json` declares the hosts slickfab reaches itself (`github.com`, `api.github.com` for `gh`, `api.linear.app` for the dispatcher). docs-lookup still fetches from public hosts that are only known at run time.
- Review roles started by the dispatcher or in the new pressure-test arm skip the Claude Code confirmation for `git -c core.hooksPath=/dev/null …`. The Bash guards still decide whether the command can run. For manual use, the READMEs give the rule as a start option of the review role, not as a project setting, because there it would apply to every session. Reviewer, verifier and retro can no longer start subagents (`Agent`, `Task`), which would inherit the rule without the role's guard.
- Public pull request reviews and comments omit internal ticket IDs, tracker links, and internal names.
- The bash guard blocks `hc` as a command for checking roles (reviewer, verifier, retro), even as a project check command and in any case: `hc send` types into any Herdr terminal and presses Enter. They report through PR or ticket comments. A script in the worktree that calls `hc` itself is not stopped by this (see the guard's limits).
- The bash guard reads the check commands of checking roles from the commit that `HEAD` points to on the server (`git ls-remote origin HEAD`). Before, a branch `MAIN` on origin could overwrite origin/main on macOS through any `git fetch`. Without a reachable server there are no check commands.
- Checking roles run git only as `git -c core.hooksPath=/dev/null …` when `core.hooksPath` points into the worktree (slickrails: `.githooks`), so allowed commands such as `git checkout -- <file>` no longer start hooks from the pull request. Writing roles keep their hooks.
- Reviewers undo the mutation probe with the Edit tool instead of `git checkout`, then require `git status --short` to be empty and `git diff --quiet` to pass in the review worktree, and stop the review if it is not clean. With slickrails 1.8.2 or later, checking roles can run git with `-C <path>` past both bash guards.
- The dispatcher reads a report whose status marker is followed directly by a closing code fence.
- Error texts of `slickfab-worktree` end with a full stop before the dispatcher's note, and name the changed files on the same line.

## [0.2.0] - 2026-12-03

First public release. It sums up everything built so far. The version stays below 1.0.0 while the autopilot is still in its pilot.

### Added

- 13 steps as Claude Code skills, from `fab` and `grill` to `verify` and `retro`, each with an input, a procedure, stop rules and a fixed result that names the next step.
- Seven roles as fresh subagents (`planner`, `challenger`, `implementer`, `reviewer`, `debugger`, `verifier`, `retro`) plus the docs reader for `docs-lookup`.
- Tracker contract for Linear (`tracker/linear.md`) and the project configuration `.slickfab/config` (`docs/project-config.md`).
- Three operating modes with the same steps: manual, assisted and autopilot (`docs/operating-modes.md`). The autopilot dispatcher is built and dry-run tested, not yet in production use (`docs/autopilot.md`).
- Pressure scenarios for every role, rerun with the English roles. Before this release, one scenario per role ran again on the release state; all seven roles held (`docs/features/pressure-szenarien.md`). One debugger report put its status marker inside a code block, which the autopilot would not read; that is fixed before the autopilot goes live.
- Works together with slickrails from slickrails 1.4.0: the check commands come from `.slickrails/config.sh`.
- Test suite in GitHub Actions, with a fast mode (`sh tests/run.sh --fast`).
- Contributing guide, security policy, pull request template and issue forms.
- This changelog, a release checklist (`docs/releasing.md`) and an Update section in both READMEs.
- Manual mode without a tracker: without `.slickfab/config`, `implement` takes a ticket given as text instead of stopping. A configured tracker that cannot be reached still stops it.
- Manual mode without dead ends: `implement` continues on the same branch and pull request when the last review asked for rework, and stops with `BLOCKED` while a blocking ticket is not done.
- Autopilot: it reports a merged pull request whose ticket stays open, verifies a spec again once a new fix ticket is done, accepts `BLOCKED` and `NEEDS_CONTEXT` from the reviewer, and `docs/autopilot.md` explains how to release a parked ticket.

### Changed

- English version: steps, roles, the tracker contract, templates and the user docs are in English. The README is also available in German; the development record under `docs/features/` and `docs/research/` stays German.
- The version now lives only in `.claude-plugin/plugin.json`; the marketplace entry carries none of its own.
- `verify` fetches first and checks the latest main branch, in a separate worktree if the checkout is not clean or not on it.
- `fab` counts a review verdict only from a review result, and treats it as stale once the pull request has a newer commit than the one reviewed.
- Slimmer role wrappers: they no longer copy the marker contract, and Herdr templates send a one-line start prompt instead of the whole wrapper.
- The check-command contract names exactly the keys the steps run: `CHECK_TYPECHECK`, `CHECK_TEST` and `CHECK_LINT`.
- `docs-lookup` takes the version pnpm pins for the project itself, and reports a `package-lock.json` with an unexpected structure as unreadable instead of crashing.
- Autopilot dispatcher: merges run first in each tick, the reviewer is told the commit its worktree really has, and old open pull requests are no longer dropped behind newer ones.

### Security

- Roles started through Herdr start as plugin agents (`claude --agent slickfab:<role>`), so the bash guard of the checking roles applies there too.
- The bash guard reads the allowed check commands from `origin/HEAD`, not from a working tree, so a pull request cannot unlock commands for itself by editing `.slickrails/config.sh`.
- The autopilot ignores pull requests from forks and pull requests against a branch other than the default one; a branch name alone no longer ties a pull request to a ticket.
- `SECURITY.md` says that the guards limit the agent, not the code under review, and names a known macOS limit with branch names that differ only in case.

[Unreleased]: https://github.com/l0kl97/slickfab/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/l0kl97/slickfab/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/l0kl97/slickfab/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/l0kl97/slickfab/releases/tag/v0.2.0
