"""Optional local depth inference, isolated from the legacy TripoSR stack."""
import argparse, gc, json, time
from pathlib import Path
from ultimate import available_memory
from easy_setup import memory_bytes

MODEL='depth-anything/Depth-Anything-V2-Small-hf'
GIB=1024**3

def select_profile(total, available):
    if available is not None and available<2*GIB:
        return {'model':MODEL,'size':280,'retain':False,'device':'cpu'}
    return {'model':MODEL,'size':392 if total is None or total<16*GIB else 518,
            'retain':True,'device':'cpu'}

class DepthAdapter:
    def __init__(self, offline=False):
        self.offline=offline
        self.model=None
        self.processor=None
    def load(self):
        if self.model is None:
            from storage import configure_cache, preflight
            configure_cache()
            if not self.offline: preflight(512*1024**2)
            from transformers import AutoImageProcessor, AutoModelForDepthEstimation
            self.processor=AutoImageProcessor.from_pretrained(MODEL,local_files_only=self.offline)
            self.model=AutoModelForDepthEstimation.from_pretrained(MODEL,local_files_only=self.offline,use_safetensors=True).eval()
    def predict(self, image, size):
        import torch
        self.load()
        inputs=self.processor(images=image,size={'height':size,'width':size},return_tensors='pt')
        with torch.inference_mode():
            depth=self.model(**inputs).predicted_depth
            depth=torch.nn.functional.interpolate(depth.unsqueeze(1),size=(image.height,image.width),mode='bilinear',align_corners=False)
        return depth[0,0].cpu().numpy()
    def close(self):
        self.model=None
        self.processor=None
        gc.collect()

def run_batch(sources, output, offline=False, adapter=None):
    import numpy as np
    from PIL import Image, ImageOps
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    adapter=adapter or DepthAdapter(offline)
    results=[]
    try:
        for i, source in enumerate(sources):
            profile=select_profile(memory_bytes(),available_memory())
            started=time.monotonic()
            if not profile['retain']: adapter.close()
            with Image.open(source) as original:
                image=ImageOps.exif_transpose(original).convert('RGB')
                image.thumbnail((1024,1024))
                depth=adapter.predict(image,profile['size'])
            if not np.isfinite(depth).all(): raise ValueError('Nonfinite depth output')
            target=output/f'{i:04d}-{Path(source).stem}.depth.npy'
            with target.open('xb') as handle: np.save(handle,depth,allow_pickle=False)
            results.append({'source':str(source),'depth':str(target),'seconds':time.monotonic()-started,'profile':profile})
            if not profile['retain']: adapter.close()
    finally: adapter.close()
    return results

def main(args=None):
    p=argparse.ArgumentParser(prog='forma fusion')
    p.add_argument('sources',nargs='*')
    p.add_argument('--out',default='forma-depth')
    p.add_argument('--offline',action='store_true')
    p.add_argument('--report',action='store_true')
    a=p.parse_args(args)
    if a.report:
        print(json.dumps(select_profile(memory_bytes(),available_memory()),indent=2)); return
    if not a.sources: p.error('Supply one or more photos')
    try: print(json.dumps(run_batch(a.sources,a.out,a.offline),indent=2))
    except (ImportError,OSError,ValueError,RuntimeError) as e: p.exit(1,f'Fusion failed: {e}\n')
