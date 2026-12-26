import unittest
import numpy as np
import trimesh
from reference_lock import raster,refine
class PitchRefinementTests(unittest.TestCase):
    def test_report(self):
        m=trimesh.creation.box(extents=[4,1,2])
        mask=raster(m.vertices,m.faces,(96,96),np.pi/4,pitch=np.radians(20))
        scene,report=refine(trimesh.Scene(m),mask)
        self.assertIn('pitch_degrees',report)
        self.assertGreaterEqual(report['final_iou'],report['baseline_iou']-0.01)
        self.assertTrue(scene.to_geometry().is_volume)
