"""Bounded orthographic reference fitting; no claims of calibrated camera recovery."""
import numpy as np
from PIL import Image, ImageDraw, ImageOps
import trimesh

def mask_from_photo(path, size=96):
    with Image.open(path) as im:
        im=ImageOps.exif_transpose(im).convert('RGBA')
        im.thumbnail((size,size))
        a=np.asarray(im)
    mask=a[:,:,3]>127
    if mask.all() or not mask.any(): return None
    return mask

def iou(a,b):
    union=np.count_nonzero(a|b)
    return float(np.count_nonzero(a&b)/union) if union else 0.

def landmarks(mask):
    """Silhouette extrema only, not semantic wheel detections."""
    y,x=np.where(mask)
    if not len(x): raise ValueError('Empty silhouette')
    return {'left':int(x.min()),'right':int(x.max()),'roof':int(y.min()),'ground':int(y.max())}

def raster(vertices,faces,shape,angle,stretch=1.,pitch=0.,perspective=0.):
    h,w=shape
    c,s=np.cos(angle),np.sin(angle)
    v=vertices-(vertices.min(axis=0)+vertices.max(axis=0))/2
    x=(v[:,0]*c+v[:,2]*s)*stretch
    z=-v[:,0]*s+v[:,2]*c
    y=-(v[:,1]*np.cos(pitch)-z*np.sin(pitch))
    if perspective:
        depth=v[:,1]*np.sin(pitch)+z*np.cos(pitch)
        extent=max(float(np.ptp(v,axis=0).max()),1e-9)
        weight=1.+perspective*depth/extent
        if np.any(weight<=0): raise ValueError('Camera intersects geometry')
        x=x/weight; y=y/weight
    scale=min((w-4)/max(np.ptp(x),1e-9),(h-4)/max(np.ptp(y),1e-9))
    x=x-(x.min()+x.max())/2
    y=y-(y.min()+y.max())/2
    xy=np.column_stack((x*scale+(w-1)/2,y*scale+(h-1)/2))
    try:
        import cv2
        image=np.zeros((h,w),dtype=np.uint8)
        polygons=np.rint(xy[faces]*16).astype(np.int32)
        # Separate fills preserve the union of overlapping triangles.
        for polygon in polygons: cv2.fillConvexPoly(image,polygon,1,shift=4)
        return image.astype(bool)
    except ImportError: pass
    image=Image.new('1',(w,h)); draw=ImageDraw.Draw(image)
    for face in faces: draw.polygon([tuple(p) for p in xy[face]],fill=1)
    return np.asarray(image,dtype=bool)

def refine(scene,mask,depth=None,callback=None,vehicle='unknown'):
    """Fit bounded global horizontal scale; preserve topology and reject worse scores."""
    mesh=scene.to_geometry()
    if not isinstance(mesh,trimesh.Trimesh) or not mesh.is_volume: return scene,{'status':'skipped: not a single valid combined volume'}
    if mask is None: return scene,{'status':'skipped: no alpha foreground mask'}
    mask=np.asarray(mask,dtype=bool)
    if not mask.any() or mask.all(): return scene,{'status':'skipped: invalid mask'}
    # Normalize crop to remove unknown image translation and scale.
    y,x=np.where(mask); mask=mask[y.min():y.max()+1,x.min():x.max()+1]
    mask=np.asarray(Image.fromarray(mask).resize((max(8,round(88*mask.shape[1]/max(mask.shape))),max(8,round(88*mask.shape[0]/max(mask.shape)))),Image.Resampling.NEAREST))
    mask=np.pad(mask,2)
    # Limit runtime: skip expensive meshes rather than use incomplete triangle coverage.
    if len(mesh.faces)>60000: return scene,{'status':'skipped: mesh exceeds fitting budget'}
    v=np.asarray(mesh.vertices); faces=mesh.faces
    baseline,angle,pitch,perspective=perspective_search(v,faces,mask)
    def fitted_raster(vertices,faces,shape,angle,stretch=1.):
        return raster(vertices,faces,shape,angle,stretch,pitch,perspective)
    best=baseline; factor=1.
    from vehicle_type import scale_candidates
    for k in scale_candidates(vehicle):
        score=iou(mask,fitted_raster(v,faces,mask.shape,angle,k))
        if score>best+0.005: best,factor=score,k
    report={'status':'unchanged','baseline_iou':baseline,'final_iou':baseline,'landmarks':landmarks(mask),'depth_used':False,'yaw_degrees':float(np.degrees(angle)%360),'pitch_degrees':float(np.degrees(pitch)),'perspective_strength':float(perspective)}
    # Depth is diagnostic only until a calibrated visibility/depth renderer exists.
    if depth is not None:
        d=np.asarray(depth)
        if d.ndim==2 and np.isfinite(d).all(): report['relative_depth_range']=float(np.ptp(d))
    if factor!=1.:
        candidate=mesh.copy()
        axis=np.array([np.cos(angle),0,np.sin(angle)])
        center=v.mean(axis=0)
        candidate.vertices=v+((v-center)@axis)[:,None]*axis[None,:]*(factor-1)
        if candidate.is_volume:
            scene=trimesh.Scene(candidate); report.update(status='refined',final_iou=best,scale=factor)
            if callback: callback(scene)
    from local_fit import local_refine
    candidate,local=local_refine(scene.to_geometry(),mask,angle,fitted_raster,iou,callback=(lambda m:callback(trimesh.Scene(m))) if callback else None,pitch=pitch)
    report['local_fit']=local
    if local['accepted']:
        scene=trimesh.Scene(candidate)
        report.update(status='locally refined',final_iou=local['final_iou'])
        if callback: callback(scene)
    combined=scene.to_geometry()
    projected=fitted_raster(combined.vertices,combined.faces,mask.shape,angle)
    report['final_iou']=iou(mask,projected)
    report['missing_fraction']=float(np.count_nonzero(mask & ~projected)/max(1,np.count_nonzero(mask)))
    report['excess_fraction']=float(np.count_nonzero(projected & ~mask)/max(1,np.count_nonzero(projected)))
    report['comparison_mask']=np.where(mask & projected,1,np.where(mask,2,np.where(projected,3,0))).tolist()
    return scene,report

def camera_search(vertices,faces,mask):
    """Search a connected proxy, then verify shortlisted poses on original geometry."""
    pv,pf=vertices,faces
    if len(faces)>2500:
        try:
            proxy=trimesh.Trimesh(vertices=vertices,faces=faces,process=False).simplify_quadric_decimation(face_count=2500)
            if len(proxy.faces): pv,pf=proxy.vertices,proxy.faces
        except (ImportError,ValueError,RuntimeError): pass
    cache={}
    def evaluate(yaw,pitch,full=False):
        key=(round(float(yaw),8),round(float(pitch),8),full)
        if key not in cache:
            v,f=(vertices,faces) if full else (pv,pf)
            cache[key]=iou(mask,raster(v,f,mask.shape,yaw,pitch=pitch))
        return cache[key],yaw,pitch
    ranked=sorted((evaluate(yaw,pitch) for pitch in np.radians([-20,0,20,40]) for yaw in np.arange(16)*np.pi/8),reverse=True)
    candidates=ranked[:4]
    for _,yaw,pitch in ranked[:2]:
        candidates.extend(evaluate(yaw+dy,pitch+dp) for dy in np.radians([-10,0,10]) for dp in np.radians([-10,0,10]))
    shortlist=sorted(set(candidates),reverse=True)[:5]
    return max(evaluate(yaw,pitch,True) for _,yaw,pitch in shortlist)

def perspective_search(vertices,faces,mask):
    """Estimate bounded perspective strength, not physical camera intrinsics."""
    score,yaw,pitch=camera_search(vertices,faces,mask)
    best=(score,yaw,pitch,0.)
    for strength in (.15,.3,.5,.75):
        value=iou(mask,raster(vertices,faces,mask.shape,yaw,pitch=pitch,perspective=strength))
        if value>best[0]+.002: best=(value,yaw,pitch,strength)
    return best

def silhouette_audit(scene,mask):
    """Recompute outline agreement on the actual exported geometry."""
    if mask is None or not mask.any() or mask.all(): return None
    y,x=np.where(mask)
    mask=mask[y.min():y.max()+1,x.min():x.max()+1]
    mask=np.asarray(Image.fromarray(mask).resize((max(8,round(88*mask.shape[1]/max(mask.shape))),max(8,round(88*mask.shape[0]/max(mask.shape)))),Image.Resampling.NEAREST))
    mask=np.pad(mask,2)
    mesh=scene.to_geometry()
    if not isinstance(mesh,trimesh.Trimesh) or not len(mesh.faces): return None
    if len(mesh.faces)>30000:
        try: mesh=mesh.simplify_quadric_decimation(face_count=30000)
        except (ImportError,ValueError,RuntimeError): return None
    score,_,_,_=perspective_search(mesh.vertices,mesh.faces,mask)
    return float(score)
