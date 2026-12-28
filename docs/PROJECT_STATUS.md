# Project Status — 2026-12-28

## Verified from repository metadata
- Accessible repository: `asserrano7433-bot/Forma-Automotive-3D`.
- Default branch: `main`; Python package metadata version: **2.8.1**.
- Original branches: `main`, `release/v5`, `upgrade/v2.8`, `upgrade/v2.9`, `upgrade/v3.0`. Organization changes are in [PR #3](https://github.com/asserrano7433-bot/Forma-Automotive-3D/pull/3).
- Draft pull request [#2](https://github.com/asserrano7433-bot/Forma-Automotive-3D/pull/2): **V5 Dev26 — complete development source integration**, targeting `main` from `upgrade/v3.0`.
- PR #2 reports 60 commits and 89 changed files; it is unmerged and its mergeable status is false at time of audit.
- Workflows present: `tests.yml`, `pages.yml`, `release.yml`.
- Tests exist at repository root as `test_*.py`; there is no separate `tests/` directory on `main`.

## Known limitations described in project documentation
- Full native AI inference and macOS installation remain unverified for the documented 2.8.1 release.
- Browser inspector is not native mobile reconstruction.
- Multi-view reconstruction, full paint fidelity, and native iPhone workflows are not complete according to project documentation.
- V5 Dev26 head `70984296c9a6aacd0d9afda9998cbbf81f0bec57`: [push workflow #69](https://github.com/asserrano7433-bot/Forma-Automotive-3D/actions/runs/51910893290) completed successfully on Ubuntu, macOS and Windows with Python 3.10 and 3.13 (six successful jobs). No pull-request-triggered run was found for this head. PR #2 remains draft and not mergeable; successful branch CI does not establish merge readiness or native inference.
- Organization PR #3: [workflow #74](https://github.com/asserrano7433-bot/Forma-Automotive-3D/actions/runs/52364050766) passed four Linux/Windows jobs; both macOS jobs were canceled.

## Organization policy
- Keep `main` stable.
- Keep `release/v5` intact.
- Avoid deleting historical archives or branches while functionality or consumers may depend on them.
- Treat experimental capabilities as experimental until independently tested.
