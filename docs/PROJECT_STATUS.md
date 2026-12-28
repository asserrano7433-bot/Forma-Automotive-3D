# Project Status — 2026-12-28

## Verified from repository metadata
- Accessible repository: `asserrano7433-bot/Forma-Automotive-3D`.
- Default branch: `main`; Python package metadata version: **2.8.1**.
- Existing branches: `main`, `release/v5`, `upgrade/v2.8`, `upgrade/v2.9`, `upgrade/v3.0`.
- Draft pull request [#2](https://github.com/asserrano7433-bot/Forma-Automotive-3D/pull/2): **V5 Dev26 — complete development source integration**, targeting `main` from `upgrade/v3.0`.
- PR #2 reports 60 commits and 89 changed files; it is unmerged and its mergeable status is false at time of audit.
- Workflows present: `tests.yml`, `pages.yml`, `release.yml`.
- Tests exist at repository root as `test_*.py`; there is no separate `tests/` directory on `main`.

## Known limitations described in project documentation
- Full native AI inference and macOS installation remain unverified for the documented 2.8.1 release.
- Browser inspector is not native mobile reconstruction.
- Multi-view reconstruction, full paint fidelity, and native iPhone workflows are not complete according to project documentation.
- PR #2 description says Dev25 CI passed and Dev26 CI was pending; this status requires fresh workflow verification before any merge.

## Organization policy
- Keep `main` stable.
- Keep `release/v5` intact.
- Avoid deleting historical archives or branches while functionality or consumers may depend on them.
- Treat experimental capabilities as experimental until independently tested.
