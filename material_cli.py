import argparse
from pathlib import Path
import PIL  # Required to prevent silent GLB texture loss.
import trimesh
from materials import apply_preset, PRESETS

def main():
    p = argparse.ArgumentParser(description='Apply an explicit automotive material preset')
    p.add_argument('source'); p.add_argument('--mesh'); p.add_argument('--preset', choices=PRESETS); p.add_argument('--out')
    a = p.parse_args()
    scene = trimesh.load(a.source, force='scene', process=False)
    if not a.mesh:
        print('\n'.join(scene.geometry)); return
    if not a.preset or not a.out: p.error('--preset and --out required')
    out = Path(a.out)
    if out.exists() or out.suffix.lower() != '.glb' or out.resolve() == Path(a.source).resolve(): p.error('Choose a new GLB output path')
    apply_preset(scene, a.mesh, a.preset)
    scene.export(str(out))
    trimesh.load(str(out), force='scene', process=False)
    print(out)
if __name__ == '__main__': main()
