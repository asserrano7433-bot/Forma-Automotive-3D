import unittest,tempfile
from pathlib import Path
from PIL import Image
from multiview import select_views
class MultiViewTests(unittest.TestCase):
    def test_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.png'; b=Path(d)/'b.png'
            Image.new('RGB',(32,32)).save(a); b.write_bytes(a.read_bytes())
            self.assertEqual(select_views([a,b]),[a.resolve()])
