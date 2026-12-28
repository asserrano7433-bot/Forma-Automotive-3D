"""Measure export integrity without claiming photographic fidelity."""
import numpy as np
def inspect_quality(scene):
    import trimesh
    parts=[]
    for name,m in scene.geometry.items():
        if not isinstance(m,trimesh.Trimesh): continue
        parts.append(dict(name=name,vertices=len(m.vertices),triangles=len(m.faces),watertight=bool(m.is_watertight),positive_volume=bool(m.is_volume),finite=bool(np.isfinite(m.vertices).all()),degenerate_faces=int((m.area_faces<=1e-15).sum())))
    return dict(parts=parts,triangles=sum(p['triangles'] for p in parts),closed_volume_pass=bool(parts) and all(p['watertight'] and p['positive_volume'] and p['finite'] and not p['degenerate_faces'] for p in parts),photographic_accuracy='not verified',self_intersections='not tested',component_accuracy='not verified')
