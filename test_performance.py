import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from vehicle_type import classify
from build_preview import project
class PerformanceTests(unittest.TestCase):
    def test_cached_recognition(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'photo.jpg'; p.write_bytes(b'photo')
            with patch('storage.cache_root',return_value=Path(d)),patch('vehicle_type._classify',return_value=('coupe',.9)) as infer:
                self.assertEqual(classify(p),classify(p))
                self.assertEqual(infer.call_count,1)
    def test_projection(self):
        self.assertEqual(len(project([[[0,0,0],[1,0,0],[0,1,0]]],0,300,200)[0]),6)
