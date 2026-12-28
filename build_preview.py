"""Bounded geometry snapshots for the live build monitor."""
import json
from pathlib import Path

def output_name(source):
    p=Path(source).expanduser()
    candidate=p.with_name(p.stem+'+.glb')
    n=2
    while candidate.exists():
        candidate=p.with_name(p.stem+'+'+str(n)+'.glb'); n+=1
    return candidate

def snapshot(scene,path):
    import numpy as np
    mesh=scene.to_geometry()
    if not hasattr(mesh,'faces') or not len(mesh.faces): return
    # Never sample disconnected faces. Prefer a continuous decimated surface.
    if len(mesh.faces)>12000:
        try:
            mesh=mesh.simplify_quadric_decimation(face_count=12000)
        except (ImportError,ValueError,RuntimeError):
            # Preserve the last bounded preview rather than allocating an unbounded snapshot.
            return
    triangles=mesh.vertices[mesh.faces]
    if not np.isfinite(triangles).all(): return
    path=Path(path); tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(triangles.tolist()))
    tmp.replace(path)

def project(triangles,angle,width,height):
    import numpy as np
    t=np.asarray(triangles,dtype=float)
    if not t.size: return []
    t=t-(t.min(axis=(0,1))+t.max(axis=(0,1)))/2
    scale=max(float(np.ptp(t,axis=(0,1)).max()),1e-9)
    c,s=np.cos(angle),np.sin(angle)
    x=t[:,:,0]*c+t[:,:,2]*s
    z=-t[:,:,0]*s+t[:,:,2]*c
    y=t[:,:,1]*0.94-z*0.34
    depth=t[:,:,1]*0.34+z*0.94
    factor=min(width,height)*0.75/scale
    coords=np.stack((x*factor+width/2,-y*factor+height/2),axis=-1)
    return coords[np.argsort(depth.mean(axis=1))].reshape(-1,6).tolist()
