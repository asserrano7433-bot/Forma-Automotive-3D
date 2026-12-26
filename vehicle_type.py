"""Optional zero-shot vehicle recognition, with conservative unknown fallback."""
TYPES=('pickup','sedan','SUV','coupe','van','hatchback','wagon','convertible')
MODEL='openai/clip-vit-base-patch32'
def classify(path):
    from PIL import Image,ImageOps
    import torch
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
