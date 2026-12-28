import unittest, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh
from reference_lock import iou,landmarks,mask_from_photo,refine
class ReferenceTests(unittest.TestCase):
    def test_iou(self):
        a=np.array([[True,False],[False,True]])
        self.assertEqual(iou(a,a),1.)
        self.assertEqual(iou(a,~a),0.)
    def test_mask(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.png'; Image.new('RGB',(20,20)).save(p)
            self.assertIsNone(mask_from_photo(p))
            im=Image.new('RGBA',(20,20)); im.paste((255,255,255,255),(3,4,15,16)); im.save(p)
            self.assertEqual(landmarks(mask_from_photo(p))['left'],3)
    def test_refine(self):
        m=np.zeros((32,32),bool); m[8:24,4:28]=True
        scene,report=refine(trimesh.Scene(trimesh.creation.box()),m)
        self.assertGreaterEqual(report['final_iou'],report['baseline_iou'])
        self.assertTrue(scene.to_geometry().is_volume)
