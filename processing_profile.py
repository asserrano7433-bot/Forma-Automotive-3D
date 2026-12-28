"""Conservative portable resource planning; estimates are not memory guarantees."""
import os
def plan(available_bytes,cpus):
    gib=available_bytes/1024**3
    if gib<3: return dict(resolution=64,threads=2,max_views=4,profile='constrained')
    if gib<8: return dict(resolution=128,threads=min(4,max(1,cpus)),max_views=8,profile='balanced')
    return dict(resolution=256,threads=min(8,max(1,cpus)),max_views=12,profile='high-memory')
def current_plan():
    import psutil
    available=int(psutil.virtual_memory().available)
    result=plan(available,os.cpu_count() or 1)
    result['threads']=min(result['threads'],os.cpu_count() or 1)
    result['available_bytes']=available
    return result
