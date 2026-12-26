# Forma Automotive 3D V2.1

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

Use actual mesh names from the listing. Choose fresh output paths. Material edits require PBR texture visuals; shared geometry instances can be affected. UV and texture maps are retained in memory, but complete round-trip fidelity is not guaranteed. Photo reconstruction, full PaintLock, USDZ and automatic component recognition are not implemented. No paid services are called. See SKILL.md for assistant workflow instructions.
