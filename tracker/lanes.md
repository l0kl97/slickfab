# Lanes: sensitive paths

A lane (`lane:fast`, `lane:mech`) is for small, low-risk tickets. Whether a ticket may take one depends on its files: if one of them is sensitive, there is no lane. The steps `tickets` and `challenge` carry the list below themselves, because a foreign project cannot read the plugin's runtime files. The source of truth in code is `SENSITIVE_PATHS` in `runtime/herdr/slickfab_dispatch.py`; `tests/test_contract_blocks.py` keeps this block equal to it.

<!-- vertrag:sensible-pfade -->
A ticket whose files match one of these patterns (regular expressions, case-insensitive, matched against the path from the repo root) gets no lane label and is never merged automatically. The list is the one the dispatcher uses; a test keeps both equal.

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

Answer in the user's language.
<!-- /vertrag:sensible-pfade -->

## Changing the list

Change `SENSITIVE_PATHS` first, then this block (same order), then run `python3 tests/rules_golden.py --update` and copy the block into `skills/tickets/SKILL.md` and `skills/challenge/SKILL.md`. The tests name the file that is out of step.
