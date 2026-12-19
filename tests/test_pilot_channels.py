"""Regression tests for paired channel agreement in the controlled pilot."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


def load_module():
    root = Path(__file__).resolve().parents[1] / "scripts"
    with patch.object(sys, "path", [str(root), *sys.path]):
        spec = importlib.util.spec_from_file_location("pilot_ladder", root / "pilot_ladder.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


class TestChannelAgreement(unittest.TestCase):
    def setUp(self):
        self.check = load_module().agreement
        self.arms = {name: [dict(frame_id="f", field="x", kind="name", gt="ABC",
                                 pred="ABC" if name == "basic" else "XYZ", conf=.9)]
                     for name in ("basic", "red", "blue", "green")}

    def test_support_requires_both_accepted(self):
        self.assertFalse(self.check(self.arms, {})[0]["accepted"])
        self.arms["green"][0].update(pred="ABC", conf=.5)
        self.assertTrue(self.check(self.arms, {})[0]["accepted"])
        self.arms["green"][0]["conf"] = float("nan")
        self.assertFalse(self.check(self.arms, {})[0]["accepted"])
        self.arms["basic"][0].update(pred="XYZ", conf=.4)
        self.assertFalse(self.check(self.arms, {})[0]["accepted"])

    def test_shared_mistakes_can_pass(self):
        self.arms["basic"][0]["pred"] = "XYZ"
        row = self.check(self.arms, {})[0]
        self.assertTrue(row["accepted"])
        self.assertFalse(row["exact"])

    def test_mismatched_data(self):
        for change in (dict(gt="DEF"), dict(field="y")):
            with self.assertRaises(ValueError):
                self.check(dict(self.arms, red=[dict(self.arms["red"][0], **change)]), {})
        with self.assertRaises(ValueError):
            self.check(dict(self.arms, red=self.arms["red"] * 2), {})
