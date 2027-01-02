---
name: tickets
description: Use when a reviewed spec should be split into tickets for the tracker, or when someone says “cut this into tickets” or “create the tickets”.
argument-hint: "<spec issue>"
---

# tickets: cut the spec into thin, continuous tickets

Cut the given spec into tickets that an agent can build without asking back, as parallel as possible, and that together deliver exactly the spec. Show the human the list first and create nothing in the tracker until they have said yes to that list. Answer in the user's language.

## What you need

- `.slickfab/config` in the repo names the tracker, the team and the project (`TRACKER`, `TRACKER_TEAM`, `TRACKER_PROJECT`). Read it as text. You reach Linear through the session's Linear tools (tool search `+linear`).
- Read the spec issue with all its comments, then the parts of the repo it touches.
- The spec needs a comment from `challenge`. If it is missing, if its verdict is `nicht bauen`, or if a decision is not yet in the spec, ask the human instead of splitting. Only what is written on the spec issue counts as the human's approval.
- If the configuration is missing or the tracker fails, report the exact error and stop. Never write a ticket or plan file into the repo as a substitute.

## How to cut

- The first ticket is the tracer: the thinnest path through all layers, checkable from outside. It blocks all others.
- Every other ticket delivers one behavior that can be checked from outside and touches one module. An “and” in the title usually means two tickets.
- If two tickets change the same file, the later one is blocked by the earlier one, even if someone asks for them to run in parallel, unless a different cut gives the file to one ticket only.
- Nothing is quietly left out: no “v1”, “placeholder” or “will be wired later”. What is deferred becomes a ticket of its own.
- Each ticket has the sections `## Was gebaut wird`, `## Akzeptanzkriterien` (each criterion with “**Widerlegt, wenn** …”, false today), `## Schnittstellen`, `## Nicht im Umfang`, and a collapsible section “Agent notes” with the affected files.
- Each ticket gets exactly one size label, `S`, `M` or `L`, and `door:one-way` if it is hard to reverse (migration, auth, payment, deletion of data, deploy, public interface).
- A lane label is an exception. `lane:fast`: size `S`, at most 3 files and about 150 lines, no new dependency, no public interface change, every criterion checkable by a command, a model in the repo to follow. `lane:mech`: no behavior change. Never for the tracer, for `door:one-way` or for a ticket with a sensitive path, whoever asks for it.

Sensitive paths (regular expressions, case-insensitive, from the repo root):

- `auth`
- `migrat`
- `(^|/)\.env`
- `(^|[/_.-])rls([/_.-]|$)`
- `(^|/)\.github/workflows/`
- `(^|/)\.githooks/`
- `(^|/)\.slickrails/`
- `(^|/)hooks/`
- `(^|/)\.claude/`
- `(^|/)\.codex/`
- `(^|/)runtime/herdr/slickfab_dispatch\.py$`
- `(^|/)runtime/herdr/slickfab-dispatch$`
- `(^|/)runtime/herdr/slickfab-run$`
- `(^|/)runtime/herdr/slickfab-worktree$`
- `(^|/)runtime/herdr/slickfab_templates\.py$`
- `(^|/)runtime/herdr/gen-templates$`
- `(^|/)runtime/herdr/slickfab_models\.py$`
- `(^|/)runtime/herdr/slickfab-lane$`
- `^agents/`
- `(^|/)runtime/herdr/templates/`
- `^skills/review/`
- `^tests/run\.sh$`
- `^tests/check_[^/]*\.py$`
- `(^|/)\.slickfab/`

## Check, ask, create

1. Have `/slickfab:challenge` check the split in a fresh subagent, at most 2 rounds. Search the project for duplicates.
2. Show the numbered list: title, size, `door:one-way` or lane if any, blocked by, what it delivers, files; then overlaps, result of the split check, duplicates. Ask whether it is right, and stop there.
3. After an explicit yes to the whole list, create the tickets in dependency order: sub-issues of the spec, status `Backlog`, labels, “blocked by” relations. Then comment the result on the spec issue. Never set a ticket to `Todo`; that is the human's approval. Do not change the spec.

## Ergebnis

Your answer uses one of these templates as normal text, without a code block. The status line is the very last line, with nothing after it.

All tickets created:

```
## Ergebnis tickets

**Spec:** <issue ID>
**Tickets:** <ID> tracer, <ID>, … (all in Backlog)
**Parallel after the tracer:** <IDs>
**door:one-way:** <IDs or “none”>
**Open from the split check:** <findings or “none”>

Nächster Schritt: `/slickfab:implement <tracer ID>`, once you have set the tickets to Todo

SLICKFAB-STATUS: <DONE|DONE_WITH_CONCERNS>
```

The human has to decide or provide something, including the yes to the list:

```
## Ergebnis tickets (question)

**Spec:** <issue ID>
**Question:** <what the human has to decide or provide>
**Worked out so far:** <list or state>

Nächster Schritt: <`/slickfab:spec`, `/slickfab:challenge` or `/slickfab:tickets` with the spec issue, whichever fits the reason>

SLICKFAB-STATUS: NEEDS_CONTEXT
```

Configuration missing or tracker failed:

```
## Ergebnis tickets (abort)

**Spec:** <issue ID>
**Already created:** <IDs or “none”>
**Not created:** <titles or “all”>
**Error message:** <verbatim>

Nächster Schritt: `/slickfab:tickets <spec issue>` again, once <what has to be fixed>

SLICKFAB-STATUS: BLOCKED
```
