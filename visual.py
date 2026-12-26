"""Desktop GUI; uses the installed CLI in a worker subprocess."""
import sys, subprocess, threading, queue
from pathlib import Path

def command(action, source='', output='', quality='Balanced', geometry_only=False, vehicle='auto'):
    base=[sys.executable,'-m','unified']
    if action=='setup': return base+['setup','--yes']
    if action=='reconstruct':
        if not source or not output: raise ValueError('Choose a photo and output file first.')
        if Path(output).exists(): raise ValueError('Choose a new output filename.')
        photos=[source] if isinstance(source,str) else list(source)
        return base+['reconstruct',photos[0],'--out',output]+[arg for p in photos[1:] for arg in ('--reference-photo',p)]+([] if quality=='Automatic' else ['--resolution',str({'Fast':64,'Balanced':128,'High':256}[quality])])+(['--geometry-only','--reference-lock'] if geometry_only else [])+['--vehicle',vehicle]
    raise ValueError('Unknown action')

def main():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    root=tk.Tk(); root.title('Forma Automotive 3D — Visual Edition'); root.geometry('720x530')
    photos=[]
    source=tk.StringVar(); output=tk.StringVar(); quality=tk.StringVar(value='Automatic'); status=tk.StringVar(value='Ready'); events=queue.Queue()
    frame=ttk.Frame(root,padding=20); frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='FORMA / Picture to 3D',font=('TkDefaultFont',20,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Choose one or multiple photos of the same vehicle and generate. First use prepares AI automatically.').pack(anchor='w',pady=8)
    def choose():
        p=filedialog.askopenfilenames(filetypes=[('Photos','*.jpg *.jpeg *.png *.webp')]);
        if p:
            from build_preview import output_name
            photos[:]=p
            source.set(p[0]); output.set(str(output_name(p[0])))
            status.set(f'{len(p)} reference photos selected')
    def save():
        p=filedialog.asksaveasfilename(defaultextension='.glb',filetypes=[('GLB','*.glb')]);
        if p: output.set(p)
    for label,var,fn in [('Reference photos',source,choose),('Save model as',output,save)]:
        ttk.Label(frame,text=label).pack(anchor='w'); row=ttk.Frame(frame); row.pack(fill='x',pady=4); ttk.Entry(row,textvariable=var).pack(side='left',fill='x',expand=True); ttk.Button(row,text='Browse',command=fn).pack(side='right')
    ttk.Label(frame,text='Quality (CPU)').pack(anchor='w'); ttk.Combobox(frame,textvariable=quality,values=['Automatic','Fast','Balanced','High'],state='readonly').pack(anchor='w')
    geometry_only=tk.BooleanVar(value=True)
    ttk.Checkbutton(frame,text='Solid geometry only (no textures)',variable=geometry_only).pack(anchor='w')
    from vehicle_type import TYPES
    vehicle=tk.StringVar(value='auto')
    ttk.Label(frame,text='Vehicle type (automatic by default)').pack(anchor='w')
    ttk.Combobox(frame,textvariable=vehicle,values=('auto','unknown',*TYPES),state='readonly').pack(anchor='w')
    buttons=ttk.Frame(frame); buttons.pack(fill='x',pady=12)
    log=tk.Text(frame,height=12,wrap='word'); log.pack(fill='both',expand=True)
    ttk.Label(frame,textvariable=status).pack(anchor='w')
    build=None
    preview_dir=None
    def start(action):
        nonlocal build, preview_dir
        if action=='setup' and not messagebox.askyesno('AI setup','Download external AI dependencies? Large downloads may be required.'): return
        try: cmd=command(action,photos if photos and source.get()==photos[0] else source.get(),output.get(),quality.get(),geometry_only.get(),vehicle.get())
        except ValueError as e: messagebox.showerror('Forma',str(e)); return
        for b in (generate,): b.configure(state='disabled')
        status.set('Working…'); log.delete('1.0','end')
        from build_window import BuildWindow
        if build is not None: build.window.destroy()
        import tempfile
        if preview_dir is not None: preview_dir.cleanup()
        preview_dir=tempfile.TemporaryDirectory(prefix='forma-preview-')
        preview_path=Path(preview_dir.name)/'mesh.json'
        build=BuildWindow(root,source.get(),preview_path)
        if action=='reconstruct': cmd+=['--preview-path',str(preview_path)]
        def worker():
            try:
                with subprocess.Popen([cmd[0],'-u',*cmd[1:]],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace') as p:
                    for line in p.stdout: events.put(('log',line))
                    events.put(('done',(p.wait(),cmd[cmd.index('--out')+1] if '--out' in cmd else None)))
            except Exception as e: events.put(('log',str(e))); events.put(('done',(1,None)))
        threading.Thread(target=worker,daemon=True).start()
    
    generate=ttk.Button(buttons,text='Generate 3D model',command=lambda:start('reconstruct')); generate.pack(side='right')
    def preview():
        p=filedialog.askopenfilename(filetypes=[('GLB model','*.glb')])
        if p:
            try:
                from preview import show
                show(p)
            except Exception as e: messagebox.showerror('Preview',str(e))
    ttk.Button(buttons,text='Preview GLB',command=preview).pack(side='left',padx=8)
    def poll():
        while not events.empty():
            kind,val=events.get()
            if kind=='log':
                log.insert('end',val); log.see('end')
                if build is not None: build.append(val)
            else:
                val,finished_path=val
                if build is not None: build.finish(val)
                status.set('Finished' if val==0 else 'Could not finish — see details; retry after correcting the issue'); generate.configure(state='normal')
                if val==0 and finished_path:
                    try:
                        from preview import show
                        show(finished_path)
                    except Exception as e: messagebox.showerror('Preview',str(e))
        root.after(100,poll)
    poll(); root.mainloop()
if __name__=='__main__': main()
