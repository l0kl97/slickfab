# Releasing slickfab

Claude Code detects an update of a plugin by its version. As long as `version` in `.claude-plugin/plugin.json` stays the same, users keep the copy they have cached, even when new commits land on `main`. A fix or a new step only reaches users with a new version.

The version therefore lives in one place, `.claude-plugin/plugin.json`. The entry in `.claude-plugin/marketplace.json` carries no version of its own: `plugin.json` would win anyway, and `claude plugin validate` warns as soon as the two differ. `tests/test_versioning.py` keeps it that way and checks that the newest release in `CHANGELOG.md` matches `plugin.json`.

Versions follow [Semantic Versioning](https://semver.org/). slickfab stays below 1.0.0 while the autopilot is still in its pilot. A change to the behaviour of a step or role is a minor version, a fix that only repairs it is a patch.

## Checklist

Work through it on a release branch, in this order. `X.Y.Z` is the new version.

- [ ] Raise `version` in `.claude-plugin/plugin.json` to `X.Y.Z`.
- [ ] In `CHANGELOG.md`, move the entries under `[Unreleased]` into a new section `## [X.Y.Z] - YYYY-MM-DD` (release day), and update the compare links at the bottom.
- [ ] If any step or role text changed since the last release (`skills/` or `agents/`), rerun the pressure scenarios of the affected roles in both arms, for example `sh tests/pressure/run.sh implementer/1-gate-rot-schnell neu`, grade them, and check in the runs (`tests/pressure/README.md`).
- [ ] The whole suite is green: `sh tests/run.sh`.
- [ ] `claude plugin validate .` passes and reports no version mismatch.
- [ ] Open the pull request, have it reviewed and merge it. Then tag the merge commit on `main`:
  `git tag -a vX.Y.Z -m "slickfab X.Y.Z"` and `git push origin vX.Y.Z`
- [ ] Create the GitHub release from the tag, with the notes of this version from `CHANGELOG.md` (the text of its section, without the heading):
  `gh release create vX.Y.Z --title "slickfab X.Y.Z" --notes-file <notes>`
- [ ] Update your own local plugin, so that roles started from Herdr run the new release and not an old cached copy:
  `claude plugin marketplace update slickfab` and `claude plugin update slickfab@slickfab`, then restart Claude Code. `runtime/herdr/slickfab-run` warns at every start while the installed plugin is older than the repository (`--strict` refuses to start the role).

## Notes

- Tags are named `vX.Y.Z`, like slickrails. `claude plugin tag` would create `slickfab--vX.Y.Z`; that scheme is meant for marketplaces with several plugins and is not used here.
- Tag and release are visible to everyone who watches the repo. They are made by a maintainer, never by an agent on its own.
- After the release, users get the update as described in the README, section "Update".
- `claude plugin validate .` warns: "CLAUDE.md at the plugin root is not loaded as project context." This warning is expected. `CLAUDE.md` holds the slickrails rules for working on this repo and is maintained by slickrails; it was never meant as context for plugin users. Steps and roles carry everything users need.
