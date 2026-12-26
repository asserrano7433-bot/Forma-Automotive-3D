"""Hardware-aware setup and bounded dependency recovery."""
import argparse, json, platform, shutil, subprocess, sys, time
from pathlib import Path
import easy_setup

def hardware():
    ram=easy_setup.memory_bytes()
    machine=platform.machine().lower()
    system=platform.system()
    return {'system':system,'architecture':machine,
            'apple_silicon':system=='Darwin' and machine in ('arm64','aarch64'),
            'ram_bytes':ram,'resolution':easy_setup.auto_resolution(),
            'device':'cpu','git':bool(shutil.which('git')),
            'python':platform.python_version()}

def prepare(root=None, attempts=2):
    root=Path(root) if root is not None else easy_setup.backend_path()
    exe=easy_setup.backend_python(root)
    for attempt in range(attempts):
        try:
            easy_setup.ensure_ready(root,exe)
            return
        except subprocess.CalledProcessError:
            if attempt+1>=attempts: raise
            print('Dependency command failed; retrying setup once without deleting cached files.',flush=True)
            time.sleep(2)

def main(args=None):
    p=argparse.ArgumentParser(prog='forma oneclick')
    p.add_argument('--yes',action='store_true')
    p.add_argument('--report',action='store_true')
    p.add_argument('--launch',action='store_true')
    a=p.parse_args(args)
    print(json.dumps(hardware(),indent=2),flush=True)
    if a.report: return
    if not a.yes and input('Prepare local AI backend (large downloads)? [y/N] ').lower()!='y': return
    try: prepare()
    except (OSError,ValueError,subprocess.CalledProcessError) as e: p.exit(1,f'Setup failed: {e}\n')
    if a.launch:
        from visual import main as gui
        gui()
