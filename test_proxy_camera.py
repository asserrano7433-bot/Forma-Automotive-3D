import unittest
import numpy as np
import trimesh
from reference_lock import camera_search,raster,iou
class ProxyTests(unittest.TestCase):
    def test_full_score(self):
        m=trimesh.creation.icosphere(subdivisions=4)
        m.vertices*=np.array([2.,1.,.7])
        mask=raster(m.vertices,m.faces,(96,96),np.pi/4,pitch=np.radians(20))
        score,yaw,pitch=camera_search(m.vertices,m.faces,mask)
        self.assertAlmostEqual(score,iou(mask,raster(m.vertices,m.faces,mask.shape,yaw,pitch=pitch)))
