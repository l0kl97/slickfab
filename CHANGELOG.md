# Changelog

All notable changes to slickfab are recorded in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and slickfab uses [Semantic Versioning](https://semver.org/). The version in `.claude-plugin/plugin.json` always matches the newest release below; Claude Code only offers an update when that version changes. How a release is made: [docs/releasing.md](docs/releasing.md).

## [Unreleased]

## [0.2.0] - 2026-11-29

First public release. It sums up everything built so far. The version stays below 1.0.0 while the autopilot is still in its pilot.

### Added

- 13 steps as Claude Code skills, from `fab` and `grill` to `verify` and `retro`, each with an input, a procedure, stop rules and a fixed result that names the next step.
- Seven roles as fresh subagents (`planner`, `challenger`, `implementer`, `reviewer`, `debugger`, `verifier`, `retro`) plus the docs reader for `docs-lookup`.
- Tracker contract for Linear (`tracker/linear.md`) and the project configuration `.slickfab/config` (`docs/project-config.md`).
- Three operating modes with the same steps: manual, assisted and autopilot (`docs/operating-modes.md`). The autopilot dispatcher is built and dry-run tested, not yet in production use (`docs/autopilot.md`).
- Pressure scenarios for every role, rerun with the English roles.
- Works together with slickrails from slickrails 1.4.0: the check commands come from `.slickrails/config.sh`.
- Test suite in GitHub Actions, with a fast mode (`sh tests/run.sh --fast`).
- Contributing guide, security policy, pull request template and issue forms.
- This changelog, a release checklist (`docs/releasing.md`) and an Update section in both READMEs.

### Changed

- English version: steps, roles, the tracker contract, templates and the user docs are in English. The README is also available in German; the development record under `docs/features/` and `docs/research/` stays German.
- The version now lives only in `.claude-plugin/plugin.json`; the marketplace entry carries none of its own.

[Unreleased]: https://github.com/l0kl97/slickfab/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/l0kl97/slickfab/releases/tag/v0.2.0
