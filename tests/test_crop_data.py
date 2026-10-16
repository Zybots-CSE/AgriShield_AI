import csv
from pathlib import Path
import tempfile
import unittest

from crop_ml.data import FEATURES, load_dataset


class DatasetTests(unittest.TestCase):
    def test_repository_dataset(self):
        rows, labels = load_dataset()
        self.assertEqual(len(rows), 2200)
        self.assertEqual(len(set(labels)), 22)
        self.assertTrue(all(len(row) == 7 for row in rows))

    def check_invalid(self, header, records):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            with path.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(header)
                writer.writerows(records)
            with self.assertRaises(ValueError):
                load_dataset(path)

    def test_missing_column(self):
        self.check_invalid(["N", "label"], [[1, "rice"]])

    def test_nonfinite(self):
        self.check_invalid([*FEATURES, "label"], [["nan", 1, 1, 25, 60, 6, 100, "rice"]])

    def test_duplicate_features(self):
        self.check_invalid([*FEATURES, "label"], [[1, 1, 1, 25, 60, 6, 100, label] for label in ("rice", "maize")])

    def test_blank_label(self):
        self.check_invalid([*FEATURES, "label"], [[1, 1, 1, 25, 60, 6, 100, " "]])


if __name__ == "__main__":
    unittest.main()
