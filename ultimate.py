"""Conservative backend repair and hardware diagnostics."""
import argparse, json, os, platform, subprocess
from pathlib import Path

def available_memory():
    try:
        if platform.system()=='Linux':
            for line in Path('/proc/meminfo').read_text().splitlines():
                if line.startswith('MemAvailable:'): return int(line.split()[1])*1024
        if platform.system()=='Darwin':
            raw=subprocess.check_output(['vm_stat'],text=True)
            import re
            page=int(re.search(r'page size of (\d+)',raw).group(1))
            counts=dict(re.findall(r'^(Pages [^:]+):\s+(\d+)\.',raw,re.M))
            return page*sum(int(counts.get(k,0)) for k in ('Pages free','Pages inactive','Pages speculative'))
    except (OSError,ValueError,AttributeError,subprocess.SubprocessError): pass
    return None

def adaptive_resolution(total, available):
    if total is None or total<8*1024**3: return 64
    if available is not None and available<3*1024**3: return 64
    return 128 if total<16*1024**3 or (available is not None and available<8*1024**3) else 256

def repair_runtime(exe,root):
    import easy_setup
    # Resolve the headless inference stack together; do not install Gradio here.
    # Existing optional Gradio installations are preserved, not silently removed.
    easy_setup.run([exe,'-m','pip','install','--only-binary=:all:',
        'onnxruntime','rembg==2.0.57','huggingface-hub==0.17.3',
        'transformers==4.35.0','tokenizers==0.14.1'],cwd=root,env=easy_setup.tool_env(exe))

def diagnostics(exe,root):
    import easy_setup
    for module in ('torch','torchmcubes','onnxruntime','rembg','huggingface_hub','xatlas'):
        easy_setup.run([exe,'-c',f'import {module}; print("{module}: OK")'],cwd=root)
    easy_setup.run([exe,root/'run.py','--help'],cwd=root)

def main(args=None):
    import easy_setup
    p=argparse.ArgumentParser(prog='forma ultimate')
    p.add_argument('--repair',action='store_true')
    a=p.parse_args(args)
    root=easy_setup.backend_path(); exe=easy_setup.backend_python(root)
    print(json.dumps({'system':platform.system(),'architecture':platform.machine(),
        'total_ram':easy_setup.memory_bytes(),'available_ram_estimate':available_memory(),
        'resolution':easy_setup.auto_resolution()},indent=2))
    if a.repair:
        repair_runtime(exe,root)
        diagnostics(exe,root)
        from export_health import repair_export
        repair_export(exe,root)
