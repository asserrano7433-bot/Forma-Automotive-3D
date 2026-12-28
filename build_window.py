"""Lightweight Tk build monitor; progress is stage-based, never fabricated."""
import time, json
from pathlib import Path

STAGES=('Preparing AI','Background removal','AI reconstruction','Mesh extraction','GLB export','Finished')

DESCRIPTIONS=(
    'Checking the local AI runtime, dependencies and cached model weights.',
    'Separating the subject from the photograph background.',
    'Estimating the three-dimensional shape from the reference photograph.',
    'Extracting triangular geometry from the estimated shape.',
    'Repairing geometry, comparing the reference when available, and exporting the GLB.',
    'The model has been saved successfully.'
)

def describe(line,stage):
    s=line.lower()
    if 'repairing solid geometry' in s: return 'Checking connected components, repairing winding and closing small holes.'
    if 'comparing reference silhouette' in s: return 'Comparing the projected mesh outline with the available reference mask.'
    if 'reference fit:' in s: return 'Reference comparison completed. See the log for scores or skip reasons.'
    if 'raw geometry preview available' in s: return 'The first extracted mesh is available in the right viewport.'
    return DESCRIPTIONS[stage]

def detect_stage(line):
    s=line.lower()
    for i,words in reversed(list(enumerate((('checking cached','downloading','preparing','installing'),('background removal','removing background'),('running model','reconstructing','ai reconstruction'),('extracting mesh','mesh extraction'),('exporting mesh','glb export','repairing solid geometry'))))):
        if any(w in s for w in words): return i
    return None

class BuildWindow:
    def __init__(self,root,source,preview_path=None):
        import tkinter as tk
        from tkinter import ttk
        self.window=tk.Toplevel(root); self.window.title('Forma — Live Build'); self.window.geometry('1050x720')
        self.window.protocol('WM_DELETE_WINDOW',self.window.withdraw)
        self.started=time.monotonic(); self.stage=0; self.done=False
        frame=ttk.Frame(self.window,padding=16); frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='LIVE 3D BUILD',font=('TkDefaultFont',20,'bold')).pack(anchor='w')
        self.status=tk.StringVar(value='Preparing AI'); self.elapsed=tk.StringVar()
        ttk.Label(frame,textvariable=self.status).pack(anchor='w')
        ttk.Label(frame,textvariable=self.elapsed).pack(anchor='w')
        self.progress=ttk.Progressbar(frame,mode='indeterminate'); self.progress.pack(fill='x',pady=8); self.progress.start(15)
        self.description=tk.StringVar(value=DESCRIPTIONS[0])
        ttk.Label(frame,textvariable=self.description,wraplength=950,justify='left').pack(fill='x',anchor='w',pady=(0,10))
        views=ttk.Frame(frame); views.pack(fill='both',expand=True)
        views.columnconfigure(0,weight=1,uniform='view'); views.columnconfigure(1,weight=1,uniform='view'); views.rowconfigure(0,weight=1)
        left=ttk.LabelFrame(views,text='Original photograph',padding=8); left.grid(row=0,column=0,sticky='nsew',padx=(0,5))
        right=ttk.LabelFrame(views,text='Live 3D geometry',padding=8); right.grid(row=0,column=1,sticky='nsew',padx=(5,0))
        self.steps=[]
        stages=ttk.Frame(frame); stages.pack(fill='x',pady=5)
        for name in STAGES:
            label=ttk.Label(stages,text='○ '+name); label.pack(side='left',expand=True); self.steps.append(label)
        self.preview_path=Path(preview_path) if preview_path else None
        self.triangles=[]; self.stamp=None; self.angle=0
        self.canvas=tk.Canvas(right,height=300,background='#20252c',highlightthickness=0)
        self.canvas.pack(fill='both',expand=True,pady=4)
        self.canvas.create_text(180,110,text='Waiting for first extracted mesh',fill='white')
        self.photo=None
        try:
            from PIL import Image,ImageTk,ImageOps
            with Image.open(source) as im:
                image=ImageOps.exif_transpose(im).convert('RGB'); image.thumbnail((460,320))
                self.photo=ImageTk.PhotoImage(image)
            ttk.Label(left,image=self.photo).pack(expand=True,pady=6)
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
        for coords in project(self.triangles,self.angle,max(2,self.canvas.winfo_width()),max(2,self.canvas.winfo_height())):
            self.canvas.create_polygon(*coords,fill='#a5aeb8',outline='#424b56',width=0.4)
    def append(self,line):
        if line.startswith('Vehicle type:') or line.startswith('Vehicle recognition unavailable:'):
            self.description.set(line.strip())
        self.log.insert('end',line); self.log.see('end')
        if int(self.log.index('end-1c').split('.')[0])>2000: self.log.delete('1.0','501.0')
        stage=detect_stage(line)
        if stage is not None and stage>=self.stage:
            self.stage=stage; self.status.set(STAGES[stage])
            for i,label in enumerate(self.steps): label.configure(text=('• ' if i==stage else '✓ ' if i<stage else '○ ')+STAGES[i])
        if stage is not None or any(k in line.lower() for k in ('reference fit:','comparing reference silhouette','raw geometry preview available')):
            self.description.set(describe(line,self.stage))
    def finish(self,code):
        self.done=True; self.progress.stop(); self.tick()
        self.status.set('Build finished' if code==0 else 'Build failed — see log')
        self.description.set(DESCRIPTIONS[-1] if code==0 else 'Build stopped. Review the error in the log below.')
        if code==0:
            self.progress.configure(mode='determinate',maximum=100,value=100)
            self.steps[-1].configure(text='✓ '+STAGES[-1])
