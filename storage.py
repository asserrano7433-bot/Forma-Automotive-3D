"""Shared model cache configuration and conservative storage auditing."""
import argparse, json, os, shutil
from pathlib import Path

GIB=1024**3
def cache_root():
    return Path((os.environ.get('FORMA_CACHE') or os.environ.get('HF_HOME') or str(Path.home()/'.cache'/'huggingface'))).expanduser()

def configure_cache():
    root=cache_root()
    root.mkdir(parents=True,exist_ok=True)
    os.environ['HF_HOME']=str(root)
    os.environ.setdefault('HF_HUB_CACHE',os.environ.get('HUGGINGFACE_HUB_CACHE') or str(root/'hub'))
    os.environ.setdefault('HUGGINGFACE_HUB_CACHE',os.environ['HF_HUB_CACHE'])
    return root

def audit(root):
    root=Path(root)
    total=0
    count=0
    seen=set()
    for base,dirs,files in os.walk(root,followlinks=False):
        for name in files:
            p=Path(base)/name
            try:
                if p.is_symlink(): continue
                s=p.stat()
                key=(s.st_dev,s.st_ino)
                if key in seen: continue
                seen.add(key)
                total+=s.st_size
                count+=1
            except OSError: continue
    return {'path':str(root),'bytes':total,'files':count}

def preflight(required=GIB):
    root=configure_cache()
    hub=Path(os.environ['HF_HUB_CACHE']).expanduser()
    hub.mkdir(parents=True,exist_ok=True)
    free=shutil.disk_usage(hub).free
    if free<required:
        raise ValueError(f'Insufficient free storage in {hub}: need {required} bytes')
    return free

def main(args=None):
    p=argparse.ArgumentParser(prog='forma storage')
    p.add_argument('--limit-gb',type=float,default=5)
    a=p.parse_args(args)
    if a.limit_gb<=0: p.error('Limit must be positive')
    root=configure_cache()
    hub=Path(os.environ['HF_HUB_CACHE']).expanduser()
    hub.mkdir(parents=True,exist_ok=True)
    report=audit(hub)
    report['free_bytes']=shutil.disk_usage(hub).free
    report['advisory_limit_bytes']=int(a.limit_gb*GIB)
    report['over_limit']=report['bytes']>report['advisory_limit_bytes']
    report['backend']=audit(Path(os.environ.get('FORMA_TRIPOSR') or str(Path.home()/'TripoSR')).expanduser()/'.venv')
    print(json.dumps(report,indent=2))
