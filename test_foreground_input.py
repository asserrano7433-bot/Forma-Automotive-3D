import tempfile,unittest
from pathlib import Path
from PIL import Image,ImageDraw
from foreground import prepare_input
class InputTests(unittest.TestCase):
    def test_alpha_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'photo.png'
            im=Image.new('RGBA',(100,100)); ImageDraw.Draw(im).rectangle((20,20,80,80),fill=(255,200,0,255)); im.save(p)
            target,mask=prepare_input(p,'unused','.',d)
            self.assertTrue(target.is_file())
            self.assertTrue(.3<mask.mean()<.5)
