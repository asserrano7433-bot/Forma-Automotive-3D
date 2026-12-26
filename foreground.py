"""Reuse backend background removal for opaque reference photographs."""
import subprocess
from pathlib import Path
CODE="from PIL import Image,ImageOps; from rembg import remove; import sys; im=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); im.thumbnail((1024,1024)); remove(im).save(sys.argv[2])"
def prepare_mask(source,python,backend,directory):
    from reference_lock import mask_from_photo
    mask=mask_from_photo(source)
    if mask is not None: return mask
    target=Path(directory)/'reference-mask.png'
    try:
        subprocess.run([str(python),'-c',CODE,str(source),str(target)],cwd=backend,check=True,timeout=180)
        mask=mask_from_photo(target)
        if mask is not None:
            fraction=float(mask.mean())
            if .03<fraction<.95: return mask
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        print(f'Foreground segmentation unavailable: {exc}',flush=True)
    return None

def prepare_input(source,python,backend,directory):
    """Use one foreground image for both inference and subsequent reference audits."""
    from PIL import Image,ImageOps
    from reference_lock import mask_from_photo
    target=Path(directory)/'reference-mask.png'
    with Image.open(source) as im:
        image=ImageOps.exif_transpose(im).convert('RGBA')
        if image.getchannel('A').getextrema()[0]<128:
            image.save(target)
        else:
            subprocess.run([str(python),'-c',CODE,str(source),str(target)],cwd=backend,check=True,timeout=180)
    mask=mask_from_photo(target)
    if mask is None or not .03<float(mask.mean())<.95:
        raise ValueError('Foreground segmentation failed; supply a clear vehicle photograph or transparent PNG')
    return target,mask
