import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import easy_setup

class Dev5Tests(unittest.TestCase):
    def test_skip_optional_and_legacy_pins(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'requirements.txt').write_text('gradio\nrembg\ntransformers==4.35.0\ntrimesh==4.0.5\n')
            with patch('easy_setup.run') as run:
                easy_setup.install_requirements('python',root)
                run.assert_called_once()
                self.assertEqual(run.call_args.args[0][-1],'trimesh>=4.5,<5')
