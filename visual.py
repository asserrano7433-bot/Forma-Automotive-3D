"""Desktop GUI; uses the installed CLI in a worker subprocess."""
import sys, subprocess, threading, queue
from pathlib import Path

def command(action, source='', output='', quality='Balanced'):
    base=[sys.executable,'-m','unified']
    if action=='setup': return base+['setup','--yes']
    if action=='reconstruct':
        if not source or not output: raise ValueError('Choose a photo and output file first.')
        if Path(output).exists(): raise ValueError('Choose a new output filename.')
        return base+['reconstruct',source,'--out',output,'--resolution',str({'Fast':64,'Balanced':128,'High':256}[quality])]
    raise ValueError('Unknown action')

def main():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    root=tk.Tk(); root.title('Forma Automotive 3D — Visual Edition'); root.geometry('720x530')
    source=tk.StringVar(); output=tk.StringVar(); quality=tk.StringVar(value='Balanced'); status=tk.StringVar(value='Ready'); events=queue.Queue()
    frame=ttk.Frame(root,padding=20); frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='FORMA / Picture to 3D',font=('TkDefaultFont',20,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Set up once, choose a photo, then generate a GLB.').pack(anchor='w',pady=8)
    def choose():
        p=filedialog.askopenfilename(filetypes=[('Photos','*.jpg *.jpeg *.png *.webp')]);
        if p: source.set(p); output.set(str(Path(p).with_suffix('.glb')))
    def save():
        p=filedialog.asksaveasfilename(defaultextension='.glb',filetypes=[('GLB','*.glb')]);
        if p: output.set(p)
    for label,var,fn in [('Photo',source,choose),('Save model as',output,save)]:
        ttk.Label(frame,text=label).pack(anchor='w'); row=ttk.Frame(frame); row.pack(fill='x',pady=4); ttk.Entry(row,textvariable=var).pack(side='left',fill='x',expand=True); ttk.Button(row,text='Browse',command=fn).pack(side='right')
    ttk.Label(frame,text='Quality (CPU)').pack(anchor='w'); ttk.Combobox(frame,textvariable=quality,values=['Fast','Balanced','High'],state='readonly').pack(anchor='w')
    buttons=ttk.Frame(frame); buttons.pack(fill='x',pady=12)
    log=tk.Text(frame,height=12,wrap='word'); log.pack(fill='both',expand=True)
    ttk.Label(frame,textvariable=status).pack(anchor='w')
    def start(action):
        if action=='setup' and not messagebox.askyesno('AI setup','Download external AI dependencies? Large downloads may be required.'): return
        try: cmd=command(action,source.get(),output.get(),quality.get())
        except ValueError as e: messagebox.showerror('Forma',str(e)); return
        for b in (setup,generate): b.configure(state='disabled')
        status.set('Working…'); log.delete('1.0','end')
        def worker():
            try:
                with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace') as p:
                    for line in p.stdout: events.put(('log',line))
                    events.put(('done',p.wait()))
            except Exception as e: events.put(('log',str(e))); events.put(('done',1))
        threading.Thread(target=worker,daemon=True).start()
    setup=ttk.Button(buttons,text='1. Set up AI',command=lambda:start('setup')); setup.pack(side='left')
    generate=ttk.Button(buttons,text='2. Generate 3D model',command=lambda:start('reconstruct')); generate.pack(side='right')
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
            if kind=='log': log.insert('end',val); log.see('end')
            else:
                status.set('Finished' if val==0 else 'Failed — see log'); setup.configure(state='normal'); generate.configure(state='normal')
        root.after(100,poll)
    poll(); root.mainloop()
if __name__=='__main__': main()
