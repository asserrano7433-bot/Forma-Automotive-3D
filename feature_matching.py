"""Bounded classical feature matching for reference photographs."""
def match_views(paths, max_views=12):
    import cv2
    import numpy as np
    from PIL import Image,ImageOps
    detector=cv2.ORB_create(nfeatures=2500)
    matcher=cv2.BFMatcher(cv2.NORM_HAMMING)
    features=[]
    for path in paths[:max_views]:
        with Image.open(path) as im:
            image=ImageOps.exif_transpose(im).convert('L')
            image.thumbnail((1024,1024))
            kp,desc=detector.detectAndCompute(np.asarray(image),None)
        features.append((path,kp,desc))
    results=[]
    for i,(a,ka,da) in enumerate(features):
        for b,kb,db in features[i+1:]:
            if da is None or db is None or min(len(da),len(db))<8: continue
            good=[m for pair in matcher.knnMatch(da,db,k=2) if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance]
            if len(good)<12: continue
            pa=np.float32([ka[m.queryIdx].pt for m in good])
            pb=np.float32([kb[m.trainIdx].pt for m in good])
            matrix,mask=cv2.findFundamentalMat(pa,pb,cv2.FM_RANSAC,1.5,.99)
            if matrix is None or matrix.shape!=(3,3) or mask is None: continue
            keep=mask.ravel().astype(bool)
            if keep.sum()>=12:
                results.append((a,b,pa[keep],pb[keep]))
    return results
