import unittest
import numpy as np
import trimesh
from surface_refine import refine_surface
class SurfaceTests(unittest.TestCase):
    def test_box_creases(self):
        m=trimesh.creation.box()
        n=refine_surface(m)
        np.testing.assert_allclose(m.vertices,n.vertices)
        self.assertTrue(n.is_volume)
    def test_sphere(self):
        m=trimesh.creation.icosphere(subdivisions=2)
        n=refine_surface(m)
        self.assertTrue(n.is_volume)
        self.assertEqual(len(m.faces),len(n.faces))
