import argparse, sys, json, platform, hashlib
from pathlib import Path
import trimesh, numpy
import forma, material_cli

def main():
    p=argparse.ArgumentParser(description='Forma Automotive 3D')
    p.add_argument('command',choices=['doctor','verify','repair','export','material','references','checkpoint','paintlock','parts','reconstruct','setup','oneclick','ultimate','fusion','storage'])
    p.add_argument('args',nargs=argparse.REMAINDER)
    a=p.parse_args()
    if a.command=='storage':
        import storage
        return storage.main(a.args)
    if a.command=='fusion':
        import fusion
        return fusion.main(a.args)
    if a.command=='ultimate':
        import ultimate
        return ultimate.main(a.args)
    if a.command=='oneclick':
        import oneclick
        return oneclick.main(a.args)
    if a.command=='setup':
        import easy_setup
        return easy_setup.main(a.args)
    if a.command=='reconstruct':
        import reconstruction
        return reconstruction.main(a.args)
    if a.command in ('paintlock','parts'):
        import upgrades
        raise SystemExit(upgrades.main(a.command,a.args))
    if a.command=='doctor':
        print(json.dumps({'python':platform.python_version(),'platform':platform.platform(),'trimesh':trimesh.__version__,'numpy':numpy.__version__},indent=2)); return
    if a.command in ('references','checkpoint'):
        q=argparse.ArgumentParser(); q.add_argument('source'); q.add_argument('--out',required=True); b=q.parse_args(a.args)
        src=Path(b.source); out=Path(b.out)
        if a.command=='references':
            files=sorted(str(f) for f in src.iterdir() if f.is_file() and f.suffix.lower() in {'.jpg','.jpeg','.png','.heic','.webp'})
            with out.open('x') as f: json.dump([files[i:i+10] for i in range(0,len(files),10)],f,indent=2)
        else:
            with src.open('rb') as f, out.open('xb') as g:
                import shutil
                shutil.copyfileobj(f,g)
        print(out); return
    sys.argv=[sys.argv[0]]+ (a.args if a.command=='material' else [a.command]+a.args)
    (material_cli.main if a.command=='material' else forma.main)()
if __name__=='__main__': main()
