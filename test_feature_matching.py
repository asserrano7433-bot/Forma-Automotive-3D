import unittest,tempfile
from pathlib import Path
from PIL import Image
from feature_matching import match_views
class FeatureTests(unittest.TestCase):
    def test_blank(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.png'; Image.new('RGB',(128,128)).save(p)
            self.assertEqual(match_views([p,p]),[])
