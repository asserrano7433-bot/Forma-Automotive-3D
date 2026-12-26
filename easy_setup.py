"""Guided installation of a separate TripoSR environment."""
import argparse, os, shutil, subprocess, sys, platform
from pathlib import Path

def backend_path():
    return Path(os.environ.get('FORMA_TRIPOSR', str(Path.home()/ 'TripoSR'))).expanduser()

def backend_python(root):
    return root / '.venv' / ('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def run(cmd, **kw):
    subprocess.run([str(x) for x in cmd], check=True, **kw)

def setup(python=None):
    root=backend_path(); exe=backend_python(root)
    if not shutil.which('git'): raise ValueError('Install Git first.')
    if python is None:
        python=shutil.which('python3.11') or (sys.executable if sys.version_info[:2]==(3,11) else None)
        if python is None and os.name=='nt' and shutil.which('py'): python=['py','-3.11']
    if not python: raise ValueError('Python 3.11 required. On Mac: brew install python@3.11. On Windows: install Python 3.11 from python.org.')
    cmd=python if isinstance(python,list) else [python]
    if not (root/'run.py').is_file():
        if root.exists(): raise ValueError(f'{root} exists but is not a TripoSR checkout.')
        run(['git','clone','https://github.com/VAST-AI-Research/TripoSR.git',root])
    if not exe.exists(): run(cmd+['-m','venv',root/'.venv'])
    run([exe,'-m','pip','install','--upgrade','pip','setuptools','wheel'])
    run([exe,'-m','pip','install','torch','torchvision'])
    run([exe,'-m','pip','install','-r',root/'requirements.txt'],cwd=root)
    run([exe,root/'run.py','--help'],cwd=root)
    print('Backend CLI verified. Model weights download on first reconstruction; inference not yet tested.')

def main(args):
    p=argparse.ArgumentParser(prog='forma setup'); p.add_argument('--python'); p.add_argument('--yes',action='store_true'); a=p.parse_args(args)
    if not a.yes and input('Install external TripoSR dependencies? Large downloads possible. [y/N] ').lower()!='y': return
    try: setup(a.python)
    except (ValueError,OSError,subprocess.CalledProcessError) as e: p.exit(1,f'Setup failed: {e}\n')
