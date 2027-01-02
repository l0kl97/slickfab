# Autopilot setup

The autopilot is built but not yet live (see `docs/operating-modes.md`, section "Autopilot"). This page describes how to set it up: the commands, the factory configuration with every field, and where the dispatcher keeps its state. It needs [Herdr](https://herdr.dev/), `gh` signed in, and a Linear API key.

It also needs the Linear GitHub integration with its automation that moves an issue to `Done` when its pull request is merged. The dispatcher never sets `Done` itself, with one exception: in a public repository, where the pull request names no ticket (see [Branch names and public repositories](#branch-names-and-public-repositories)). If a pull request has been merged for more than ten minutes and its ticket is still open, the ticket gets `slickfab:needs-human` ("PR merged, ticket still open: check the Linear-GitHub automation").

## Commands

```
runtime/herdr/slickfab-dispatch tick  [--dry-run] [--config <factory.json>]
runtime/herdr/slickfab-dispatch watch [--dry-run] [--interval <sec>] [--config <factory.json>]
runtime/herdr/slickfab-dispatch status [--config <factory.json>]
```

- **tick:** takes the lock file, reads everything (Herdr terminals, the Linear issues of each enabled project, GitHub), asks `decide()` and carries out every action. Every planned action appears as `PLAN {json}` on stdout and in the log. `--dry-run` stops after the plans: no call that changes Linear, Herdr, Git or GitHub, no bookkeeping.
- **watch:** a tick at start, after every Herdr event of the dispatcher's terminals (events within 2 s are merged) and at the latest every `--interval` seconds (default 300).
- **status:** one screen per enabled project, see "Status screen" below. It only reads: no lock file, no bookkeeping, no log line, no action, so it can run next to `watch`.
- **Exit codes:** 0 ok · 1 read error, nothing carried out · 2 wrong call or configuration, nothing done · 3 single actions failed (their ticket gets `slickfab:needs-human`) · 75 another tick holds the lock file.

Try it with `--dry-run` first and read the plans before you let it act.

## Factory configuration

The factory configuration lives privately with the operator, never in a repo: `~/.config/slickfab/factory.json` (another path: `--config` or the environment variable `SLICKFAB_FACTORY`). The Linear API key is never in it, only the path to the key file.

Example without real values:

```json
{
  "assignee": "dispatch-user@example.com",
  "linear_key_file": "~/.config/slickfab/linear-key",
  "state_dir": "~/.local/state/slickfab",
  "worktree_root": "~/.herdr/worktrees",
  "timeout": 30,
  "pr_comment_authors": ["github-login"],
  "projects": {
    "example": {
      "enabled": false,
      "auto_merge": false,
      "max_parallel": 3,
      "linear_project": "Example",
      "repo": "~/code/example",
      "github": "owner/example",
      "github_ci": "use",
      "max_cost_per_ticket": {"S": 5, "M": 15, "L": 15},
      "space": "-"
    }
  }
}
```

### Top-level fields

| Field | Required | Meaning |
|---|---|---|
| `assignee` | yes | Email of the Linear user the dispatcher works as. Tickets assigned to it are its work; its comments count as the dispatcher's own. |
| `linear_key_file` | yes | Path to the file holding the Linear API key. The key itself never goes into this configuration. |
| `state_dir` | yes | Folder for lock file, log and bookkeeping (see below). Never inside a repo. |
| `projects` | yes | The projects, by name (letters, digits, `.` `_` `:` `-`). Must not be empty. |
| `worktree_root` | no | Root of all worktrees, default `~/.herdr/worktrees`. Always passed as `--root` to `slickfab-worktree`; worktrees live under `<worktree_root>/<repo folder name>/<name>`. |
| `timeout` | no | Seconds per external call, more than 0 and at most 600, default 30. |
| `pr_comment_authors` | no | GitHub logins whose pull request comments the dispatcher takes into account, default `[]` (none). Only from here, never from ticket data: a comment is no credential. |
| `linear_api` | no | Linear API address; only `https://`, for tests also `http://127.0.0.1` or `http://localhost`. |

### Fields per project

| Field | Required | Meaning |
|---|---|---|
| `enabled` | yes | `true` or `false`, no default. Only enabled projects are touched; for disabled ones the other fields are not checked. |
| `linear_project` | if enabled | Name of the Linear project that holds specs and tickets. |
| `repo` | if enabled | Existing folder: the main checkout of the repo. |
| `github` | if enabled | GitHub repo as `owner/name`. |
| `auto_merge` | no | `true` or `false`, default `false`. Auto-merge requires size `S` and an unqualified `MERGE` with `SLICKFAB-RISK: LOW` for the current PR head. With `github_ci: "use"`, it also requires green PR CI. `door:one-way`, sensitive paths and tickets you previously reviewed require a human. In-repository PRs into the default branch are eligible. A tick carries out merges first. |
| `max_parallel` | no | How many tickets are worked on at the same time in this project, a number from 1, default 3. Debug, retro and verify come on top, at most one each. |
| `space` | no | Herdr space ID, or `-` for no space (default `-`). |
| `github_ci` | no | `use` (default: GitHub checks count) or `ignore`. |
| `max_cost_per_ticket` | no | Cost cap per ticket in USD, by size: an object with any of `S`, `M`, `L`, each a number above 0. Without it (or without the ticket's size in it) there is no cap. Recommended: `{"S": 5, "M": 15, "L": 15}`. See "Costs and cost cap" below. |

**`github_ci: "ignore"`.** The dispatcher skips GitHub checks for both rework and auto-merge. The main branch uses the local post-merge check. Caution: `ignore` also switches off the server-side brakes such as the secret scan (gitleaks) and the dependency audit; then only the local pre-push hook is left.

For a ticket with a `lane:*` label, the dispatcher runs `slickfab-lane` before it starts or restarts the reviewer and appends the result to the reviewer's task. If the measurement fails, the reviewer starts anyway and is told that the result is missing; the review step then asks for an Opus review.

Create the GitHub labels `risk:low` and `risk:high` in each enabled repository and grant the dispatcher permission to edit PR labels. It updates the label after review, including while PR CI is pending. If the update fails, the ticket goes to a human, with any existing escalation reason included.

If a field is missing or wrong, a tick does nothing, names every wrong field and ends with exit code 2.

## Costs and cost cap

The dispatcher counts what each role run costs and adds it up per ticket. The source is the status line file of the role's Herdr terminal, `~/.config/studio-board/sessions/<terminal>.json`, field `cost.total_cost_usd`: the running total of that Claude Code session, the same file the context guard reads. Roles run as interactive sessions, so there is no `claude -p` result to read. Each tick reads the file of every dispatcher terminal and keeps the highest value per terminal in `bookkeeping.json` (a smaller value read later, for example after a new session in the same terminal, never lowers it) before it carries out any action, so the total survives when a terminal or worktree is cleaned up. Implementer, reviewer and rework rounds of a ticket all count.

A missing cost never counts as 0. If a finished or dead role terminal has no readable file or value, its run is booked as unknown, and the ticket shows "Kosten unbekannt" with the known part and the number of runs without a value. A terminal that is still working without a file is not booked yet.

With `max_cost_per_ticket` set for the ticket's size, a ticket whose known costs are above the cap gets no further role; it gets `slickfab:needs-human` with the amounts as reason. Exactly at the cap it goes on. If some costs are unknown, the cap cannot be checked, and the ticket also goes to a human. A role that is already running is not stopped; the ticket halts once it is parked. This also holds while a reviewer is still working or after its `MERGE` verdict: a ticket over the cap is not marked `slickfab:ready`. A ticket that already waits with `slickfab:ready` keeps waiting for you; only a new comment that would start a role brings the cap into play. To let a parked ticket go on, raise `max_cost_per_ticket` for its size in the factory configuration, or take the ticket on by hand; removing `slickfab:needs-human` alone is not enough, because the next tick parks it again. Without the setting, nothing changes. Without the status line file, set no cap: every ticket would stop after its first role.

## Status screen

`slickfab-dispatch status` reads the same state as a tick (Linear, Herdr, GitHub, bookkeeping) and prints one block per enabled project. Example (the labels are German, like the log):

```
Projekt example
  Laufend:
    EX-1 · implementer · t1 · seit 1 h 30 min · 1.50 USD
  Hängt:
    EX-2 · implementer · t2 · wartet auf eine Berechtigung · seit 5 min · Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)
    EX-5 · reviewer · t5 · Agent-Prozess weg, kein Bericht · 3.10 USD
  Beim Menschen (needs-human):
    EX-3 · In Review · 2.00 USD
  Nachbesserung (rework):
    keine
  Kosten je offenem Ticket:
    EX-1 · 1.50 USD
    EX-2 · Kosten unbekannt (bekannt: 0.00 USD, Läufe ohne Angabe: 1)
    EX-3 · 2.00 USD
    EX-5 · 3.10 USD
  Letzte Aktion mit Fehler:
    2026-12-11 17:00:00 · label EX-9 · Linear: keine Rechte
```

- `Laufend` (running): the current dispatcher terminal of a ticket, spec or project role that is working, with the time since it started and the cost of its ticket. Only the youngest terminal per ticket and role counts. The tick looks at the youngest terminal of a ticket across all roles, so `status` can also show an older role of the same ticket, for example a gone implementer next to a younger reviewer; finished terminals (`done`, `idle`) are not listed, the next tick takes them up.
- `Hängt` (stuck): a terminal that waits for a permission (the dispatcher never answers one), or whose agent is gone without a report (the next tick restarts it once, then hands it to a human). A gone agent of a closed ticket is not listed.
- `Beim Menschen` and `Nachbesserung`: every open ticket with `slickfab:needs-human` or `slickfab:rework`, with its Linear status and cost.
- `Kosten je offenem Ticket`: every open ticket with a booked cost; the costs of running roles are read live and added, but not booked. A missing cost is shown as `Kosten unbekannt`, never as 0. A ticket without any booking says `noch keine Kosten gebucht`.
- `Letzte Aktion mit Fehler`: the newest `gescheitert:` line of this project in the last 1 MiB of `dispatch.log`. After a log rotation, older failures are in the rotated file.

Exit codes: 0 shown · 1 read error, nothing shown · 2 wrong call or configuration.

## Running watch as a service

`watch` is meant to run all the time. On macOS, launchd starts it at login and starts it again after a crash. Run it as a LaunchAgent of your own user, not as a system daemon: the dispatcher needs your Herdr session, `gh` sign-in and home folder.

Before you load it, run `slickfab-dispatch tick --dry-run` and `slickfab-dispatch status` by hand once; both must work without errors.

Save this as `~/Library/LaunchAgents/dev.slickfab.dispatch.plist` and replace `/Users/you` and the paths with your own (launchd does not expand `~`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>dev.slickfab.dispatch</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>/Users/you/code/slickfab/runtime/herdr/slickfab-dispatch</string>
    <string>watch</string>
    <string>--config</string>
    <string>/Users/you/.config/slickfab/factory.json</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>/Users/you/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>ThrottleInterval</key>
  <integer>60</integer>
  <key>StandardOutPath</key>
  <string>/dev/null</string>
  <key>StandardErrorPath</key>
  <string>/dev/null</string>
</dict>
</plist>
```

- **PATH:** launchd starts with a minimal `PATH`. It must contain `hc`, `gh`, `git` and `claude`; check with `command -v hc gh git claude` in your shell.
- **Start, stop, look:** `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/dev.slickfab.dispatch.plist` starts it; `launchctl bootout gui/$(id -u)/dev.slickfab.dispatch` stops it; `launchctl print gui/$(id -u)/dev.slickfab.dispatch` shows whether it runs and its last exit code.
- **Restart after a crash:** `KeepAlive` makes launchd start `watch` again whenever it ends, at most once per `ThrottleInterval` (60 seconds). A tick that fails does not end `watch`; it is logged and the next tick follows. If `watch` is killed in the middle of a tick, the system frees the lock file, and the next tick reads the state fresh; the costs are already booked before any action. To pause the autopilot, use `bootout`: killing the process only makes launchd start it again.
- **Output:** what a tick writes to stdout and stderr is also in `dispatch.log`, so launchd's own output goes to `/dev/null`. `watch` writes its own messages there too, next to stderr: `tick mit unerwartetem Fehler beendet`, the notes about `hc events` (`hc events nicht startbar`, `hc events beendet`) and `watch abgestürzt: <error>` when `watch` itself ends with an error (launchd then starts it again). Only an error before the state folder is known (for example a broken factory configuration or an unreadable `state_dir`) does not reach the log. If `dispatch.log` stops growing, run `slickfab-dispatch status` or `tick --dry-run` by hand, or run `watch` in a terminal: they print the error. Do not point launchd's output at a file: launchd keeps the file open, so newsyslog cannot rotate it.

### Log rotation

`dispatch.log` grows with every tick. The dispatcher opens it anew for every line, so the file can simply be renamed: the next line creates a new `dispatch.log`. macOS rotates it with `newsyslog`. Create `/etc/newsyslog.d/slickfab.conf` (with `sudo`), again with your own path and user:

```
# logfilename                                  [owner:group]  mode count size(KB) when flags
/Users/you/.local/state/slickfab/dispatch.log  you:staff      644  7     10240    *    NJ
```

This keeps seven old files of at most 10 MB each, compressed with bzip2 (`J`). The flag `N` is required: without it, newsyslog sends a signal to the system log daemon after rotating. `sudo newsyslog -nv` shows what it would do. The bookkeeping (`bookkeeping.json`) is not a log: never rotate or delete it, it holds the booked costs.

## Branch names and public repositories

In a private repository, branch and worktree carry the ticket ID in lower case, and the dispatcher finds the pull request through that branch name. In a public repository, no ticket ID may appear in public text. There the name is `fab-` plus the first 10 hex characters of sha256 over the project name (its key under `projects`) and the ticket ID, and the implementer's task asks for commits, pull request title and text without the ID. The link between the two is the branch name and the comment with the pull request link on the ticket. If the visibility cannot be read, the repository counts as public.

The dispatcher looks for the pull request and the worktree under both names, so a repository that becomes public or private in the middle of a ticket keeps its one worktree. Two open pull requests under both names go to you (`slickfab:needs-human`): close one of them. Renaming a project in the configuration changes its `fab-…` names, so let open tickets finish first.

Without the ID, the Linear GitHub integration cannot match the merge to the ticket. So in a public repository the dispatcher sets the ticket to `Done` itself, ten minutes after GitHub reports the merge of the ticket's pull request into the default branch (never a fork's). So far this is tested only against a simulated Linear, not the real one; the real check comes with the first supervised run. It does so only while the ticket is in `In Review`, whatever its slickfab label (the label stays, and the log names it), and only once per pull request: if you change the status or reopen the ticket, it stays as you set it. If another pull request of the ticket is still open, or the repository has more than 100 open ones, the ticket goes to you instead. If setting `Done` fails, you get a `MENSCH:` line, a comment and `slickfab:needs-human`; every tick tries again. Verify starts one tick after the last `Done`.

The hash is not a secret: ticket IDs are short, and anyone who knows the project name can try them out. The only goal is that no ID stands in the public text.

## Check commands

The baseline of a new worktree and the post-merge check of the main branch both run through `runtime/herdr/slickfab-worktree`. It takes the check commands `CHECK_TYPECHECK` and `CHECK_TEST` from the repo's `.slickrails/config.sh` (see `docs/project-config.md`). A red post-merge check makes the dispatcher start a debugger. If a post-merge check ends without a result, the next tick runs it again.

To catch silently skipped tests, a new worktree's test count is compared with the main checkout. Only the test command runs again there, not the typecheck. If the main checkout reports no test count while the worktree does, the reference is broken: the dispatcher then creates the worktree with `--no-compare` and notes that on the ticket. The implementer's own baseline runs on top of this on purpose. Files ignored by Git inside a worktree are throwaway; removing the worktree does not keep them.

A tick reads at most 2000 Linear issues per project; with more, it stops with a read error and carries out nothing.

## State

Everything the dispatcher keeps lives in `state_dir`, never in a repo:

- `dispatch.lock`: only one tick at a time.
- `dispatch.log`: every plan and every action (rotation: "Log rotation" above).
- `bookkeeping.json`: per project the last checked and debugged commit of the main branch, when the last retro ran, which specs are verified for which child tickets, for which merged pull request a ticket was set to `Done` (`done_prs`, public repositories only), and the cost of each role terminal per ticket (`costs`). A new fix ticket under a verified spec starts one more verify once all its tickets are closed.

Linear stays the single source of truth for plan and ticket state; the bookkeeping only remembers what Linear cannot hold.

## Releasing a parked ticket

A ticket with `slickfab:needs-human` stays parked until you release it. Removing the label alone is not enough: the agent's old `BLOCKED` report is still the last word of its terminal and parks the ticket again. To release it: write your decision as a comment on the ticket, close the agent's Herdr terminal, remove its worktree with `slickfab-worktree rm <name>` (the ticket ID in lower case, or the `fab-…` name in a public repository), set the ticket to `Todo`, and only then remove the label. The next tick starts a fresh implementer that reads your comment.
