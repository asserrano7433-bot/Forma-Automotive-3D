import tempfile, unittest, json
from pathlib import Path
import trimesh
from build_preview import output_name,snapshot,project
class PreviewTests(unittest.TestCase):
    def test_names(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'truck.jpg'
            self.assertEqual(output_name(p).name,'truck+.glb')
            output_name(p).touch()
            self.assertEqual(output_name(p).name,'truck+2.glb')
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'mesh.json'
            snapshot(trimesh.Scene(trimesh.creation.box()),p)
            self.assertEqual(len(project(json.loads(p.read_text()),0,300,200)),12)
