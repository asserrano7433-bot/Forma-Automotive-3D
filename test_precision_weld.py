import unittest
import trimesh
import numpy as np
from solid_geometry import precision_weld
class WeldTests(unittest.TestCase):
    def test_seam(self):
        box=trimesh.creation.box()
        vertices=np.vstack([box.vertices,box.vertices[box.faces[0,0]]+1e-8])
        faces=box.faces.copy(); faces[0,0]=len(vertices)-1
        mesh=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
        self.assertFalse(mesh.is_watertight)
        repaired=precision_weld(mesh)
        self.assertTrue(repaired.is_volume)
        self.assertEqual(len(repaired.faces),len(faces))
