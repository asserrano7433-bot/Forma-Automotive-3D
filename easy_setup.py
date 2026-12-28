"""Guided installation of a separate TripoSR environment."""
import argparse, os, shutil, subprocess, sys, platform, tempfile, time
from pathlib import Path

def backend_path():
    return Path((os.environ.get('FORMA_TRIPOSR') or str(Path.home()/ 'TripoSR'))).expanduser()

def backend_python(root):
    return root / '.venv' / ('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def run(cmd, **kw):
    subprocess.run([str(x) for x in cmd], check=True, **kw)

def weights(exe, root):
    from storage import configure_cache, preflight
    configure_cache()
    print('Checking cached AI model…', flush=True)
    code = "from huggingface_hub import hf_hub_download; import sys; [hf_hub_download('stabilityai/TripoSR', f, local_files_only=sys.argv[1]=='offline') for f in ('config.yaml','model.ckpt')]"
    cmd=[exe,'-c',code,'offline']
    if subprocess.run(list(map(str,cmd)),cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode == 0:
        return
    if os.environ.get('HF_HUB_OFFLINE')=='1': raise ValueError('AI model is not cached; connect to the internet for first setup.')
    preflight(2*1024**3)
    print('Downloading AI resources automatically…',flush=True)
    for attempt in range(3):
        try: run([exe,'-c',code,'online'],cwd=root); return
        except subprocess.CalledProcessError:
            if attempt==2: raise
            time.sleep(2**attempt)

def healthy(root, exe):
    if not exe.is_file() or not (root/'run.py').is_file(): return False
    try:
        return subprocess.run([str(exe),'-c','import sys; assert sys.version_info[:2]==(3,11); import torch, torchmcubes, huggingface_hub, rembg, xatlas, onnxruntime'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90).returncode==0 and subprocess.run([str(exe),str(root/'run.py'),'--help'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90).returncode==0
    except (OSError,subprocess.TimeoutExpired): return False

def ensure_ready(root, exe):
    if not healthy(root,exe): setup(root=root)
    else:
        from export_health import repair_export
        repair_export(exe,root)
        weights(exe,root)

def free_space(root):
    parent=root
    while not parent.exists(): parent=parent.parent
    return shutil.disk_usage(parent).free

def memory_bytes():
    try:
        if platform.system()=='Darwin': return int(subprocess.check_output(['sysctl','-n','hw.memsize']))
        return os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    except (OSError,ValueError,AttributeError,subprocess.SubprocessError): return None

def auto_resolution():
    from ultimate import adaptive_resolution, available_memory
    return adaptive_resolution(memory_bytes(),available_memory())

def tool_env(exe):
    env=os.environ.copy()
    paths=[str(Path(exe).parent.resolve())]
    if platform.system()=='Darwin': paths += ['/opt/homebrew/bin','/usr/local/bin']
    env['PATH']=os.pathsep.join(paths+[env.get('PATH','')])
    return env

def install_requirements(exe, root):
    """Install wheels first; only torchmcubes needs access to host torch."""
    pip=[exe,'-m','pip','install']; env=tool_env(exe)
    for raw in (root/'requirements.txt').read_text().splitlines():
        req=raw.strip()
        if not req or req.startswith('#'): continue
        if req.startswith('-'): raise ValueError(f'Unsupported backend requirement directive: {req}')
        import re
        name=re.split(r'[<>=!~;\[\s]',req.lower(),maxsplit=1)[0].replace('_','-')
        if name in ('gradio','gradio-client','onnxruntime','rembg','huggingface-hub','transformers','tokenizers'):
            continue  # optional UI or jointly resolved by repair_runtime
        if name=='trimesh': req='trimesh>=4.5,<5'
        print(f'Preparing {req}',flush=True)
        if platform.system()=='Darwin' and platform.machine()=='arm64' and req.lower().split('==')[0]=='xatlas':
            # Override the legacy 0.0.9 pin on Apple Silicon only.
            if req.lower() in ('xatlas','xatlas==0.0.9','xatlas==0.0.11'):
                try:
                    run(pip+['--only-binary=:all:','xatlas==0.0.11'],cwd=root,env=env)
                    continue
                except subprocess.CalledProcessError:
                    if req.lower()=='xatlas==0.0.9':
                        raise ValueError('Apple Silicon requires the xatlas 0.0.11 wheel; check Python 3.11 and network access.')
        if 'torchmcubes' in req.lower():
            run(pip+['--no-build-isolation',req],cwd=root,env=env)
        else:
            try: run(pip+['--only-binary=:all:',req],cwd=root,env=env)
            except subprocess.CalledProcessError:
                run(pip+[req],cwd=root,env=env)

def setup(python=None, root=None):
    root=root or backend_path(); exe=backend_python(root)
    if free_space(root)<5*1024**3: raise ValueError('Free at least 5 GiB before AI setup.')
    if not (root/'run.py').is_file() and not shutil.which('git'): raise ValueError('Install Git first.')
    if exe.exists():
        try: compatible=subprocess.run([str(exe),'-c','import sys; assert sys.version_info[:2]==(3,11)'],timeout=30).returncode==0
        except (OSError,subprocess.TimeoutExpired): compatible=False
        if not compatible:
            backup=root/('.venv.backup-'+str(time.time_ns())); (root/'.venv').rename(backup)
    if python is None:
        python=shutil.which('python3.11') or (sys.executable if sys.version_info[:2]==(3,11) else None)
        if python is None and os.name=='nt' and shutil.which('py'): python=['py','-3.11']
    if not python and not exe.exists() and platform.system()=='Darwin' and shutil.which('brew'):
        run(['brew','install','python@3.11']); python=shutil.which('python3.11')
    if not python and not exe.exists(): raise ValueError('Python 3.11 required. On Mac: brew install python@3.11. On Windows: install Python 3.11 from python.org.')
    cmd=python if isinstance(python,list) else [python]
    if not (root/'run.py').is_file():
        if root.exists(): raise ValueError(f'{root} exists but is not a TripoSR checkout.')
        run(['git','clone','https://github.com/VAST-AI-Research/TripoSR.git',root])
    if not exe.exists(): run(cmd+['-m','venv',root/'.venv'])
    run([exe,'-m','pip','install','--upgrade','pip','setuptools','wheel'])
    run([exe,'-m','pip','install','torch','torchvision'])
    run([exe,'-m','pip','install','cmake>=3.24','ninja','scikit-build-core','pybind11','packaging'])
    env=tool_env(exe)
    if platform.system()=='Darwin':
        brew=shutil.which('brew',path=env['PATH'])
        if brew:
            if subprocess.run([brew,'list','--versions','libomp'],stdout=subprocess.DEVNULL,env=env).returncode != 0:
                run([brew,'install','libomp'],env=env)
            missing=[tool for tool in ('cmake','ninja') if not shutil.which(tool,path=env['PATH'])]
            if missing: run([brew,'install',*missing],env=env)
    for tool in ('cmake','ninja'):
        if not shutil.which(tool,path=env['PATH']): raise ValueError(f'{tool} missing after installation; check setup log.')
    install_requirements(exe,root)
    from ultimate import repair_runtime, diagnostics
    repair_runtime(exe,root)
    diagnostics(exe,root)
    from export_health import repair_export
    repair_export(exe,root)
    if not healthy(root,exe): raise ValueError('AI dependency validation failed. See setup log.')
    weights(exe,root)
    print('AI resources ready. Inference not yet tested.',flush=True)

def main(args):
    p=argparse.ArgumentParser(prog='forma setup'); p.add_argument('--python'); p.add_argument('--yes',action='store_true'); a=p.parse_args(args)
    if not a.yes and input('Install external TripoSR dependencies? Large downloads possible. [y/N] ').lower()!='y': return
    try: setup(a.python)
    except (ValueError,OSError,subprocess.CalledProcessError) as e: p.exit(1,f'Setup failed: {e}\n')
