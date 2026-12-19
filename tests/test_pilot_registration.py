"""Synthetic checks for residual translation on offline fixture crops."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]):
    from pilot_fusion import register


class TestRegistration(unittest.TestCase):
    def test_shift_direction_and_middle_reference(self):
        ref = np.zeros((64, 200, 3), np.uint8)
        cv2.putText(ref, "Label", (25, 42), cv2.FONT_HERSHEY_SIMPLEX, 1, (240,) * 3, 2)
        src = np.roll(ref, 2, axis=1)
        out, shifts = register([src, src, ref, src, src])
        self.assertIs(out[2], ref)
        self.assertTrue(np.allclose(shifts, 2, atol=.2))
        self.assertLess(cv2.norm(out[0], ref), cv2.norm(src, ref) / 4)

    def test_no_signal_keeps_original(self):
        blank = np.zeros((64, 200, 3), np.uint8)
        out, shifts = register([blank] * 5)
        self.assertEqual(shifts, [None] * 4)
        self.assertTrue(all(c is blank for c in out))

    def test_wrong_count(self):
        with self.assertRaises(ValueError):
            register([])
