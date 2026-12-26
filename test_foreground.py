import unittest
from unittest.mock import patch
from foreground import prepare_mask
class ForegroundTests(unittest.TestCase):
    def test_existing_mask(self):
        with patch('reference_lock.mask_from_photo',return_value='mask'),patch('foreground.subprocess.run') as run:
            self.assertEqual(prepare_mask('photo','python','.','.'),'mask')
            run.assert_not_called()
    def test_unavailable(self):
        with patch('reference_lock.mask_from_photo',return_value=None),patch('foreground.subprocess.run',side_effect=OSError):
            self.assertIsNone(prepare_mask('photo','python','.','.'))
