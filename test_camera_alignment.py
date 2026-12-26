import unittest,tempfile
from pathlib import Path
from PIL import Image
import numpy as np
from camera_alignment import intrinsics,triangulate_pair
class CameraTests(unittest.TestCase):
    def test_insufficient(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.png'; Image.new('RGB',(200,100)).save(p)
            self.assertEqual(intrinsics(p)[0,2],100)
            self.assertIsNone(triangulate_pair(p,p,np.zeros((8,2)),np.zeros((8,2))))
