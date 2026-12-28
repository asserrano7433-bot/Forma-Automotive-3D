"""Bounded fallback for open meshes. Approximate, not reference-exact."""
import numpy as np
import trimesh

def deviation(source, candidate, limit=24000):
    """Symmetric sampled vertex distance, normalized by source extent."""
    from scipy.spatial import cKDTree
    extent=float(max(source.extents))
    if extent<=0: return float('inf'),float('inf')
    def points(mesh):
        v=mesh.vertices
        return v[np.linspace(0,len(v)-1,min(limit,len(v)),dtype=int)]
    a,b=points(source),points(candidate)
    # Query full vertex sets to avoid errors from subsampling the target.
    d1=cKDTree(candidate.vertices).query(a,workers=1)[0]
    d2=cKDTree(source.vertices).query(b,workers=1)[0]
    return max(float(np.quantile(d1,.95)),float(np.quantile(d2,.95)))/extent,max(float(d1.max()),float(d2.max()))/extent

def sharp_edge_error(source,candidate,pitch):
    """Measure proximity of original crease samples to reconstructed surface vertices."""
    from scipy.spatial import cKDTree
    edges=source.face_adjacency_edges[source.face_adjacency_angles>np.deg2rad(40)]
    if not len(edges): return 0.0
    edges=edges[np.linspace(0,len(edges)-1,min(12000,len(edges)),dtype=int)]
    points=source.vertices[edges].mean(axis=1)
    distances=cKDTree(candidate.vertices).query(points,workers=1)[0]
    return float(np.quantile(distances,.95)/pitch)

def volumetric_repair(mesh):
    from scipy import ndimage
    from skimage.measure import marching_cubes
    extent=float(max(mesh.extents))
    if not np.isfinite(extent) or extent<=0 or len(mesh.faces)>150000: return mesh
    for resolution in (64,96):
        pitch=extent/resolution
        try:
            vox=mesh.voxelized(pitch,method='subdivide')
            if np.prod(vox.shape)>128**3: continue
            surface=np.pad(vox.matrix,3)
            filled=ndimage.binary_fill_holes(ndimage.binary_closing(surface,iterations=1)|surface)
            if not filled.any(): continue
            vertices,faces,_,_=marching_cubes(filled.astype(np.float32),level=.5)
            vertices=vox.indices_to_points(vertices-3)
            candidate=trimesh.Trimesh(vertices=vertices,faces=faces,process=True)
            trimesh.repair.fix_normals(candidate,multibody=True)
            if not candidate.is_volume: continue
            # Reject substantial changes to bounding dimensions.
            if np.max(np.abs(candidate.extents-mesh.extents))>4*pitch: continue
            p95,worst=deviation(mesh,candidate)
            print(f'Vertex deviation: p95={p95:.2%}, max={worst:.2%}',flush=True)
            if p95>0.035 or worst>0.10: continue
            crease_error=sharp_edge_error(mesh,candidate,pitch)
            print(f'Crease proximity error: {crease_error:.2f} voxel widths',flush=True)
            if crease_error>2.5: continue
            print(f'Approximate volumetric repair at {resolution} cells; surface detail may change',flush=True)
            return candidate
        except (ValueError,RuntimeError,MemoryError): continue
    return mesh
