"""Bounded fallback for open meshes. Approximate, not reference-exact."""
import numpy as np
import trimesh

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
            print(f'Approximate volumetric repair at {resolution} cells; surface detail may change',flush=True)
            return candidate
        except (ValueError,RuntimeError,MemoryError): continue
    return mesh
