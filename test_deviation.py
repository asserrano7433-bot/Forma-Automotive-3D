import unittest
import trimesh
from volume_repair import deviation
class DeviationTests(unittest.TestCase):
    def test_identical(self):
        a=trimesh.creation.box()
        self.assertEqual(deviation(a,a),(0.,0.))
    def test_shifted(self):
        a=trimesh.creation.box(); b=a.copy(); b.apply_translation([1,0,0])
        self.assertGreater(deviation(a,b)[0],.035)
