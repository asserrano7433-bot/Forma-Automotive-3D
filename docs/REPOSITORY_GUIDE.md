# Repository Guide

This repository contains **Forma Automotive 3D**, the Python-based automotive GLB inspection, repair, material-editing, and experimental photo-reconstruction project.

## Source of truth
- **main**: default branch; at the time of the V5 integration, its prior package version was **2.8.1**. Check the branch's `pyproject.toml` for its current version.
- **release/v5**: preservation branch for V5; do not overwrite or delete until V5 is validated.
- **upgrade/v2.8**, **upgrade/v2.9**, **upgrade/v3.0**: historical/development upgrade branches. Branch naming alone does not mean a branch is release-ready.
- **PR #2**: proposed V5 Dev26 work from `upgrade/v3.0` to `main`. The integration branch contains package version **5.0.0.dev26**. Review the PR and its fresh CI before merging.

## Where things live
| Path | Purpose |
| --- | --- |
| `README.md` | Installation, usage, and history |
| `pyproject.toml` | Python project metadata, dependencies, CLI entry points |
| `forma.py`, `unified.py`, `reconstruction.py` | Core command-line and reconstruction code |
| `materials.py`, `material_cli.py` | Material editing |
| `visual.py`, `preview.py` | Desktop interface and previews |
| `easy_setup.py`, `install*.sh`, `install.ps1`, `Launch.*` | Install and launcher scripts |
| `test_*.py` | Unit/regression tests |
| `docs/index.html` | Browser GLB inspector |
| `.github/workflows/` | Tests, Pages and release automation |
| `RELEASE.md`, `V2.1.md`, `SKILL.md` | Release/history and agent guidance |

## Versioned artifacts
The root contains a historical V2.1 ZIP and wheel files for versions 2.1 and 2.7. They are **not** evidence of the current package version. Keep them intact until replacement distribution and download links are verified; future builds should use GitHub Releases or Actions artifacts instead of committing wheel/ZIP files to source control.

## Safe maintenance process
1. Develop in a named feature or maintenance branch.
2. Run the test workflow and relevant manual tests.
3. Open a PR against `main`, document functional changes and known limitations.
4. Confirm that packaging and platform-specific launch commands still work.
5. Merge only after review; preserve version tags and historical branches.

## Suggested future cleanup (not performed)
- Move current flat Python modules into a proper package directory in a dedicated, test-backed refactor.
- Separate current quick-start instructions from the historical release notes.
- Publish installable artifacts to GitHub Releases.
- Review stale branches only after checking merge ancestry and preserving useful commits.
- Audit repository settings and branch protection in GitHub Settings (requires repository administrative access).
