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
