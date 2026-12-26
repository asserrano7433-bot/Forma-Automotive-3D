"""Lightweight Tk build monitor; progress is stage-based, never fabricated."""
import time, json
from pathlib import Path

STAGES=('Preparing AI','Background removal','AI reconstruction','Mesh extraction','GLB export','Finished')

def detect_stage(line):
    s=line.lower()
    for i,words in reversed(list(enumerate((('checking cached','downloading','preparing','installing'),('background removal','removing background'),('running model','reconstructing','ai reconstruction'),('extracting mesh','mesh extraction'),('exporting mesh','glb export','repairing solid geometry'))))):
        if any(w in s for w in words): return i
    return None

class BuildWindow:
    def __init__(self,root,source,preview_path=None):
        import tkinter as tk
        from tkinter import ttk
        self.window=tk.Toplevel(root); self.window.title('Forma — Live Build'); self.window.geometry('950x850')
        self.window.protocol('WM_DELETE_WINDOW',self.window.withdraw)
        self.started=time.monotonic(); self.stage=0; self.done=False
        frame=ttk.Frame(self.window,padding=16); frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='LIVE 3D BUILD',font=('TkDefaultFont',20,'bold')).pack(anchor='w')
        self.status=tk.StringVar(value='Preparing AI'); self.elapsed=tk.StringVar()
        ttk.Label(frame,textvariable=self.status).pack(anchor='w')
        ttk.Label(frame,textvariable=self.elapsed).pack(anchor='w')
        self.progress=ttk.Progressbar(frame,mode='indeterminate'); self.progress.pack(fill='x',pady=8); self.progress.start(15)
        self.steps=[]
        for name in STAGES:
            label=ttk.Label(frame,text='○ '+name); label.pack(anchor='w'); self.steps.append(label)
        self.preview_path=Path(preview_path) if preview_path else None
        self.triangles=[]; self.stamp=None; self.angle=0
        self.canvas=tk.Canvas(frame,height=230,background='#20252c',highlightthickness=0)
        self.canvas.pack(fill='x',pady=4)
        self.canvas.create_text(180,110,text='Waiting for first extracted mesh',fill='white')
        self.photo=None
        try:
            from PIL import Image,ImageTk,ImageOps
            with Image.open(source) as im:
                image=ImageOps.exif_transpose(im).convert('RGB'); image.thumbnail((320,180))
                self.photo=ImageTk.PhotoImage(image)
            ttk.Label(frame,image=self.photo).pack(anchor='w',pady=6)
        except (OSError,ValueError): pass
        area=ttk.Frame(frame); area.pack(fill='both',expand=True)
        self.log=tk.Text(area,height=10,wrap='word'); self.log.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(area,command=self.log.yview); scroll.pack(side='right',fill='y'); self.log.configure(yscrollcommand=scroll.set)
        self.tick()
    def tick(self):
        self.elapsed.set(f'Elapsed: {int(time.monotonic()-self.started)} seconds')
        self.render()
        if not self.done: self.window.after(1000,self.tick)
    def render(self):
        if self.preview_path and self.preview_path.exists():
            try:
                stamp=self.preview_path.stat().st_mtime_ns
                if stamp!=self.stamp:
                    self.triangles=json.loads(self.preview_path.read_text()); self.stamp=stamp
            except (OSError,ValueError): pass
        if not self.triangles: return
        from build_preview import project
        self.angle+=0.18
        self.canvas.delete('all')
        for coords in project(self.triangles,self.angle,max(2,self.canvas.winfo_width()),230):
            self.canvas.create_polygon(*coords,fill='#a5aeb8',outline='#424b56',width=0.4)
    def append(self,line):
        self.log.insert('end',line); self.log.see('end')
        if int(self.log.index('end-1c').split('.')[0])>2000: self.log.delete('1.0','501.0')
        stage=detect_stage(line)
        if stage is not None and stage>=self.stage:
            self.stage=stage; self.status.set(STAGES[stage])
            for i,label in enumerate(self.steps): label.configure(text=('• ' if i==stage else '○ ')+STAGES[i])
    def finish(self,code):
        self.done=True; self.progress.stop(); self.tick()
        self.status.set('Build finished' if code==0 else 'Build failed — see log')
        if code==0:
            for i,label in enumerate(self.steps): label.configure(text=('✓ ' if i==5 else '○ ')+STAGES[i])
