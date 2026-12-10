---
name: architecture
description: Use only when someone asks for it, with “architecture” or “where should we improve the architecture?”.
argument-hint: "[area or path to focus on]"
model: opus
disable-model-invocation: true
---

<!-- regel:einleitung -->
# architecture: find modules worth deepening

Goal: In an existing repo, you find the few places where a deeper module would save the most rework, and you let the human choose one. You change no code. The way to a change runs through `grill` and `spec`, one candidate at a time, never as a big rebuild.

Answer in the user's language. The terms are below in the section `Vertrag`.
<!-- /regel:einleitung -->

## Wann

<!-- regel:wann -->
- Only when the human calls it, for example when a retro keeps finding rework caused by coupling between modules.
- Not for a single bug (`/slickfab:debug`) and not for a new feature (`/slickfab:grill`).
- Runs in the main session with the human, on Opus: it ends in an interview that only the human can answer.
<!-- /regel:wann -->

## Ablauf

<!-- regel:lage-lesen -->
### 1. Read where the work happens

Read `ARCHITECTURE.md`, `GLOSSARY.md`, `docs/adr/` and `CLAUDE.md`/`AGENTS.md`, if present. Then read the history: `git log --since=6.months --name-only --format=` counted per path, and the last 50 commit subjects. Paths that change often, and paths that change together, are where you look first. A focus given as argument narrows the search.
<!-- /regel:lage-lesen -->

<!-- regel:modulkarte -->
### 2. Map the modules as they are

Draw a map of the current modules: name, folder, what each owns, who calls whom. If the skill `floorplan` is installed in this session, use it for the map; otherwise build the map from folders and imports. If the repo has an `ARCHITECTURE.md`, compare it with the map and note where they differ. You commit nothing; a file that `floorplan` writes into the repo, you name in the result.
<!-- /regel:modulkarte -->

<!-- regel:kandidaten -->
### 3. Find candidates

A candidate is a module that meets all three:

- it is shallow and passes the deletion test: without it, the complexity would vanish or move to one place, not spread;
- it causes friction you can show: frequent changes, changes that always touch several modules, bug fixes or review findings in the same place;
- deepening it would gain locality or leverage, in one sentence what exactly.

Rate each candidate `stark` (strong: all three with evidence from the history), `prüfenswert` (worth checking: friction shown, gain plausible) or `spekulativ` (speculative: a hunch without evidence). Prefer few strong candidates over a long list. Without a module map, every proposal is a recommendation.
<!-- /regel:kandidaten -->

<!-- regel:bericht -->
### 4. Write the report outside the repo

Write the report as Markdown with the Write tool into the temp folder, not into the repo: `<temp>/slickfab-architecture-<repo>-<date>.md`, where `<temp>` is the system temp folder (`$TMPDIR`, else `/tmp`) or the one your environment names. Per candidate:

```markdown
### <n>. <module or files>

- **Files:** <paths>
- **Friction:** <what goes wrong today, with commits or findings>
- **Proposal:** <the deeper module: what moves inside, the interface callers keep>
- **Expected gain:** <locality or leverage, concretely>
- **Rating:** `stark` | `prüfenswert` | `spekulativ`
```

At the top: the module map and a **Top recommendation**, the one candidate you would start with and why. Show the human the path, the top recommendation and the list of candidates, and ask which one to pursue. Then wait.
<!-- /regel:bericht -->

<!-- regel:danach -->
### 5. Settle the chosen candidate

For the candidate the human chooses, run `/slickfab:grill` on it in this conversation: owner, interface, which seam, which steps. Its result leads to three things:

- a draft of `ARCHITECTURE.md` if the repo has none, otherwise an update of it, shown to the human before you write it;
- an ADR in `docs/adr/` for every decision made or rejected, as `grill` describes;
- a spec through `/slickfab:spec`. Preparatory refactorings that the change needs first become tickets of their own, before the change itself.

If the human chooses none, the report is the result.
<!-- /regel:danach -->

## Vertrag

<!-- regel:vertrag-quelle -->
Verbatim from `docs/architecture.md` of the slickfab plugin. It is here so that you do not have to read anything outside the project; it applies exactly as written.
<!-- /regel:vertrag-quelle -->

### Architecture: terms

<!-- vertrag:architektur -->
Terms for the structure of a codebase; a spec uses them with exactly this meaning.

- **Module:** anything with an inside and an outside, from a function to a package. Callers see only its interface.
- **Interface:** what a caller must know: signature, invariants, allowed order of calls, error cases. What is not in it, no caller may rely on.
- **Depth:** much behaviour behind a small interface. A shallow module's interface is nearly as big as its inside.
- **Seam:** a place where behaviour can be swapped without changing the callers.
- **Adapter:** one concrete implementation behind a seam.
- **Leverage:** what callers gain from a module: many callers, each needing to know little.
- **Locality:** a change and the knowledge it needs stay inside one module.

- **Deletion test:** imagine the module gone and its callers doing its work. If the complexity vanishes, it was a pass-through; if it spreads into the callers, the module earns its place.
- **The interface is the test surface.** Tests reach a module through its interface, not around it.
- **One adapter is a hypothetical seam; two make a real one.** Do not build a seam ahead for a single implementation.

In a repo without a module map, all of this is a recommendation, not a requirement.

Answer in the user's language.
<!-- /vertrag:architektur -->

## Ergebnis

<!-- regel:ergebnis -->
```
## Ergebnis architecture

**Report:** <path in the temp folder>
**Candidates:** <n> (`stark` <n>, `prüfenswert` <n>, `spekulativ` <n>)
**Top recommendation:** <candidate> — <one sentence why>
**Chosen by the human:** <candidate> or “none yet”
**Changed files:** <ARCHITECTURE.md (draft | update), docs/adr/…, a floorplan file> or “none”

Nächster Schritt: <`/slickfab:spec` after grill on the chosen candidate> | <the human chooses a candidate>
```
<!-- /regel:ergebnis -->

## Nächster Schritt

<!-- regel:naechster-schritt -->
`/slickfab:spec` in this conversation once `grill` has settled the chosen candidate; then `/slickfab:challenge` and `/slickfab:tickets` as for any spec, with the preparatory refactorings first.
<!-- /regel:naechster-schritt -->
