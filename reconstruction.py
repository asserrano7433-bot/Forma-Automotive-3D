"""Adapter for a separately installed official TripoSR checkout."""
import argparse, subprocess, tempfile, sys, os
from pathlib import Path
import trimesh

def reconstruct(source, out, backend, python=sys.executable, device='cpu', resolution=128):
    source, out, backend = map(lambda p: Path(p).expanduser().resolve(), (source,out,backend))
    if not source.is_file() or source.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
        raise ValueError('Supply one PNG, JPEG or WebP photo')
    if out.suffix.lower() != '.glb' or out.exists():
        raise ValueError('Output must be a new GLB file')
    if not (backend/'run.py').is_file():
        raise ValueError('Provide an installed TripoSR checkout with --backend')
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([python,str(backend/'run.py'),str(source),'--device',device,'--output-dir',tmp,'--mc-resolution',str(resolution),'--model-save-format','glb'],cwd=backend,check=True)
        result=Path(tmp)/'0'/'mesh.glb'
        scene=trimesh.load(result,force='scene')
        if not scene.geometry or not any(len(g.faces) for g in scene.geometry.values()):
            raise ValueError('Backend returned no mesh')
        data=result.read_bytes()
        with out.open('xb') as f: f.write(data)
    return out

def main(args):
    p=argparse.ArgumentParser(prog='forma reconstruct'); p.add_argument('source'); p.add_argument('--out'); p.add_argument('--backend',default=os.environ.get('FORMA_TRIPOSR','~/TripoSR')); p.add_argument('--python'); p.add_argument('--device',choices=['cpu','cuda','mps'],default='cpu'); p.add_argument('--resolution',type=int,choices=[64,128,256],default=None); a=p.parse_args(args)
    from easy_setup import backend_python, ensure_ready, auto_resolution
    exe=backend_python(Path(a.backend).expanduser())
    a.python=a.python or (str(exe) if exe.is_file() else sys.executable)
    a.resolution=a.resolution or auto_resolution()
    a.out=a.out or str(Path(a.source).with_suffix('.glb'))
    try:
        if not Path(a.source).is_file() or Path(a.out).exists(): raise ValueError('Choose an existing photo and a new output file.')
        if not a.python or a.python == sys.executable:
            ensure_ready(Path(a.backend).expanduser(),exe)
            a.python=str(exe)
        else:
            ensure_ready(Path(a.backend).expanduser(),exe) if a.python==str(exe) else None
        print(reconstruct(a.source,a.out,a.backend,a.python,a.device,a.resolution))
    except (ValueError,OSError,subprocess.CalledProcessError) as e: p.exit(1,f'Reconstruction failed: {e}\n')
