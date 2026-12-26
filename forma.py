import argparse, json, pathlib
import numpy as np
import PIL  # Required to prevent silent GLB texture loss.
import trimesh

def inspect(scene):
    return {'geometry': [{ 'name': k, 'vertices': len(m.vertices), 'faces': len(m.faces), 'watertight': bool(m.is_watertight), 'finite': bool(np.isfinite(m.vertices).all()), 'material': str(getattr(getattr(m.visual,'material',None),'name',None))} for k,m in scene.geometry.items() if isinstance(m,trimesh.Trimesh)], 'bounds': scene.bounds.tolist() if scene.bounds is not None else None}

def main():
    p=argparse.ArgumentParser(); p.add_argument('command',choices=['verify','repair','export']); p.add_argument('source'); p.add_argument('--out'); a=p.parse_args()
    s=trimesh.load(a.source,force='scene',process=False)
    print(json.dumps(inspect(s),indent=2))
    if a.command!='verify':
        if not a.out: p.error('--out required')
        if pathlib.Path(a.out).exists(): p.error("output already exists")
        if pathlib.Path(a.source).resolve()==pathlib.Path(a.out).resolve(): p.error('preserve original; choose another output')
        if pathlib.Path(a.out).suffix.lower()!='.glb': p.error('output must be GLB')
        if a.command=='repair':
            for m in s.geometry.values():
                if isinstance(m,trimesh.Trimesh):
                    m.update_faces(m.nondegenerate_faces() & m.unique_faces()); m.remove_unreferenced_vertices()
        s.export(a.out); result=trimesh.load(a.out,force='scene',process=False); print(json.dumps(inspect(result),indent=2))
if __name__=='__main__': main()
