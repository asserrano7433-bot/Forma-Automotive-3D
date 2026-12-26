import unittest
import numpy as np
import trimesh
from solid_geometry import close_boundary_loops
class WatertightTests(unittest.TestCase):
    def test_closed_preserved(self):
        mesh=trimesh.creation.box()
        self.assertTrue(close_boundary_loops(mesh).is_volume)
    def test_large_opening_not_filled(self):
        mesh=trimesh.creation.box()
        mesh.update_faces(np.arange(len(mesh.faces))>1)
        self.assertFalse(close_boundary_loops(mesh).is_volume)
