"""Explicit procedural components and strict appearance comparison."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import PIL  # Required to prevent silent GLB texture loss.
import trimesh

def digest(value):
    if value is None: return None
    a=np.asarray(value)
    return [list(a.shape),str(a.dtype),hashlib.sha256(a.tobytes()).hexdigest()]

def appearance(scene):
    result={}
    for name,m in scene.geometry.items():
        v=m.visual; mat=getattr(v,'material',None)
        result[name]={'uv':digest(getattr(v,'uv',None)), 'kind':v.kind}
        if v.kind in ('vertex','face'): result[name]['colors']=digest(getattr(v,v.kind+'_colors'))
        for k in ('baseColorFactor','baseColorTexture','metallicFactor','roughnessFactor','normalTexture','occlusionTexture','emissiveTexture','metallicRoughnessTexture','emissiveFactor','alphaMode','alphaCutoff','doubleSided','image','diffuse'):
            val=getattr(mat,k,None)
            result[name][k]=val if isinstance(val,(str,bool,int,float)) else digest(val)
    return result

def component(kind, size):
    if not np.isfinite(size) or size<=0: raise ValueError('size must be positive and finite')
    if kind=='tire':
        m=trimesh.creation.annulus(r_min=size*.28,r_max=size*.5,height=size*.32,sections=64); color=[35,35,35,255]; metal=0
    elif kind=='wheel':
        m=trimesh.creation.cylinder(radius=size*.5,height=size*.2,sections=64); color=[180,180,180,255]; metal=1
    else:
        ratios={'bumper':[1,.18,.15],'mirror':[1,.45,.65],'headlight':[1,.25,.55],'grille':[1,.12,.35],'trim':[1,.05,.05]}
        m=trimesh.creation.box(extents=np.array(ratios[kind])*size); color=[190,190,190,255]; metal=1
    m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=color,metallicFactor=metal,roughnessFactor=.35))
    return m

def main(command,args):
    p=argparse.ArgumentParser(prog='forma '+command)
    if command=='paintlock':
        p.add_argument('original'); p.add_argument('candidate'); a=p.parse_args(args)
        x,y=[appearance(trimesh.load(f,force='scene',process=False)) for f in (a.original,a.candidate)]
        changed=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)); print(json.dumps({'match':not changed,'changed_geometry':changed})); return int(bool(changed))
    p.add_argument('kind',choices=['tire','wheel','bumper','mirror','headlight','grille','trim']); p.add_argument('--size',type=float,required=True); p.add_argument('--out',required=True); a=p.parse_args(args)
    out=Path(a.out)
    if out.suffix.lower()!='.glb': p.error('GLB required')
    data=trimesh.Scene(component(a.kind,a.size)).export(file_type='glb')
    import io
    trimesh.load(io.BytesIO(data),file_type='glb',force='scene')
    with out.open('xb') as f: f.write(data)
    return 0
