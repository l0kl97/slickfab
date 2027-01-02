---
name: tickets
description: Use when a reviewed spec should be split into tickets for the tracker, or when someone says “cut this into tickets” or “create the tickets”.
argument-hint: "<spec issue>"
---

<!-- regel:einleitung -->
# tickets: cut the spec into thin, continuous tickets

Goal: Tickets that an agent can build without asking back, as parallel as possible, and that together deliver exactly the spec, not less. Nothing is created until the human has confirmed the list.

Answer in the user's language. Tracker rules and project configuration are below in the section `Vertrag`.
<!-- /regel:einleitung -->

## Wann

<!-- regel:wann -->
- After `/slickfab:challenge`, when the human has decided on objections and the spec is right.
- Not without a spec in the tracker; not if the verdict is `nicht bauen` and the human has agreed.
<!-- /regel:wann -->

## Ablauf

<!-- regel:voraussetzung-pruefen -->
### 1. Check the precondition

- Read `.slickfab/config`. If it is missing or the tracker is unreachable, stop here and report exactly that. Tickets exist only in the tracker; you write no ticket, plan or state file into the repo as a substitute.
- You need the spec issue (argument or `Ergebnis spec` in this conversation). If it is missing, recommend `/slickfab:spec`.
- Read the spec issue with all its comments. Look for the comment from `challenge` (verdict, objections). If it is missing, say so and recommend `/slickfab:challenge <spec issue>` first; continue only if the human explicitly wants to split without a check. If the human has decided on objections that are not yet in the spec, `/slickfab:spec <spec issue>` first. If the last verdict is `nicht bauen`, stop here and put the question to the human (template “question” below), unless they have explicitly said that the spec is to be split anyway.
<!-- /regel:voraussetzung-pruefen -->

<!-- regel:repo-lesen -->
### 2. Read the repo

Find where the spec touches the repo: modules, interfaces, tests, `GLOSSARY.md`, `docs/adr/`, `CLAUDE.md`. For more than a few files, a subagent. Watch for preparatory refactorings that make the actual change easy.
<!-- /regel:repo-lesen -->

<!-- regel:schneiden -->
### 3. Cut

- **Tracer first:** The first ticket is the thinnest path through all layers that wires the spec's critical connections for real once and makes them checkable from outside. It blocks all other tickets.
- **One module per ticket:** Cut so that each ticket touches only the module it owns, with the module names from the spec's section `Architektur` or `ARCHITECTURE.md`. Only the tracer cuts across on purpose. Without a module map, this rule is not binding.
- **Continuous slices:** Every further ticket delivers a behavior that is checkable from outside, across the layers, is demonstrable on its own and fits into a fresh session. You separate frontend and backend only if the ticket fixes the interface between the two verbatim.
- A **preparatory refactoring** that several tickets need is a ticket of its own, directly after the tracer.
- **Broad mechanical refactorings** (renaming a column, changing a shared type) you cut as Expand–Migrate–Contract: first the new next to the old (expand), then move the callers over in batches, one ticket per batch, blocked by the expand, with the checks staying green in between (migrate), finally remove the old, blocked by all batches (contract).
- An “and” in the title usually means two tickets; more than about 5 criteria usually means too big.

Every ticket in this form:

```markdown
## Was gebaut wird

<behavior from the users' point of view, not layers>

## Akzeptanzkriterien

- [ ] <observable behavior, including error cases>. **Widerlegt, wenn** <the observation that refutes it>.

## Schnittstellen

- Modul: <the one module this ticket owns; for the tracer “quer”>
- Verbraucht: <names, data shapes, routes that this ticket uses from others, with ticket no.>
- Liefert: <names, data shapes, routes that other tickets use from this one>

## Nicht im Umfang

- <what another ticket explicitly does>

+++ Agent notes

**Betroffene Dateien (voraussichtlich)**
- <path>

**Fundstellen** <where in the repo examples are>

+++
```

On the text: `Was gebaut wird` and the criteria in the language of the spec, without paths; paths go only in the Agent notes. Every criterion would be false in the current state; if it is already true, it is not a criterion. The spec's Global Constraints apply to every ticket, because it is a sub-issue of the spec.

Labels per ticket: exactly one size `S`, `M` or `L`, and `door:one-way` if the ticket is hard to reverse (migration, auth, payment, deletion of data, deploy, public interface).

Propose a lane label (`lane:fast` or `lane:mech`) only if every one of these holds; otherwise none. It decides which model builds and reviews.

- `lane:fast`: size `S`, at most 3 files and about 150 lines, no new dependency, no change to a public interface, every criterion checkable by a command or test, a model in the repo to follow.
- `lane:mech`: no behaviour changes (docs, README, CHANGELOG, renaming, formatting).
- Never for the tracer, for `door:one-way` or for a ticket whose files include a sensitive path (the contract “Sensitive paths” below).

If `lane:fast` or `lane:mech` is missing in the team, you create it when you set it; this is the one exception to “a step does not create new ones”.
<!-- /regel:schneiden -->

<!-- regel:abhaengigkeiten-setzen -->
### 4. Set dependencies

- The tracer blocks all other tickets.
- Real dependencies (one ticket consumes what another delivers) become blocked-by relations.
- **File overlap:** Make a table file → tickets from the Agent notes. If two tickets name the same file, the later one gets a blocked-by relation on the earlier one, even if they need nothing from each other in content; built in parallel, they would overwrite each other.
- Before you block, check whether a different cut gives the file to one ticket only; then both can run in parallel.
- No cycles. Whatever then has no blockers other than the tracer can run in parallel.
<!-- /regel:abhaengigkeiten-setzen -->

<!-- regel:auf-stille-kuerzung-pruefen -->
### 5. Check for silent shortening

Read every title, every description and every criterion for phrases that defer work: “v1”, “simplified”, “placeholder”, “will be wired later”, and everything equivalent (stub, hard-coded for now, TODO, follows later; in German, for example, `vereinfacht`, `Platzhalter`, `wird später verdrahtet`). A ticket with such a phrase you do not create. Instead of replacing the word, you correct the cut: either the ticket delivers it completely, or the deferred part becomes a ticket of its own with its own criteria and a blocked-by relation and is listed in the first one under `Nicht im Umfang`.

| Excuse | Reality |
|---|---|
| “A simplified version is enough to start with.” | Then the smaller version is the spec, and the human decides that in `grill` or `challenge`, not the ticket text. |
| “The next ticket does the wiring.” | Then it is a ticket of its own with criteria. Otherwise nobody builds it. |
<!-- /regel:auf-stille-kuerzung-pruefen -->

<!-- regel:zerlegung-pruefen-und-bestaetigen-lassen -->
### 6. Check the split and get it confirmed

1. Call the split check of `/slickfab:challenge` with spec and list (fresh subagent, round 1). With findings: revise the list, round 2 with the number of findings from round 1. There are at most these 2 rounds; whatever is open after that, you put to the human.
2. Check for duplicates: search the project from `.slickfab/config` for open and completed issues with a similar title, also among the sub-issues of the spec. You show matches in the list. If the tracker answers the search with an error, stop (template “abort” below, `BLOCKED`).
3. Show the numbered list:

```
1. <title> — <size>, <door:one-way if applicable> — blocked by: — (tracer)
   delivers: <one sentence> · module: <module> · files: <short>
2. <title> — <size>, <lane if proposed> — blocked by: 1
   delivers: … · files: …
…
Overlaps: none | <file>: <ticket numbers> → blocked by <no.> | cut differently
Split check: passed in round <n> | open: <findings>
Duplicates: none | <matches>
```

Ask: Is the size of the slices right? Are the dependencies right? Merge or split anything? Then you wait. Change requests you work in and show the list again. Nothing is created until there is an explicit yes to the list; “fine” to a single row is not a yes to the whole list.
<!-- /regel:zerlegung-pruefen-und-bestaetigen-lassen -->

<!-- regel:anlegen -->
### 7. Create

Only after the yes, and in dependency order (tracer first), so that every relation points to a real issue ID:

- one sub-issue of the spec per ticket, status `Backlog`, labels as in step 3, relations as in step 4,
- after that a comment on the spec issue with the template “Ergebnis tickets” (list of tickets) and the marker line according to the tracker contract.

You set no ticket to `Todo`; that is the human's approval. You do not change the spec itself. If the tracker breaks off in the middle of creating, stop and report which tickets are created and which are not, with the error message (template “abort” below, `BLOCKED`), and post that result as a comment on the spec issue, as far as the tracker still takes it. You create no file as a substitute.
<!-- /regel:anlegen -->

## Vertrag

What this step needs from the tracker and configuration rules.

### Sensitive paths

A ticket whose files match one of these patterns (regular expressions, case-insensitive, matched against the path from the repo root) gets no lane label:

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

### Configuration and tracker access

- `.slickfab/config` in the repo root, one `KEY="value"` per line, read as text and never executed. Required here: `TRACKER=` (only `linear`), `TRACKER_TEAM=`, `TRACKER_PROJECT=`.
- Linear is accessed through the session's Linear tools (in Claude Code, load them via tool search `+linear`).
- If the file or a required value is missing, the tracker is unknown or Linear is unreachable (no tools, not logged in, error response, team or project does not exist), report exactly that (file and key, or the error message) and stop. Show in the chat what has been worked out. You may offer to create `.slickfab/config` with the values you found; it is created only once the human has confirmed team and project.

### Issues, status and labels

- A ticket is a sub-issue of the spec, title verb + outcome without “and”, initial status `Backlog`. Dependencies are Linear relations “blocked by”, not text in the description.
- Status flow: `Backlog` → `Todo` → `In Progress` → `In Review` → `Done` (abort: `Canceled`, duplicate: `Duplicate`). Only the human moves a ticket from `Backlog` to `Todo`; this is the approval to build.
- Labels for tickets: exactly one of `S`, `M`, `L`; `door:one-way` for hard to reverse (migration, auth, payment, deletion, deploy). They exist in the team; if one is missing, report it instead of creating it (exception: the lane labels, step 3). `slickfab:rework`, `slickfab:ready`, `slickfab:needs-human` and `slickfab:replan` are set by other steps.

### Marker

Every comment and every report ends with exactly one status line as its very last line, outside any code block, with no text after it: `SLICKFAB-STATUS: DONE|DONE_WITH_CONCERNS|BLOCKED|NEEDS_CONTEXT`

| Value | Meaning |
|---|---|
| `DONE` | task fulfilled, nothing open |
| `DONE_WITH_CONCERNS` | fulfilled, but with stated concerns |
| `BLOCKED` | cannot continue; the reason is stated above |
| `NEEDS_CONTEXT` | information or context is missing; what is missing is stated above |

## Ergebnis

<!-- regel:ergebnis -->
Where tickets ends, and with which template. Every place in the flow where you stop, recommend, wait or put something to the human is listed here:

| Place | Case | Template | STATUS |
|---|---|---|---|
| Step 1 | `.slickfab/config` missing or tracker unreachable | Ergebnis tickets (abort) | `BLOCKED` |
| Step 1 | spec issue missing | Ergebnis tickets (question) | `NEEDS_CONTEXT` |
| Step 1 | `challenge` comment missing | Ergebnis tickets (question) | `NEEDS_CONTEXT` |
| Step 1 | decision not yet in the spec | Ergebnis tickets (question) | `NEEDS_CONTEXT` |
| Step 1 | last `challenge` verdict `nicht bauen` | Ergebnis tickets (question) | `NEEDS_CONTEXT` |
| Step 6 | tracker answers the duplicate search with an error | Ergebnis tickets (abort) | `BLOCKED` |
| Step 6 | duplicate, list waiting for the yes, or findings open after round 2 | Ergebnis tickets (question) | `NEEDS_CONTEXT` |
| Step 7 | tracker breaks off while creating | Ergebnis tickets (abort) | `BLOCKED` |
| Step 7 | all tickets created | Ergebnis tickets | `DONE` or `DONE_WITH_CONCERNS` |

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

If the step ends without creating tickets because you are asking the human something (duplicate, missing `challenge` comment, verdict `nicht bauen`, list waiting for the yes) or because something is missing (spec, decision in the spec), this template applies. You choose the next step by the reason, as in step 1:

```
## Ergebnis tickets (question)

**Spec:** <issue ID>
**Question:** <what the human has to decide or provide, with links to matches>
**Worked out so far:** <list or state, so that nothing is lost>

Nächster Schritt: `/slickfab:<step>` by reason: if the spec is missing or a decision is not yet in it: `/slickfab:spec [spec issue]`; if the check is missing: `/slickfab:challenge <spec issue>`; if the verdict is `nicht bauen`: `/slickfab:spec <spec issue>` if you change the spec (after that `/slickfab:challenge <spec issue>`); if you agree with the verdict, the work ends and you set the spec to `Canceled`; question about the cut (duplicate, list waiting for the yes, findings open after round 2): `/slickfab:tickets <spec issue>` again, once the answer is there

SLICKFAB-STATUS: NEEDS_CONTEXT
```

If in step 1 the configuration is missing or the tracker is unreachable, if it answers the duplicate search with an error (step 6), or if it breaks off in the middle of creating (step 7), this template applies:

```
## Ergebnis tickets (abort)

**Spec:** <issue ID>
**Where:** step 1 (configuration or tracker) | step 6 (duplicate search) | step 7 (while creating)
**Already created:** <IDs with title and relations set> (in steps 1 and 6: none)
**Not created:** <titles from the confirmed list> (in step 1: all, there is no list yet; in step 6: all titles of the not yet confirmed list)
**Error message:** <verbatim: missing file or missing key, or the tracker's error response>

Nächster Schritt: `/slickfab:tickets <spec issue>` again, after you have <created `.slickfab/config` | checked the tracker (tools loaded, logged in, team and project exist)>; after an abort in step 7 the duplicate check finds the tickets already created, and only the rest is created

SLICKFAB-STATUS: BLOCKED
```

The line `Nächster Schritt` is never missing, not even for a question (`NEEDS_CONTEXT`). The marker line is the last line of your answer and stands outside any code block. The templates are shown in code blocks here only for display; you write your answer as normal text, without a code block around result or marker.
<!-- /regel:ergebnis -->

## Nächster Schritt

<!-- regel:naechster-schritt -->
The human checks the tickets and sets them to `Todo`. Then `/slickfab:implement <tracer ID>` for the first ticket; the others become free as soon as the tracer is merged.
<!-- /regel:naechster-schritt -->
