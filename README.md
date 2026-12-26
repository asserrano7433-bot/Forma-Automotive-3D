# Forma Automotive 3D 5 RC1

Local photo-to-3D vehicle reconstruction with solid matte clay GLB output, reference silhouette fitting and interactive browser preview.

## macOS / Linux
Install Python 3.11 and Git first if absent. Run:
```sh
curl -fL https://raw.githubusercontent.com/asserrano7433-bot/Forma-Automotive-3D/release/v5/install-release.sh -o /tmp/forma-install.sh && bash /tmp/forma-install.sh
```
Existing model caches are preserved. First AI setup requires internet and several GiB of free storage.

## Windows
Extract the source ZIP, run Launch.bat. Python 3.11, Git and native build tools may be needed for TripoSR.

## Use
Open http://127.0.0.1:8765, select vehicle photographs, choose resolution, generate and download GLB. The server is local only. Multiple photos are ranked and matched, not fused.

## Status
Release candidate, not certified production release. Native mobile apps, semantic part reconstruction and true multi-view fusion are unfinished. Single-view hidden geometry is inferred. Recognition is optional. See RELEASE_V5.md and HISTORY.md.
