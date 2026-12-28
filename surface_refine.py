"""Conservative smoothing with crease locks and bounded displacement."""
import numpy as np
def refine_surface(mesh):
    from scipy.sparse import coo_matrix
    if not mesh.is_volume or len(mesh.faces)>250000: return mesh
    v=np.asarray(mesh.vertices).copy()
    edges=mesh.edges_unique
    if not len(edges): return mesh
    locked=np.zeros(len(v),dtype=bool)
    sharp=mesh.face_adjacency_edges[mesh.face_adjacency_angles>np.deg2rad(25)]
    locked[sharp.ravel()]=True
    a,b=edges.T
    adj=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(len(v),len(v))).tocsr()
    degree=np.asarray(adj.sum(axis=1)).ravel()
    locked|=degree==0
    limit=.15*float(np.median(mesh.edges_unique_length))
    if not np.isfinite(limit) or limit<=0: return mesh
    w=v.copy()
    for factor in (.25,-.26,.25,-.26):
        delta=(adj@w/np.maximum(degree,1)[:,None]-w)*factor
        delta[locked]=0
        offset=w+delta-v
        length=np.linalg.norm(offset,axis=1)
        w=v+offset*np.minimum(1,limit/np.maximum(length,1e-15))[:,None]
    candidate=mesh.copy()
    candidate.vertices=w
    if not candidate.is_volume or abs(candidate.volume-mesh.volume)>.01*mesh.volume: return mesh
    if np.any(candidate.area_faces<=1e-15): return mesh
    if np.any(np.einsum('ij,ij->i',candidate.face_normals,mesh.face_normals)<.8): return mesh
    return candidate

def refine_scene(scene):
    for name,mesh in list(scene.geometry.items()):
        scene.geometry[name]=refine_surface(mesh)
    return scene
