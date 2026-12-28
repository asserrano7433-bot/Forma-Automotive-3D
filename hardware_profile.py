"""Portable capability reporting; does not assume backend GPU compatibility."""
import json
import os
import platform

def profile():
    result=dict(system=platform.system(),architecture=platform.machine(),logical_cpus=os.cpu_count() or 1,python=platform.python_version(),torch_devices=['cpu'],accelerator_status='not probed',recommended_backend='cpu')
    try:
        import torch
        if torch.cuda.is_available():
            result['torch_devices'].append('cuda')
            result['gpu_name']=torch.cuda.get_device_name(0)
            result['gpu_memory_bytes']=int(torch.cuda.get_device_properties(0).total_memory)
        if getattr(torch.backends,'mps',None) and torch.backends.mps.is_available():
            result['torch_devices'].append('mps')
        result['accelerator_status']='PyTorch availability only; reconstruction backend compatibility unverified'
    except Exception as exc:
        result['accelerator_status']=f'Probe unavailable: {type(exc).__name__}'
    from processing_profile import current_plan
    result['processing_plan']=current_plan()
    return result

def main():
    print(json.dumps(profile(),indent=2))
if __name__=='__main__': main()
