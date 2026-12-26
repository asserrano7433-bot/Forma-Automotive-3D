import unittest
import numpy as np
import trimesh
from reference_lock import raster
class ProjectionCenterTests(unittest.TestCase):
    def test_unused_vertices_do_not_bias_center(self):
        m=trimesh.creation.box()
        v=np.asarray(m.vertices)
        a=raster(v,m.faces,(96,96),.4)
        b=raster(np.vstack([v,np.repeat(v[:1],100,axis=0)]),m.faces,(96,96),.4)
        np.testing.assert_array_equal(a,b)
    def test_translation_invariant(self):
        m=trimesh.creation.box()
        np.testing.assert_array_equal(raster(m.vertices,m.faces,(96,96),.7),raster(m.vertices+[10,20,30],m.faces,(96,96),.7))
