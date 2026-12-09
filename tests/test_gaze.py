"""Deterministic tests of the neutral derived gaze contract."""
import copy
import json
import sys
import tomllib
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

    def _v2(self):
        session = copy.deepcopy(self.session)
        session["schema_version"] = 2
        session["coordinate_convention"] = {
            "origin": "top_left", "x_direction": "right", "y_direction": "down",
            "mirrored": False,
        }
        session["calibration"].update(
            version=session["provenance"]["calibration_version"],
            start_ns=0, end_ns=10,
            hashes={"software": "a" * 64, "model": "b" * 64, "config": "c" * 64},
            parameters_sha256="d" * 64, diagnostics={"synthetic_residual": 0.0},
            records=[
                {"timestamp_ns": 1, "target_id": "c1", "accepted": False,
                 "xy": None, "reason": "synthetic_rejection"},
                {"timestamp_ns": 2, "target_id": "c1", "accepted": True, "xy": [0, 0]},
            ],
        )
        for sample in session["samples"]:
            sample["timestamp_ns"] += 100
        return session

    def test_v2_roundtrip_and_v1_compatibility(self):
        result = summarize(load_session(json.dumps(self._v2())))
        original = summarize(self.session)
        for key in ("median_error", "p90_error", "p95_error", "valid_sample_fraction"):
            self.assertEqual(original[key], result[key])

    def test_v2_invalid_calibration_and_convention(self):
        cases = [
            lambda s: s.pop("coordinate_convention"),
            lambda s: s["coordinate_convention"].update(mirrored=True),
            lambda s: s["coordinate_convention"].update(y_direction="up"),
            lambda s: s["calibration"].update(version="other"),
            lambda s: s["calibration"].update(start_ns=11),
            lambda s: s["calibration"].update(parameters_sha256=None),
            lambda s: s["calibration"]["hashes"].update(model="bad"),
            lambda s: s["calibration"]["records"][1].update(timestamp_ns=11),
            lambda s: s["calibration"]["records"][1].update(timestamp_ns=1),
            lambda s: s["calibration"]["records"][1].update(target_id="e1"),
            lambda s: s["calibration"]["records"][1].update(accepted=1),
            lambda s: s["calibration"]["records"][0].pop("reason"),
            lambda s: s["calibration"]["records"].pop(),
            lambda s: s["calibration"]["diagnostics"].update(residual=float("nan")),
            lambda s: s["samples"][0].update(timestamp_ns=10),
        ]
        for index, mutate in enumerate(cases):
            with self.subTest(case=index):
                session = self._v2()
                mutate(session)
                with self.assertRaises(ValueError):
                    summarize(session)

    def test_v2_failed_calibration(self):
        session = self._v2()
        session["calibration"].update(status="failed", parameters_sha256=None, records=[])
        session["samples"] = []
        self.assertTrue(summarize(session)["calibration_failed"])

    def test_nonstring_object_keys_and_deep_json(self):
        for obj in (self.session, self.session["provenance"], self.session["samples"][0]):
            obj[1] = "wrong"
            obj["extra"] = "wrong"
            with self.assertRaises(ValueError):
                summarize(self.session)
            del obj[1], obj["extra"]
        with self.assertRaises(ValueError):
            load_session("[" * 5000 + "]" * 5000)

    def test_single_and_unsorted_error_percentiles(self):
        self.session["samples"] = self.session["samples"][:2]
        self.session["samples"][0]["xy"] = [0.8, 0.9]
        self.session["samples"][1]["xy"] = [0.5, 0.5]
        self.assertAlmostEqual(summarize(self.session)["p95_error"], 0.475)
        self.session["samples"].pop()
        self.assertAlmostEqual(summarize(self.session)["median_error"], 0.5)
        self.assertAlmostEqual(summarize(self.session)["p95_error"], 0.5)

    def test_package_metadata_matches_contract(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        component = json.loads((ROOT / "config/component.json").read_text())
        contract = json.loads((ROOT / "contracts/api.json").read_text())
        self.assertEqual(project["name"], component["package_identifier"])
        self.assertEqual(project["name"], contract["name"])
        self.assertEqual(project["version"], component["version"])
        self.assertEqual(project["version"], contract["api_version"])
        self.assertIn(f'version: "{project["version"]}"', (ROOT / "CITATION.cff").read_text())
        self.assertEqual(project["dependencies"], component["dependencies"])

    def test_out_of_screen_estimates_are_not_clipped(self):
        self.session["samples"][0]["xy"] = [1.5, 0.5]
        self.assertEqual(summarize(self.session)["pointwise_errors"][0]["error"], 1.0)


if __name__ == "__main__":
    unittest.main()
