"""Bounded smooth regional silhouette fitting, not semantic part reconstruction."""
import numpy as np

def local_refine(mesh,mask,angle,raster,iou,callback=None,pitch=0.):
    score=iou(mask,raster(mesh.vertices,mesh.faces,mask.shape,angle))
    report=dict(accepted=0,initial_iou=score,final_iou=score)
    if len(mesh.faces)>30000 or not mesh.is_volume: return mesh,report
    original=mesh.copy(); current=mesh.copy()
    extent=max(float(np.ptp(original.vertices,axis=0).max()),1e-9)
    axis=np.array([np.cos(angle),0,np.sin(angle)])
    vertical=np.array([np.sin(angle)*np.sin(pitch),np.cos(pitch),-np.cos(angle)*np.sin(pitch)])
    report['passes']=[]
    for step in (.008,.004,.002):
        if score>=.95: break
        before=score
        for direction,region in ((vertical,axis),(axis,vertical)):
            v0=np.asarray(original.vertices)
            q=v0@region
            span=max(float(np.ptp(q)),1e-9)
            for center in (.2,.5,.8):
                weights=np.exp(-.5*((q-(q.min()+center*span))/(.18*span))**2)
                best=current; best_score=score
                for sign in (-1,1):
                    candidate=current.copy()
                    candidate.vertices=np.asarray(current.vertices)+sign*step*extent*weights[:,None]*direction
                    if np.max(np.linalg.norm(candidate.vertices-v0,axis=1))>.025*extent: continue
                    if not candidate.is_volume or np.any(candidate.area_faces<=1e-15): continue
                    if abs(candidate.volume/original.volume-1)>.05: continue
                    if np.any(np.einsum('ij,ij->i',candidate.face_normals,original.face_normals)<.9): continue
                    value=iou(mask,raster(candidate.vertices,candidate.faces,mask.shape,angle))
                    if value>best_score+.002: best,best_score=candidate,value
                if best is not current:
                    current,score=best,best_score
                    report['accepted']+=1
        report['passes'].append(dict(step=step,iou=score))
        if score>before and callback: callback(current)
    report['final_iou']=score
    return current,report
