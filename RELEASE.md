# Release 2.4.1

Upload extracted source files at repository root, including .github/workflows (use git to preserve hidden directories). Review git status before committing. Push tag v2.4.1 to trigger release workflow. Enable GitHub Actions as Pages source. No native mobile apps are included.

Install on Mac/Linux: `bash install.sh`; activate with `source .venv/bin/activate`.
Windows: `powershell -ExecutionPolicy Bypass -File install.ps1`.
Android: use Termux and `bash install-android.sh` (dependency availability varies).
iOS: open deployed GitHub Pages inspector in Safari.

For actual AI inference install TripoSR separately using its official instructions and a compatible Python environment. Pass its interpreter with --python. Model weights are not included. The adapter is tested with a simulated backend only.
