import unittest, inspect
from visual import command
from reconstruction import reconstruct
class AutoVehicleTests(unittest.TestCase):
    def test_default(self):
        self.assertEqual(inspect.signature(reconstruct).parameters['vehicle'].default,'auto')
        self.assertEqual(command('reconstruct','photo.jpg','new-output.glb')[-2:],['--vehicle','auto'])
    def test_override(self):
        self.assertEqual(command('reconstruct','photo.jpg','new-output.glb',vehicle='pickup')[-1],'pickup')
