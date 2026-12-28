# Forma Automotive 3D — V5 Dev26

**Development preview (5.0.0.dev26).** Local automotive photo-to-3D reconstruction, GLB inspection, repair and material editing. Automated tests do not certify reconstruction accuracy or native device compatibility.

## Project navigation

- [Repository guide](docs/REPOSITORY_GUIDE.md)
- [Project status](docs/PROJECT_STATUS.md)
- [Contributing](CONTRIBUTING.md)
- [Release notes](RELEASE.md)
- [Precision target](PRECISION_TARGET.md)
- [Legacy 2.8.1 README](docs/LEGACY_V2_README.md)
- [Original development-branch README](docs/DEV26_HISTORY.md)

## Start here

From a checkout of this development branch, with compatible Python (3.11 recommended for the external AI backend), Git and system dependencies installed:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install .
forma doctor
forma-gui
```

For Windows use the appropriate virtual environment activation command and desktop prerequisites. For the optional local browser interface, install with `python -m pip install '.[web]'`, run `forma-web`, then open http://127.0.0.1:8765. Keep the prototype local. AI backend setup may download model resources and requires adequate disk space. Native mobile inference, semantic reconstruction, and multi-view fusion remain incomplete.

See the historical development notes below for earlier commands and limitations. Older branch names and installation commands in those notes are historical, not the current recommended installation.

## Historical development notes

# V4 dev2 connectivity hotfix
NetworkX is installed as a core dependency and explicitly selected for solid mesh splitting. Fixes missing graph engine errors in Python 3.13 environments.

# Forma V4 dev1 — Reference fitting prototype
Geometry-only GUI enables bounded orthographic silhouette fitting for transparent foreground images. Ordinary opaque photos skip fitting; no automatic segmentation or semantic automotive landmarks yet. Optional --depth-map records relative depth range only, not depth-driven deformation. Eight candidate views and bounded horizontal scaling; accepted only on improved approximate silhouette IoU and closed volume. No calibrated camera or hidden-surface guarantee. Existing preview and export retained.

# Dev8 live geometry preview
The build window shows real sampled mesh geometry after backend extraction and updates after solid repair. No invented intermediate mesh; neural inference remains opaque until extraction. Automatic output names use +, +2, etc. No extra dependencies.

# Solid geometry mode (3.0 dev7)
GUI defaults to geometry only; CLI opt-in: `forma reconstruct photo.jpg --out solid.glb --geometry-only`. Removes appearance data, repairs small holes and winding, validates closed positive-volume components and rejects unresolved open geometry. Does not guarantee accurate hidden surfaces, nonintersecting components or a single fused solid. Backend still computes its normal reconstruction before stripping appearance.

# Live Build Window (3.0 dev6)
Generate opens a lightweight Tk monitor with source thumbnail, elapsed time, observed log stages, scrolling output and final status. Progress is indeterminate; no live intermediate mesh is generated. Existing final GLB preview remains available. No new dependencies.

# Stability update (3.0 dev5)
Fix Windows custom cache lookup, respect legacy cache overrides, avoid installing optional upstream Gradio in new headless setups, constrain Trimesh and isolate memory tests from host conditions. Existing Gradio installations are not removed and may still conflict. AI weights and user files are preserved. Cache eviction, persistent inference and GPU support remain pending.

# GLB export repair (3.0 dev4)
Forma tests a real GLB export before reconstruction and upgrades incompatible backend Trimesh when needed. Existing model weights are retained. The legacy upstream Trimesh pin is superseded when the export probe fails. No NumPy downgrade is required by this repair.

# Storage optimization (3.0 dev3)
Base installation remains lightweight; AI Fusion is optional. Run `forma storage` for cache and backend size auditing. Set `FORMA_CACHE` to an external directory before launch to share model storage across backend environments (existing explicit Hugging Face cache overrides are respected). The default 5 GiB cache limit is advisory, not enforced. No user files or cached weights are deleted automatically. Online weight loading checks free space; existing caches are not migrated. Dependency deduplication and GLB compression remain pending.

## AI Fusion (3.0 dev2)
Install the optional fusion extra in the Forma environment, NOT the TripoSR backend environment: `python -m pip install 'forma-automotive-3d[fusion] @ git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git@upgrade/v3.0'`. Run `forma fusion --report` or `forma fusion photo.jpg --out depth-results`. Multiple photos share one loaded model when memory permits. `--offline` uses cached weights only. Outputs are relative depth NumPy arrays, not refined GLBs. CPU default; no paid API. Actual model inference and memory benchmarks pending.

# Forma 3.0 Ultimate — development preview

Run `forma ultimate` for hardware diagnostics or `forma ultimate --repair` to repair an existing TripoSR environment. The headless runtime pins are provisional; Gradio may still report conflicts. Automatic resolution considers estimated available memory. Persistent model loading and Metal acceleration are not implemented in this preview.

# Forma Automotive 3D — v2.9.1 (development)

Local automotive photo-to-3D reconstruction and GLB inspection, repair and material editing.

## Quick start

Install Python 3.11, Git and Tkinter. On macOS, Homebrew can provide Python and matching Tkinter. Open Terminal and run:

```bash
python3.11 -m venv ~/forma-env
source ~/forma-env/bin/activate
python -m pip install --upgrade "git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git@upgrade/v2.9"
python -m pip show forma-automotive-3d
forma-gui
```

Choose a photo and output GLB, then click Generate. The first run prepares the external [TripoSR](https://github.com/VAST-AI-Research/TripoSR) backend and downloads model resources. Internet access, free disk space and compatible build tools are required. CPU is the default. Start with Balanced quality on an 8 GB Mac.

## One-click setup (2.9 development)

Run `bash install.sh --ai` on macOS/Linux or `powershell -ExecutionPolicy Bypass -File install.ps1 -AI` on Windows from a checkout. Python, Git, Tkinter and system build tools remain prerequisites. Existing installs can run `forma oneclick --yes --launch`. Use `forma oneclick --report` for hardware diagnostics without downloads. Setup retries a failed dependency command once, preserves caches and reports errors. CPU remains the default; native inference is unverified.

## Performance (2.9.1)
CPU inference defaults to at most four threads per supported numerical library, respecting existing environment overrides. GLB export streams data in 1 MiB chunks rather than loading the whole file again. Reconstruction reports elapsed time. Fast quality uses resolution 64; Balanced uses 128. No measured speedup or GPU compatibility is claimed.

## What's new

- Automatic backend setup, cached weights and retry handling.
- Backend environment backup, dependency import checks and disk preflight.
- RAM-based quality selection and automatic preview.
- Wheel-first dependency installation and targeted non-isolated torchmcubes builds.
- Apple Silicon xatlas wheel preference, Homebrew build-tool discovery and CMake/Ninja checks.

- Restored Pillow and corrected cross-platform installer regression tests.

See [release notes](RELEASE.md) for details.

The default branch contains v2.8.1; the [upgrade branch](https://github.com/asserrano7433-bot/Forma-Automotive-3D/tree/upgrade/v2.8) contains v2.8.4. Older wheel files in the repository are historical builds, not the current source version.

## Existing features and commands

### Desktop preview (introduced in 2.7)
Run `forma-gui`, click Preview GLB, select a model, drag to rotate and scroll to zoom. This is a sampled wireframe, not a textured render. See RELEASE.md.

### Forma Automotive 3D V2.6 — Visual Edition

Desktop GUI: install with existing installer, then run `forma-gui` or double-click Launch.command (Mac) / Launch.bat (Windows). Tkinter required (on Homebrew Python install matching python-tk; on Linux install python3-tk). Click Set up AI, select photo and output, then Generate. Python 3.11 and Git required for AI setup. CPU only in GUI. Mobile inspector remains separate; no native mobile reconstruction or interactive 3D preview.

### Forma Automotive 3D 2.5.0 — Easy Setup

## Quick start (desktop)

Install Python 3.11 and Git first. On macOS use `brew install python@3.11` if Homebrew is installed. On Windows use python.org and Git for Windows.

Run `bash install.sh` (Mac/Linux) or `powershell -ExecutionPolicy Bypass -File install.ps1` (Windows), then activate the local `.venv` or use its forma executable.

Run `forma setup` and approve the download. Then run `forma reconstruct picture.jpg` to generate picture.glb. Existing outputs are protected. Weights download on first inference. CPU is the default; actual inference and platform dependency compatibility are unverified. Android and iOS retain the prior limited support; this installer targets desktop only.

## Previous commands and documentation

### Forma Automotive 3D V2.5.0 — Universal release

Inspect, conservatively repair and edit selected PBR materials in GLB models.

## Install

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Usage

```sh
forma-auto verify car.glb
forma-auto repair car.glb --out repaired.glb
forma-material car.glb
forma-material car.glb --mesh trim --preset chrome --out chrome.glb
forma-material car.glb --mesh windows --preset glass --out glass.glb
forma-material car.glb --mesh tires --preset rubber --out rubber.glb
python -m unittest test_materials -v
```

Use actual mesh names from the listing. Choose fresh output paths. Material edits require PBR texture visuals; shared geometry instances can be affected. UV and texture maps are retained in memory, but complete round-trip fidelity is not guaranteed. Single-photo reconstruction requires an external TripoSR backend; full PaintLock, USDZ and automatic component recognition are not implemented. No paid services are called. See SKILL.md for assistant workflow instructions.

## V2.2 core preview
Install from the repository after uploading this release:

    python3 -m pip install git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git

Commands: `forma doctor`, `forma verify car.glb`, `forma repair car.glb --out repaired.glb`, `forma material car.glb`, `forma references photos --out batches.json`, `forma checkpoint car.glb --out car_v2.glb`.
Reference batching creates a manifest only. Checkpoints are explicit copies. Full PaintLock, component generation, optimization and USDZ remain pending. Existing commands remain available.

## Platform support (2.2.1)
- macOS Intel/Apple Silicon: Python 3.10+; run `bash install.sh`, then `source .venv/bin/activate`. Monterey needs a compatible Python distribution.
- Windows: Python 3.10+ with py launcher; run `powershell -ExecutionPolicy Bypass -File install.ps1`, then use `.venv\Scripts\forma.exe`.
- Android: install Termux from its official distribution, copy or clone this repository into Termux home, then run `bash install-android.sh`. NumPy availability depends on the Termux repository and architecture. Use `termux-setup-storage` for shared storage if needed.
- iPhone/iPad and Android browsers: enable GitHub Pages using GitHub Actions, then open the published page in Safari or Chrome. The standalone page inspects GLB structure locally; it does not repair or render meshes. Full editing requires the desktop engine. No native iOS app is included.
- Desktop and Android shell use `forma verify car.glb` and `forma repair car.glb --out repaired.glb`.

Platform installers and CI configuration are provided; only Linux tests were run during packaging. Browser and device compatibility are not yet verified.

## Deployment release 2.2.2

Upload the extracted contents (including hidden `.github` directory) to main. In Settings > Pages choose GitHub Actions as the source. The Pages workflow deploys the local-file GLB inspector. Create and push a tag matching the intended release version to build and publish Python wheel and source archive. GitHub Actions must be enabled. The desktop engine is not a native mobile app; Android Termux dependency availability varies. iOS uses the browser inspector only. No platform certification or real vehicle validation is claimed.

```sh
python -m pip install git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git
forma doctor
```

## V2.3.0 experimental additions

`forma paintlock original.glb candidate.glb` compares named mesh UVs, colors and supported material fields; exits 1 on differences. This is an audit, not automatic protection; topology changes or renamed meshes may trigger differences. It does not certify rendered appearance.

`forma parts tire --size 0.65 --out tire.glb` creates a standalone procedural part (size in model units, conventionally meters). Wheel and tire are basic cylindrical geometry; other parts are block proxies, not reference-accurate models. No automatic placement or photo reconstruction. Existing platform support is unchanged.

## V2.4 single-photo reconstruction adapter

Install the official TripoSR backend separately following https://github.com/VAST-AI-Research/TripoSR instructions, including its dependencies and weights. This describes the historical manual setup; current versions also provide automatic setup. Use its Python environment explicitly if separate:

```bash
forma reconstruct truck.jpg --backend ~/TripoSR --python ~/TripoSR/.venv/bin/python --device cpu --resolution 128 --out truck.glb
```

CPU is the conservative default; speed and memory on 8 GB Macs are unverified. CUDA and MPS are optional and depend on backend support. Single-view hidden surfaces are inferred. No guaranteed paint fidelity. Multi-view reconstruction and native mobile inference are not implemented. Adapter tests use a simulated backend, not actual AI inference.

## V2.8 automatic setup
Choose a photo and click Generate. The default backend is prepared automatically, including cached model resources. First use requires internet and substantial storage. Existing Python 3.11 environments are reused. macOS Homebrew can supply Python and libomp; Git and system compiler tools remain prerequisites. CPU inference is the default. Full native inference and macOS installation remain unverified.

## Precision Automotive Edition

See [precision quality target](PRECISION_TARGET.md) for acceptance criteria and current limitations.

### Local browser prototype
Install the `web` extra, run `forma-web`, then open http://127.0.0.1:8765. This is a local development interface, not a public or mobile-hosted service. Do not expose it to the internet. Native apps, authenticated remote jobs and multi-view fusion are pending.
