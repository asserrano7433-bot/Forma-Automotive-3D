import unittest,tempfile
from pathlib import Path
from PIL import Image,ImageDraw
from foreground import backend_input
class BackendInputTests(unittest.TestCase):
    def test_gray_square(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'alpha.png'
            im=Image.new('RGBA',(200,100))
            ImageDraw.Draw(im).rectangle((20,30,179,69),fill=(255,0,0,255))
            im.save(p)
            with Image.open(backend_input(p,d)) as out:
                self.assertEqual(out.mode,'RGB')
                self.assertEqual(out.width,out.height)
                self.assertEqual(out.getpixel((0,0)),(128,128,128))
                self.assertEqual(out.getpixel((out.width//2,out.height//2)),(255,0,0))
