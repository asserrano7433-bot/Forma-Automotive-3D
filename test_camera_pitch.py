import unittest
import numpy as np
import trimesh
from reference_lock import raster,camera_search,iou
class PitchTests(unittest.TestCase):
    def test_known_view(self):
        m=trimesh.creation.box(extents=[4,1,2])
        mask=raster(m.vertices,m.faces,(96,96),np.pi/4,pitch=np.radians(20))
        score,yaw,pitch=camera_search(m.vertices,m.faces,mask)
        self.assertGreaterEqual(score,.99)
        self.assertGreaterEqual(score,iou(mask,raster(m.vertices,m.faces,mask.shape,yaw)))
