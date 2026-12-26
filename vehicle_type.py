"""Optional zero-shot vehicle recognition, with conservative unknown fallback."""
TYPES=('pickup','sedan','SUV','coupe','van','hatchback','wagon','convertible')
MODEL='openai/clip-vit-base-patch32'
def _classify(path):
    from PIL import Image,ImageOps
    import torch
    torch.set_num_threads(min(4,torch.get_num_threads()))
    from transformers import CLIPModel,CLIPProcessor
    from storage import configure_cache, preflight
    configure_cache()
    preflight(800*1024**2)
    processor=CLIPProcessor.from_pretrained(MODEL)
    model=CLIPModel.from_pretrained(MODEL,use_safetensors=True).eval()
    labels=(*TYPES,'other object')
    with Image.open(path) as im:
        image=ImageOps.exif_transpose(im).convert('RGB'); image.thumbnail((512,512))
        inputs=processor(text=['a photo of a '+t for t in labels],images=image,return_tensors='pt',padding=True)
    with torch.inference_mode():
        scores=model(**inputs).logits_per_image.softmax(dim=-1)[0].tolist()
    return choose(scores)
def choose(scores):
    order=sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)
    i,k=order[:2]
    return (TYPES[i] if i<len(TYPES) and scores[i]>=0.55 and scores[i]-scores[k]>=0.15 else 'unknown',float(scores[i]))
def scale_candidates(kind):
    # Narrower global deformation for vehicles with distinct body sections.
    return (0.95,1.05) if kind in ('pickup','van','convertible') else (0.9,0.95,1.05,1.1)

def classify(path):
    import hashlib, json, os, tempfile
    from pathlib import Path
    from storage import cache_root
    digest=hashlib.sha256()
    with open(path,'rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''): digest.update(chunk)
    key=hashlib.sha256((MODEL+'-v1-'+digest.hexdigest()).encode()).hexdigest()
    target=cache_root()/'vehicle-results'/ (key+'.json')
    try:
        kind,score=json.loads(target.read_text())
        if kind in (*TYPES,'unknown') and 0<=score<=1: return kind,score
    except (OSError,ValueError,TypeError): pass
    result=_classify(path)
    try:
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',dir=target.parent,delete=False) as handle:
            json.dump(result,handle); name=handle.name
        os.replace(name,target)
    except OSError: pass
    return result
