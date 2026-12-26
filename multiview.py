"""Multi-photo intake and primary-view selection; no camera fusion yet."""
from pathlib import Path
from PIL import Image,ImageOps,ImageFilter,ImageStat
import hashlib

def select_views(paths):
    seen=set(); ranked=[]
    for path in paths:
        p=Path(path).expanduser().resolve()
        if not p.is_file() or p.suffix.lower() not in ('.jpg','.jpeg','.png','.webp'):
            raise ValueError(f'Invalid reference photo: {p}')
        h=hashlib.sha256()
        with p.open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
        key=h.hexdigest()
        if key in seen: continue
        seen.add(key)
        with Image.open(p) as im:
            image=ImageOps.exif_transpose(im).convert('L')
            size=min(image.size)
            image.thumbnail((256,256))
            # Heuristic sharpness, not viewpoint or vehicle visibility.
            score=ImageStat.Stat(image.filter(ImageFilter.FIND_EDGES)).stddev[0]*min(size,1024)/1024
        ranked.append((score,p))
    if not ranked: raise ValueError('Select at least one photo')
    return [p for _,p in sorted(ranked,key=lambda item:item[0],reverse=True)]

VIEWS=('front','rear','left side','right side','front three-quarter','rear three-quarter','top','underside','interior')
def choose_view(scores):
    order=sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)
    i,k=order[:2]
    return VIEWS[i] if scores[i]>=.35 and scores[i]-scores[k]>=.08 else 'unknown'

def identify_views(paths):
    from vehicle_type import MODEL
    from transformers import CLIPModel,CLIPProcessor
    from storage import configure_cache
    import torch
    configure_cache()
    torch.set_num_threads(min(4,torch.get_num_threads()))
    processor=CLIPProcessor.from_pretrained(MODEL)
    model=CLIPModel.from_pretrained(MODEL,use_safetensors=True).eval()
    results=[]
    for path in paths:
        with Image.open(path) as im:
            image=ImageOps.exif_transpose(im).convert('RGB')
            image.thumbnail((512,512))
            inputs=processor(text=['a photograph of a vehicle from the '+v+' view' for v in VIEWS],images=image,return_tensors='pt',padding=True)
        with torch.inference_mode():
            scores=model(**inputs).logits_per_image.softmax(dim=-1)[0].tolist()
        results.append((path,choose_view(scores)))
    return results

def primary_view(results):
    # Input order already ranks sharpness; prefer an exterior diagonal.
    for path,view in results:
        if view in ('front three-quarter','rear three-quarter'): return path
    for path,view in results:
        if view not in ('interior','underside','top'): return path
    return results[0][0]
