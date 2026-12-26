"""Bounded, CPU-only wireframe preview of GLB scenes."""
import numpy as np
import trimesh
from pathlib import Path

def load_edges(path, limit=6000):
    if not 1 <= limit <= 20000: raise ValueError('Invalid preview limit')
    path=Path(path)
    if path.suffix.lower()!='.glb' or path.stat().st_size>100*1024**2: raise ValueError('Choose a GLB under 100 MiB')
    scene=trimesh.load(path,force='scene',process=False)
    chunks=[]; remaining=limit
    for node in scene.graph.nodes_geometry:
        matrix,name=scene.graph[node]; mesh=scene.geometry[name]
        if not isinstance(mesh,trimesh.Trimesh) or not len(mesh.faces): continue
        faces=mesh.faces[np.linspace(0,len(mesh.faces)-1,min(remaining,len(mesh.faces)),dtype=int)]
        points=trimesh.transform_points(mesh.vertices[faces].reshape(-1,3),matrix).reshape(-1,3,3)
        chunks.append(points); remaining-=len(points)
        if remaining<=0: break
    if not chunks: raise ValueError('No triangle meshes found')
    triangles=np.concatenate(chunks)
    if not np.isfinite(triangles).all(): raise ValueError('Nonfinite geometry')
    lo=triangles.min(axis=(0,1)); hi=triangles.max(axis=(0,1)); scale=float(max(hi-lo))
    if scale<=0: raise ValueError('Empty bounds')
    return (triangles-(lo+hi)/2)/scale

def project(triangles,yaw,pitch,width,height,zoom=1):
    c,s=np.cos(yaw),np.sin(yaw); a,b=np.cos(pitch),np.sin(pitch)
    rot=np.array([[c,0,s],[0,1,0],[-s,0,c]]) @ np.array([[1,0,0],[0,a,-b],[0,b,a]])
    p=triangles@rot; p=p[:,:,:2]*min(width,height)*.7*zoom
    p[:,:,0]+=width/2; p[:,:,1]=height/2-p[:,:,1]
    return p

def show(path):
    import tkinter as tk
    from tkinter import ttk
    triangles=load_edges(path); root=tk.Toplevel(); root.title('Forma — GLB wireframe preview'); root.geometry('800x600')
    ttk.Label(root,text='Drag to rotate • Scroll to zoom • Wireframe (sampled triangles)').pack()
    canvas=tk.Canvas(root,bg='#18212c',highlightthickness=0); canvas.pack(fill='both',expand=True)
    state=[.5,.3,1.,0,0]
    def draw(event=None):
        canvas.delete('all'); p=project(triangles,*state[:2],canvas.winfo_width(),canvas.winfo_height(),state[2]);
        for t in p: canvas.create_line(*t.flatten(),*t[0],fill='#86c5dd')
    def start(e): state[3:]=[e.x,e.y]
    def drag(e):
        state[0]+=(e.x-state[3])*.01; state[1]+=(e.y-state[4])*.01; start(e); draw()
    def wheel(e):
        state[2]=min(5,max(.2,state[2]*(1.1 if getattr(e,'num',0)==4 or getattr(e,'delta',0)>0 else 1/1.1))); draw()
    canvas.bind('<Configure>',draw); canvas.bind('<Button-1>',start); canvas.bind('<B1-Motion>',drag)
    for event in ('<MouseWheel>','<Button-4>','<Button-5>'): canvas.bind(event,wheel)
