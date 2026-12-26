import json
import struct
import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh
from upgrades import appearance

def counts(path):
    raw=path.read_bytes()
    size,kind=struct.unpack_from("<II",raw,12)
    assert kind==0x4e4f534a
    j=json.loads(raw[20:20+size])
    return len(j.get("images",[])),len(j.get("textures",[]))

class TextureRoundTrip(unittest.TestCase):
    def test_embedded_image_survives_and_loss_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b,c=(Path(tmp)/n for n in ("original.glb","copy.glb","lost.glb"))
            mesh=trimesh.creation.box()
            tex=Image.fromarray(np.array([[[255,0,0],[0,255,0]],[[0,0,255],[255,255,0]]],dtype=np.uint8))
            uv=(mesh.vertices[:,:2]+.5)
            mesh.visual=trimesh.visual.TextureVisuals(uv=uv,material=trimesh.visual.material.PBRMaterial(baseColorTexture=tex))
            trimesh.Scene(mesh).export(a)
            scene=trimesh.load(a,force="scene",process=False)
            scene.export(b)
            self.assertEqual(counts(a),(1,1))
            self.assertEqual(counts(b),(1,1))
            self.assertEqual(appearance(scene),appearance(trimesh.load(b,force="scene",process=False)))
            next(iter(scene.geometry.values())).visual.material.baseColorTexture=None
            scene.export(c)
            self.assertEqual(counts(c),(0,0))
            self.assertNotEqual(appearance(trimesh.load(a,force="scene",process=False)),appearance(trimesh.load(c,force="scene",process=False)))
