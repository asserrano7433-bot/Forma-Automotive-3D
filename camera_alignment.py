"""Pairwise approximate camera poses; not a globally aligned reconstruction."""
import numpy as np
def intrinsics(path):
    from PIL import Image,ImageOps
    with Image.open(path) as im:
        image=ImageOps.exif_transpose(im)
        image.thumbnail((1024,1024))
        w,h=image.size
    f=1.2*max(w,h)
    return np.array([[f,0,w/2],[0,f,h/2],[0,0,1]],dtype=float)
def triangulate_pair(a,b,pa,pb):
    import cv2
    ka,kb=intrinsics(a),intrinsics(b)
    x=cv2.undistortPoints(np.asarray(pa,dtype=float).reshape(-1,1,2),ka,None).reshape(-1,2)
    y=cv2.undistortPoints(np.asarray(pb,dtype=float).reshape(-1,1,2),kb,None).reshape(-1,2)
    if len(x)<12: return None
    e,mask=cv2.findEssentialMat(x,y,np.eye(3),method=cv2.RANSAC,prob=.999,threshold=.002)
    if e is None or e.shape!=(3,3) or mask is None: return None
    count,r,t,mask=cv2.recoverPose(e,x,y,np.eye(3),mask=mask)
    if count<12 or count<.5*len(x): return None
    keep=mask.ravel()!=0
    x,y=x[keep],y[keep]
    p1=np.column_stack((np.eye(3),np.zeros(3)))
    p2=np.column_stack((r,t))
    h=cv2.triangulatePoints(p1,p2,x.T,y.T)
    valid=np.abs(h[3])>1e-9
    pts=(h[:3,valid]/h[3,valid]).T
    x,y=x[valid],y[valid]
    q=pts@r.T+t.ravel()
    valid=np.isfinite(pts).all(axis=1)&(pts[:,2]>0)&(q[:,2]>0)
    pts,q,x,y=pts[valid],q[valid],x[valid],y[valid]
    if len(pts)<12: return None
    err=np.maximum(np.linalg.norm(pts[:,:2]/pts[:,2,None]-x,axis=1),np.linalg.norm(q[:,:2]/q[:,2,None]-y,axis=1))
    rays1=pts/np.linalg.norm(pts,axis=1)[:,None]
    rays2=(q@r)/np.linalg.norm(q,axis=1)[:,None]
    angles=np.degrees(np.arccos(np.clip((rays1*rays2).sum(axis=1),-1,1)))
    keep=(err<.004)&(angles>1)
    if keep.sum()<12: return None
    return r,t,pts[keep]
