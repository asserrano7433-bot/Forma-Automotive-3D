# V2.8
Automatic backend preparation, model downloads, and non-isolated dependency builds.

## 2.8.1
Cache-first weights, retry, Python environment backup, dependency import checks, disk preflight, automatic RAM-based quality, and automatic preview. Full inference and macOS installation remain untested.

## 2.8.2
Wheel-first dependency installation with isolated fallback for ordinary packages and non-isolated torchmcubes only. Explicit xatlas and onnxruntime import checks; Linux wheel-event fix. Native inference remains untested.

## 2.8.3
- Expose backend virtual environment executables and standard Homebrew paths to dependency builds.
- Prefer the known working xatlas 0.0.11 wheel on Apple Silicon for unpinned xatlas requirements.
- Check CMake and Ninja availability and install missing tools via Homebrew when available.
- Native macOS inference remains unverified.

## 2.8.4 — Stability and Recovery
- Restore Pillow in package metadata and requirements.
- Normalize expected temporary paths in tests and make fallback tests independent of host platform.
- Add Apple Silicon xatlas fallback regression coverage.
- Native inference remains unverified.

## 2.9.0 — One-Click Edition (development)
Opt-in AI setup and launch, hardware report, bounded dependency retry, and mocked regression tests. Native inference and platform installers remain unverified.

## 2.9.1 — Performance
Bound CPU library threads, preserve user overrides, stream validated GLB output, remove partial outputs on copy failure, and report elapsed inference time. Added regression tests. Real hardware benchmarks pending.

## 2.9.2
Override legacy xatlas 0.0.9 pin on Apple Silicon with binary 0.0.11; fail explicitly if unavailable instead of compiling the known failing legacy pin. Native inference pending.

## 3.0.0.dev1
Provisional coordinated headless runtime repair, ONNX support, visible diagnostics and memory-aware automatic resolution. Persistent inference and real hardware benchmarks remain pending.

## 3.0.0.dev2
Optional isolated Depth Anything V2 Small adapter, batch model reuse, adaptive image size, low-memory release, offline mode and four mocked regression tests. Depth maps are not yet fused into meshes; persistent TripoSR worker pending.

## 3.0.0.dev3
Shared cache configuration, external storage support, cache and backend auditing, advisory limit and free-space checks. Four regression tests. No automatic deletion or compression.

## 3.0.0.dev4
GLB export preflight, targeted Trimesh upgrade, three regression tests. Hardware inference validation pending.

## 3.0.0.dev5
Windows cache fix, legacy cache override handling, headless dependency filtering, compatible Trimesh constraints, deterministic memory tests and independent CI jobs. Three additional regression tests.

## 3.0.0.dev6
Live build monitor and three stage-parser tests; unbuffered CLI output. No additional AI downloads.

## 3.0.0.dev7
Optional geometry-only output, default in GUI, conservative closed-volume validation and three tests.
