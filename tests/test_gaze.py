"""Deterministic tests of the neutral derived gaze contract."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lib_eye import load_session, summarize


class GazeTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "examples/synthetic_session.json").read_text(encoding="utf-8")
        self.session = load_session(self.text)

    def test_metrics_and_denominators(self):
        result = summarize(self.session)
        self.assertEqual(result["sample_count"], 4)
        self.assertEqual(result["valid_sample_fraction"], 0.5)
        self.assertEqual(result["tracking_loss_fraction"], 0.25)
        self.assertAlmostEqual(result["median_error"], 0.25)
        self.assertAlmostEqual(result["p90_error"], 0.45)
        self.assertAlmostEqual(result["p95_error"], 0.475)
        self.assertEqual(len(result["pointwise_errors"]), 2)
        self.assertEqual(result["pointwise_errors"][0]["error"], 0.0)

    def test_missing_is_not_zero(self):
        self.session["samples"] = [self.session["samples"][2]]
        result = summarize(self.session)
        self.assertEqual(result["valid_sample_fraction"], 0.0)
        self.assertIsNone(result["median_error"])

    def test_empty_session(self):
        self.session["samples"] = []
        result = summarize(self.session)
        self.assertIsNone(result["valid_sample_fraction"])
        self.assertIsNone(result["tracking_loss_fraction"])
        self.assertIsNone(result["p95_error"])

    def test_failed_calibration(self):
        self.session["calibration"]["status"] = "failed"
        with self.assertRaises(ValueError):
            summarize(self.session)
        self.session["samples"] = []
        self.assertTrue(summarize(self.session)["calibration_failed"])

    def test_invalid_inputs(self):
        cases = [
            ("duplicate time", lambda s: s["samples"][1].update(timestamp_ns=0)),
            ("negative time", lambda s: s["samples"][0].update(timestamp_ns=-1)),
            ("boolean time", lambda s: s["samples"][0].update(timestamp_ns=True)),
            ("unknown target", lambda s: s["samples"][0].update(target_id="c1")),
            ("unknown status", lambda s: s["samples"][0].update(status="other")),
            ("missing coordinate", lambda s: s["samples"][0].update(xy=None)),
            ("sentinel", lambda s: s["samples"][2].update(xy=[0, 0])),
            ("missing reason", lambda s: s["samples"][2].pop("reason")),
            ("invalid flag", lambda s: s["samples"][0].update(eye_valid=False)),
            ("NaN", lambda s: s["samples"][0].update(xy=[float("nan"), 0])),
            ("infinity", lambda s: s["samples"][0].update(xy=[float("inf"), 0])),
            ("overlap ID", lambda s: s["calibration"]["targets"][0].update(id="e1")),
            ("overlap xy", lambda s: s["calibration"]["targets"][0].update(xy=[0.5, 0.5])),
            ("raw image field", lambda s: s.update(raw_video="data")),
            ("frame", lambda s: s.update(coordinate_frame="camera")),
            ("version", lambda s: s.update(schema_version=True)),
            ("provenance", lambda s: s["provenance"].pop("timing_domain")),
            ("confidence", lambda s: s["samples"][0].update(confidence=2)),
        ]
        for name, mutate in cases:
            with self.subTest(name=name):
                session = copy.deepcopy(self.session)
                mutate(session)
                with self.assertRaises(ValueError):
                    summarize(session)

    def test_duplicate_keys_and_invalid_json(self):
        for text in ('{"schema_version":1,"schema_version":1}', '{"x":NaN}', '[1]', '{'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                load_session(text)

    def test_out_of_screen_estimates_are_not_clipped(self):
        self.session["samples"][0]["xy"] = [1.5, 0.5]
        self.assertEqual(summarize(self.session)["pointwise_errors"][0]["error"], 1.0)


if __name__ == "__main__":
    unittest.main()
