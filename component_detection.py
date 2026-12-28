"""Optional zero-shot 2D part proposals; not verified geometry or hidden-part inference."""
import json
MODEL='google/owlvit-base-patch32'
PARTS=('car wheel','car headlight','car grille','car side mirror','car rear spoiler','car air intake','car wheel arch','car windshield','car taillight')
def proposals(boxes,scores,labels,width,height,threshold=.2):
    out=[]
    for box,score,label in zip(boxes,scores,labels):
        if not 0<=int(label)<len(PARTS) or not threshold<=float(score)<=1: continue
        x1,y1,x2,y2=box
        b=[max(0.,min(1.,float(v)/d)) for v,d in zip((x1,y1,x2,y2),(width,height,width,height))]
        if b[2]<=b[0] or b[3]<=b[1]: continue
        out.append(dict(part=PARTS[int(label)],score=float(score),box=b))
    return sorted(out,key=lambda p:p['score'],reverse=True)[:40]
def detect(path):
    from storage import preflight
    preflight(800*1024**2)
    import torch
    from PIL import Image,ImageOps
    from transformers import OwlViTProcessor,OwlViTForObjectDetection
    torch.set_num_threads(min(4,torch.get_num_threads()))
    processor=OwlViTProcessor.from_pretrained(MODEL)
    model=OwlViTForObjectDetection.from_pretrained(MODEL).eval()
    with Image.open(path) as im:
        image=ImageOps.exif_transpose(im).convert('RGB')
        image.thumbnail((768,768))
    inputs=processor(text=[list(PARTS)],images=image,return_tensors='pt')
    with torch.inference_mode():
        output=model(**inputs)
        result=processor.post_process_object_detection(output,threshold=.2,target_sizes=torch.tensor([[image.height,image.width]]))[0]
    return proposals(result['boxes'].tolist(),result['scores'].tolist(),result['labels'].tolist(),image.width,image.height)
