"""Validate actual GLB export before expensive inference."""
import subprocess

PROBE="import trimesh; data=trimesh.creation.box().export(file_type='glb'); assert data[:4]==b'glTF'"

def export_ready(exe,root):
    try:
        return subprocess.run([str(exe),'-c',PROBE],cwd=root,timeout=60,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    except (OSError,subprocess.TimeoutExpired):
        return False

def repair_export(exe,root):
    if export_ready(exe,root): return
    import easy_setup
    # Keep NumPy 2 compatible with modern rembg/ONNX dependencies.
    easy_setup.run([exe,'-m','pip','install','--only-binary=:all:','trimesh>=4.5,<5'],cwd=root)
    if not export_ready(exe,root):
        easy_setup.run([exe,'-c',PROBE],cwd=root)
        raise ValueError('GLB export preflight failed')
