"""Offline checks for the camera comparison harness."""
import unittest
from pathlib import Path
from runpy import run_path

from ocrbench.metrics import Policy, score

audit = run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "camera_pairs.py"))


def arm(text, conf):
    return {("f", "x"): score([dict(frame_id="f", field="x", kind="text", gt="ABC",
                                    pred=text, conf=conf)], Policy())[0]}


class CameraPairs(unittest.TestCase):
    def test_agreement(self):
        fallback = audit["fallback"]
        for pred, conf, other, expected in [
            ("ABC", .4, "ABC", True), ("ABC", .4, "XYZ", False),
            ("ABC", float("nan"), "ABC", False), ("XYZ", .4, "XYZ", True),
        ]:
            row = fallback(arm(pred, conf), arm(other, .9), True)["f", "x"]
            self.assertEqual(row["accepted"], expected)
        self.assertEqual(fallback(arm("ABC", .9), arm("XYZ", .9))["f", "x"]["pred"], "ABC")

    def test_pairing(self):
        a = arm("ABC", .9)
        with self.assertRaises(ValueError):
            audit["match"](a, {})
        for key in ("gt", "cluster"):
            b = arm("ABC", .9)
            b["f", "x"][key] = "different"
            with self.assertRaises(ValueError):
                audit["match"](a, b)

    def test_pilot_counts(self):
        root = Path(__file__).resolve().parents[1] / "results" / "runs" / "sweep"
        for decoder, good, wrong in [("opencv", 591, 39), ("hlg-sdr", 718, 29)]:
            a, _ = audit["read"](root / f"video-{decoder}_tesseract_basic")
            self.assertEqual(len(a), 840)
            self.assertEqual(sum(r["accepted"] and r["exact"] for r in a.values()), good)
            self.assertEqual(sum(r["accepted"] and not r["exact"] for r in a.values()), wrong)
