import unittest
import numpy as np
import trimesh
from reference_lock import raster,perspective_search,camera_search,iou
class PerspectiveTests(unittest.TestCase):
    def test_never_worse_than_orthographic(self):
        m=trimesh.creation.box(extents=[4,1,2])
        mask=raster(m.vertices,m.faces,(96,96),np.pi/4,pitch=.35,perspective=.5)
        score,yaw,pitch,strength=perspective_search(m.vertices,m.faces,mask)
        self.assertGreaterEqual(score,camera_search(m.vertices,m.faces,mask)[0])
        self.assertAlmostEqual(score,iou(mask,raster(m.vertices,m.faces,mask.shape,yaw,pitch=pitch,perspective=strength)))
