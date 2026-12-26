"""Conservative geometry-only repair; reject meshes that are not closed volumes."""
import trimesh
import numpy as np

def solid_scene(scene, allow_open=False):
    try:
        import networkx
    except ImportError as exc:
        raise ValueError('Mesh connectivity requires NetworkX. Install networkx>=3.4,<4 in the Forma environment.') from exc
    parts=[]
    for node in scene.graph.nodes_geometry:
        transform,name=scene.graph[node]
        g=scene.geometry[name]
        if not isinstance(g,trimesh.Trimesh): continue
        mesh=trimesh.Trimesh(vertices=g.vertices.copy(),faces=g.faces.copy(),process=False)
        mesh.apply_transform(transform)
        if not np.isfinite(mesh.vertices).all(): raise ValueError('Nonfinite geometry')
        mesh.merge_vertices()
        mesh.update_faces(mesh.nondegenerate_faces() & mesh.unique_faces())
        mesh.remove_unreferenced_vertices()
        for part in mesh.split(only_watertight=False,engine='networkx'):
            trimesh.repair.fix_winding(part)
            trimesh.repair.fill_holes(part)
            trimesh.repair.fix_normals(part)
            if not part.is_volume and not allow_open:
                raise ValueError('Geometry is not a closed positive volume; try another photo or higher resolution')
            parts.append(part)
    if not parts: raise ValueError('No solid geometry')
    return trimesh.Scene(parts)
