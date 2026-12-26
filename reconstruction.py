"""Adapter for a separately installed official TripoSR checkout."""
import argparse, subprocess, tempfile, sys, os, shutil, time
from pathlib import Path
import trimesh

def inference_env(device):
    env=os.environ.copy()
    if device=='cpu':
        threads=str(max(1,min(4,os.cpu_count() or 1)))
        for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
            env.setdefault(key,threads)
    env['PYTHONUNBUFFERED']='1'
    return env

def reconstruct(source, out, backend, python=sys.executable, device='cpu', resolution=128, geometry_only=False, preview_path=None, reference_lock=False, depth_path=None, vehicle='auto'):
    source, out, backend = map(lambda p: Path(p).expanduser().resolve(), (source,out,backend))
    if not source.is_file() or source.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
        raise ValueError('Supply one PNG, JPEG or WebP photo')
    if out.suffix.lower() != '.glb' or out.exists():
        raise ValueError('Output must be a new GLB file')
    if not (backend/'run.py').is_file():
        raise ValueError('Provide an installed TripoSR checkout with --backend')
    if vehicle=='auto':
        import gc
        print('Preparing automatic vehicle recognition',flush=True)
        try:
            from vehicle_type import classify
            vehicle,score=classify(source)
            print(f'Vehicle type: {vehicle} (relative classifier score {score:.2f})',flush=True)
        except Exception as exc:
            vehicle='unknown'; print(f'Vehicle recognition unavailable: {exc}',flush=True)
        finally: gc.collect()
    else: print(f'Vehicle type: {vehicle}',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        mask=None
        inference_source=source
        if geometry_only and reference_lock:
            from foreground import prepare_input
            print('Preparing reference foreground before reconstruction',flush=True)
            inference_source,mask=prepare_input(source,python,backend,tmp)
            print('Reference foreground locked for inference and audit',flush=True)
        if reference_lock and os.environ.get('FORMA_COMPONENTS')=='1':
            import gc,json
            try:
                from component_detection import detect
                print('Detecting visible automotive components',flush=True)
                parts=detect(inference_source)
                print('Component proposals: '+json.dumps(parts),flush=True)
                if preview_path:
                    Path(preview_path).with_name('components.json').write_text(json.dumps(parts))
            except Exception as exc:
                print(f'Component detection unavailable: {exc}',flush=True)
            finally: gc.collect()
        if inference_source!=source:
            from foreground import backend_input
            inference_source=backend_input(inference_source,tmp)
        inference_started=time.monotonic()
        cmd=[python,str(backend/'run.py'),str(inference_source),'--device',device,'--output-dir',tmp,'--mc-resolution',str(resolution),'--model-save-format','glb']
        if inference_source!=source:
            cmd.append('--no-remove-bg')
        try:
            subprocess.run(cmd,cwd=backend,check=True,env=inference_env(device),timeout=3600)
        except subprocess.CalledProcessError:
            if device=='cpu': raise
            print(f'{device} backend failed; retrying once on CPU',flush=True)
            shutil.rmtree(Path(tmp)/'0',ignore_errors=True)
            cmd[cmd.index('--device')+1]='cpu'
            subprocess.run(cmd,cwd=backend,check=True,env=inference_env('cpu'),timeout=3600)
        print(f'Backend inference and export: {time.monotonic()-inference_started:.1f}s',flush=True)
        result=Path(tmp)/'0'/'mesh.glb'
        scene=trimesh.load(result,force='scene')
        if not scene.geometry or not any(len(g.faces) for g in scene.geometry.values()):
            raise ValueError('Backend returned no mesh')
        if preview_path:
            from build_preview import snapshot
            snapshot(scene,preview_path)
            print('Raw geometry preview available',flush=True)
        if geometry_only:
            from solid_geometry import solid_scene
            print('Repairing solid geometry',flush=True)
            try:
                solid=solid_scene(scene)
            except ValueError as exc:
                print(f'Solid validation failed: {exc}. Saving cleaned recovery geometry.',flush=True)
                recovery=solid_scene(scene,allow_open=True)
                target=out.with_name(out.stem+'-RECOVERY.glb')
                n=2
                while target.exists():
                    target=out.with_name(out.stem+f'-RECOVERY{n}.glb'); n+=1
                from clay_material import apply_clay
                apply_clay(recovery)
                data=recovery.export(file_type='glb')
                with target.open('xb') as handle: handle.write(data)
                if preview_path: snapshot(recovery,preview_path)
                raise ValueError(f'Not a validated solid. Recovery mesh saved to {target}') from exc
            baseline=solid.copy()
            if reference_lock:
                import json
                import numpy as np
                from reference_lock import refine
                depth=np.load(depth_path,allow_pickle=False) if depth_path else None
                print('Comparing reference silhouette',flush=True)
                print('Reference foreground mask: '+('available' if mask is not None else 'unavailable'),flush=True)
                solid,report=refine(solid,mask,depth,lambda s:snapshot(s,preview_path) if preview_path else None,vehicle=vehicle)
                comparison=report.pop('comparison_mask',None)
                if comparison is not None and preview_path:
                    comparison_path=Path(preview_path).with_name('comparison.json')
                    comparison_path.write_text(json.dumps(dict(mask=comparison,report=report)))
                print('Reference fit: '+json.dumps(report),flush=True)
            aligned=solid.copy()
            result=Path(tmp)/'solid.glb'
            from surface_refine import refine_scene
            print('Refining surfaces with sharp-edge protection',flush=True)
            solid=refine_scene(solid)
            from clay_material import apply_clay
            from quality_report import inspect_quality
            import json
            for label,candidate in [('refined',solid),('reference-aligned',aligned),('baseline',baseline)]:
                apply_clay(candidate)
                candidate.export(str(result))
                checked=trimesh.load(result,force='scene')
                quality=inspect_quality(checked)
                print(f'Precision export audit ({label}): '+json.dumps(quality),flush=True)
                if quality['closed_volume_pass'] and all(isinstance(g,trimesh.Trimesh) and g.is_volume for g in checked.geometry.values()):
                    if reference_lock:
                        from reference_lock import silhouette_audit
                        score=silhouette_audit(checked,mask)
                        print(f'Final silhouette audit ({label}): {score}',flush=True)
                        if score is None or score<.85:
                            print('Silhouette quality gate failed (required IoU 0.85)',flush=True)
                            continue
                    print(f'Accepted geometry checkpoint: {label}',flush=True)
                    if preview_path: snapshot(checked,preview_path)
                    break
                print(f'Checkpoint {label} rejected; trying previous geometry',flush=True)
            else:
                raise ValueError('No checkpoint passed required geometry and reference silhouette checks; try additional photographs or higher resolution')
            del checked,aligned,baseline
            del solid
        del scene
        created=False
        try:
            with result.open('rb') as src, out.open('xb') as dst:
                created=True
                shutil.copyfileobj(src,dst,1024*1024)
        except BaseException:
            if created: out.unlink(missing_ok=True)
            raise
    return out

def main(args):
    p=argparse.ArgumentParser(prog='forma reconstruct'); p.add_argument('source'); p.add_argument('--out'); p.add_argument('--reference-photo',action='append',default=[]); p.add_argument('--backend',default=os.environ.get('FORMA_TRIPOSR','~/TripoSR')); p.add_argument('--python'); p.add_argument('--device',choices=['auto','cpu','cuda','mps'],default='auto'); p.add_argument('--resolution',type=int,choices=[64,128,256,384,512],default=None); p.add_argument('--geometry-only',action='store_true'); p.add_argument('--preview-path'); p.add_argument('--reference-lock',action='store_true'); p.add_argument('--depth-map'); from vehicle_type import TYPES; p.add_argument('--vehicle',choices=('auto','unknown',*TYPES),default='auto'); a=p.parse_args(args)
    from easy_setup import backend_python, ensure_ready, auto_resolution
    exe=backend_python(Path(a.backend).expanduser())
    a.python=a.python or (str(exe) if exe.is_file() else sys.executable)
    from processing_profile import current_plan
    import json
    resources=current_plan()
    print('Resource plan: '+json.dumps(resources),flush=True)
    if a.resolution is None: a.resolution=resources['resolution']
    for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
        os.environ.setdefault(key,str(resources['threads']))
    from build_preview import output_name
    a.out=a.out or str(output_name(a.source))
    try:
        if not Path(a.source).is_file() or Path(a.out).exists(): raise ValueError('Choose an existing photo and a new output file.')
        if not a.python or a.python == sys.executable:
            ensure_ready(Path(a.backend).expanduser(),exe)
            a.python=str(exe)
        else:
            ensure_ready(Path(a.backend).expanduser(),exe) if a.python==str(exe) else None
        if a.reference_photo:
            from multiview import select_views
            views=select_views([a.source,*a.reference_photo])
            print(f'{len(views)} unique reference photos; selecting sharpest primary view. Multi-view fusion not yet enabled.',flush=True)
            a.source=str(views[0])
            try:
                from multiview import identify_views, primary_view
                classified=identify_views(views)
                for path,view in classified: print(f'Reference viewpoint: {path.name}: {view}',flush=True)
                a.source=str(primary_view(classified))
                missing=set(('front','rear','left side','right side','top'))-{view for _,view in classified}
                print('Unconfirmed direct views: '+', '.join(sorted(missing)),flush=True)
            except Exception as exc:
                print(f'Viewpoint recognition unavailable: {exc}',flush=True)
            finally:
                import gc
                gc.collect()
            print(f'Primary reference: {a.source}',flush=True)
            try:
                from feature_matching import match_views
                pairs=match_views(views,max_views=resources['max_views'])
                for a_path,b_path,pa,pb in pairs:
                    print(f'Feature overlap: {a_path.name} / {b_path.name}: {len(pa)} inliers',flush=True)
                print(f'Geometrically screened photo pairs: {len(pairs)}',flush=True)
                from camera_alignment import triangulate_pair
                aligned=0
                for a_path,b_path,pa,pb in pairs:
                    pose=triangulate_pair(a_path,b_path,pa,pb)
                    if pose is not None:
                        aligned+=1
                        print(f'Approximate relative pose: {a_path.name} / {b_path.name}: {len(pose[2])} triangulated points',flush=True)
                print(f'Accepted relative camera pairs: {aligned}; global alignment and mesh fusion pending',flush=True)
            except Exception as exc:
                print(f'Feature matching unavailable: {exc}',flush=True)
        from device_select import select_device
        requested=a.device
        a.device=select_device(requested,a.python,Path(a.backend).expanduser())
        print(f'Reconstruction device: {a.device}',flush=True)
        print(f'Mesh extraction resolution: {a.resolution}',flush=True)
        started=time.monotonic()
        print(reconstruct(a.source,a.out,a.backend,a.python,a.device,a.resolution,a.geometry_only,a.preview_path,a.reference_lock,a.depth_map,a.vehicle))
        print(f'Reconstruction and validation: {time.monotonic()-started:.1f}s',flush=True)
    except (ValueError,OSError,subprocess.SubprocessError) as e: p.exit(1,f'Reconstruction failed: {e}\n')
