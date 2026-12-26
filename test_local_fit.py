import unittest
import numpy as np
import trimesh
from local_fit import local_refine
from reference_lock import raster,iou
class LocalFitTests(unittest.TestCase):
    def test_never_worse(self):
        m=trimesh.creation.box()
        mask=raster(m.vertices,m.faces,(40,40),0)
        out,report=local_refine(m,mask,0,raster,iou)
        self.assertTrue(out.is_volume)
        self.assertGreaterEqual(report['final_iou'],report['initial_iou'])
        self.assertEqual(len(out.faces),len(m.faces))
