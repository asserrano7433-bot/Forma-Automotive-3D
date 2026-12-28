"""Conservative geometry-only repair; reject meshes that are not closed volumes."""
import trimesh
import numpy as np

def close_boundary_loops(mesh):
    """Cap small simple boundary loops; reject branching or large openings."""
    edges=mesh.edges_sorted
    unique,counts=np.unique(edges,axis=0,return_counts=True)
    boundary=unique[counts==1]
    if not len(boundary) or len(boundary)>4096: return mesh
    import networkx as nx
    graph=nx.Graph(); graph.add_edges_from(boundary.tolist())
    vertices=mesh.vertices.tolist(); faces=mesh.faces.tolist()
    extent=float(np.linalg.norm(mesh.extents))
    for component in nx.connected_components(graph):
        sub=graph.subgraph(component)
        if len(component)<3 or len(component)>64 or any(d!=2 for _,d in sub.degree()): continue
        start=min(component); loop=[start]; prev=None; current=start
        while True:
            nxt=next(n for n in sub.neighbors(current) if n!=prev)
            if nxt==start: break
            if nxt in loop: break
            loop.append(nxt); prev,current=current,nxt
        if len(loop)!=len(component): continue
        points=mesh.vertices[loop]
        if np.linalg.norm(np.ptp(points,axis=0))>0.12*extent: continue
        center=points.mean(axis=0)
        # Only near-planar loops; avoid spanning complex body openings.
        _,_,basis=np.linalg.svd(points-center,full_matrices=False)
        if np.max(np.abs((points-center)@basis[-1]))>0.005*extent: continue
        idx=len(vertices); vertices.append(center.tolist())
        faces.extend([[loop[i],loop[(i+1)%len(loop)],idx] for i in range(len(loop))])
    candidate=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
    trimesh.repair.fix_normals(candidate)
    return candidate if candidate.is_volume else mesh

def precision_weld(mesh):
    """Try progressively coarser vertex welding, retaining all faces."""
    if mesh.is_watertight: return mesh
    extent=float(max(mesh.extents))
    if not np.isfinite(extent) or extent<=0: return mesh
    for tolerance in (1e-7,1e-6,1e-5,1e-4):
        candidate=mesh.copy()
        digits=int(np.ceil(-np.log10(extent*tolerance)))
        candidate.merge_vertices(digits_vertex=digits)
        if not candidate.nondegenerate_faces().all() or not candidate.unique_faces().all(): continue
        if candidate.is_watertight:
            trimesh.repair.fix_normals(candidate,multibody=True)
            if candidate.is_volume:
                print(f'Precision welding: {len(mesh.vertices)-len(candidate.vertices)} vertices joined; all faces retained',flush=True)
                return candidate
    return mesh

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
        mesh=precision_weld(mesh)
        for part in mesh.split(only_watertight=False,engine='networkx'):
            trimesh.repair.fix_winding(part)
            trimesh.repair.fill_holes(part)
            trimesh.repair.fix_normals(part)
            if not part.is_volume:
                repaired=close_boundary_loops(part)
                if repaired.is_volume:
                    print('Watertight repair: capped small planar boundary loops',flush=True)
                    part=repaired
            if not part.is_volume and not allow_open:
                from volume_repair import volumetric_repair
                part=volumetric_repair(part)
            if not part.is_volume and not allow_open:
                raise ValueError('Geometry is not a closed positive volume; try another photo or higher resolution')
            parts.append(part)
    if not parts: raise ValueError('No solid geometry')
    return trimesh.Scene(parts)
