"""Probe the backend interpreter, not the GUI interpreter."""
import subprocess
PROBE="import torch; assert torch.cuda.is_available(); x=torch.ones(8,device='cuda'); assert float(x.sum().cpu())==8"
def select_device(requested,python,backend):
    if requested!='auto': return requested
    try:
        result=subprocess.run([str(python),'-c',PROBE],cwd=backend,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30)
        if result.returncode==0: return 'cuda'
    except (OSError,subprocess.TimeoutExpired): pass
    return 'cpu'
