# Security policy

## Reporting a vulnerability

Please do not open a public issue for a security problem. Report it privately through GitHub's private vulnerability reporting: on the repository page, open **Security**, then **Report a vulnerability**, or go straight to <https://github.com/l0kl97/slickfab/security/advisories/new>.

Helpful in a report: what you ran, what happened, what should have happened, and the commit or release you used. A minimal repro helps most.

## Scope

slickfab runs inside Claude Code with your permissions. These parts are meant to hold a line, and a way around them is in scope:

- **The guard hooks** (`hooks/hooks.json`, `hooks/guard_start.py`). `hooks/role_bash_guard.py` lets the reviewer, verifier and retro roles run only approved programs and write only in their worktree. `hooks/docs_lookup_guard.py` lets the docs agent run nothing but its lookup script. A command that gets past them, or a guard that fails open, is a finding. The guards limit the agent, not the code under review: a pull request's tests run with your local rights, so only pull requests from trusted authors should be checked automatically. The bash guard reads the check commands from the commit that `HEAD` points to on the server (`git ls-remote`), never from local remote refs, which any fetch can overwrite. Where `core.hooksPath` points into the worktree (slickrails: `.githooks`), it allows git only with `-c core.hooksPath=/dev/null`, and only in the repository of the worktree itself, not in a bare repository that a pull request carries, so git commands of these roles never start hooks from the pull request. Known limit: in auto mode the reviewer may Edit files under `.git`, which the guard does not see. With that it can set any git configuration (remote URL, `insteadOf`, `core.sshCommand`, `core.fsmonitor`, `include` and so on) and so get foreign check commands and run foreign code; the guard has no defence against this, it needs a limit outside the shell line.
- **docs-lookup** (`skills/docs-lookup/lookup.py`). It reads third-party docs. Text in those docs that makes the docs agent run a command or write a file is a finding.
- **The dispatcher** (`runtime/herdr/slickfab-dispatch` and the tools next to it in `runtime/herdr/`). Anything that makes it start work, write to the tracker or push beyond what its configuration allows is a finding.

Out of scope: Claude Code itself, Linear, GitHub and the model's general behaviour. Please report those to their vendors, unless slickfab makes a problem worse.

## What happens next

You get a first answer within 7 days. Once the problem is confirmed, the fix is worked on in a private security advisory and released as soon as it is ready; you are credited in the advisory unless you prefer not to be. Only the latest state of `main` gets fixes.
