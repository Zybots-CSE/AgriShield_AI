"""A real estimator test of the report pipeline; no checkpoint download needed."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "Install requirements-tabpfn.txt for estimator test")
class BenchmarkTests(unittest.TestCase):
    def test_real_random_forest_report(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report.json"
            subprocess.run(
                [sys.executable, "-m", "crop_ml.benchmark", "--model", "random-forest",
                 "--smoke", "--output", str(output)], check=True,
                cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True,
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["run_status"], "completed")
            train, test = set(report["train_indices"]), set(report["test_indices"])
            self.assertFalse(train & test)
            self.assertEqual((len(train), len(test)), (176, 44))
            self.assertEqual(len(report["class_counts"]), 22)
            result = report["results"]["random-forest"]
            self.assertEqual(len(result["predictions"]), 44)
            self.assertEqual(len(result["per_class"]) - 3, 22)
            self.assertGreaterEqual(result["top3_accuracy"], result["accuracy"])
            for prediction in result["predictions"]:
                self.assertEqual(len(prediction["top3"]), 3)
                self.assertEqual(len(set(prediction["top3"])), 3)
                self.assertTrue(all(0 <= p <= 1 for p in prediction["top3_probabilities"]))
