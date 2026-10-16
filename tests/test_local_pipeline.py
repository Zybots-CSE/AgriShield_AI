import csv
import json
from pathlib import Path
import tempfile
import unittest

from crop_ml.local_pipeline import DataOnlyPipeline, SOURCES


class LocalPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pipeline = DataOnlyPipeline()

    def test_sources_are_local_and_explicit(self):
        self.assertEqual([r["path"] for r in self.pipeline.manifest], ["Data/" + p for p in SOURCES])
        self.assertEqual(len(self.pipeline.profiles), 21)
        self.assertEqual(self.pipeline.manifest[1]["source_rows"], 10834)
        self.assertTrue(all(len(s["sha256"]) == 64 for s in self.pipeline.manifest))

    def test_location_normalization_and_rice_variant(self):
        result = self.pipeline.recommend(dict(district=" anuradhapura ", gnd_name="ALUTHGAMA",
                                             ai_range="Gambirigaswewa", water_regime="irrigated", ph=6, ec_ds_m=1), 21)
        self.assertEqual(result["location"]["normalized_aer_code"], "DL1b")
        rice = [r["crop_id"] for r in result["recommendations"] if r["crop_id"].startswith("rice_")]
        self.assertEqual(rice, ["rice_irrigated_dry"])

    def test_ph_and_salinity_reject_all(self):
        result = self.pipeline.recommend({"ph": 0, "ec_ds_m": 100})
        self.assertEqual(result["candidate_count"], 0)
        self.assertEqual(len(result["rejected"]), 21)

    def test_no_fabricated_nutrient_or_rainfall_score(self):
        base = {"ph": 6.5, "temperature": 25, "humidity": 80}
        first = self.pipeline.recommend(base)
        second = self.pipeline.recommend(base | {"N": 99999, "P": 1, "K": 0, "rainfall": 99999})
        self.assertEqual(first["recommendations"], second["recommendations"])
        self.assertIn("ec_ds_m", first["missing_checks"])
        self.assertTrue(all(r["status"] == "incomplete_checks" for r in first["recommendations"]))

    def test_invalid_input_and_unknown_location(self):
        for payload in ({"ph": 15}, {"ph": float("nan")}, {"humidity": 101}, {"N": True},
                        {"ec_ds_m": -1}, {"district": "unknown", "gnd_name": "unknown"},
                        {"district": "Anuradhapura"}, {"unknown": 1}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.pipeline.recommend(payload)

    def test_percentage_and_coverage(self):
        result = self.pipeline.recommend({"ph": 6.5, "ec_ds_m": 1, "temperature": 25, "humidity": 80}, 21)
        banana = next(row for row in result["recommendations"] if row["crop_id"] == "banana")
        self.assertEqual(banana["reference_match_pct"], 98.75)
        self.assertEqual(banana["match_coverage"], {"assessed": 4, "total": 4, "missing": []})
        self.assertEqual(banana["match_components"]["humidity"], 95)
        scores = [row["reference_match_pct"] for row in result["recommendations"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_missing_inputs_not_counted_as_matches(self):
        result = self.pipeline.recommend({"ph": 6.5}, 21)
        self.assertTrue(all(row["match_coverage"]["assessed"] == 1 for row in result["recommendations"]))
        empty = self.pipeline.recommend({}, 21)
        self.assertTrue(all(row["reference_match_pct"] is None for row in empty["recommendations"]))

    def test_temperature_distance_lowers_match(self):
        payload = {"ph": 6.5, "ec_ds_m": 1, "humidity": 75}
        def banana_score(temperature):
            result = self.pipeline.recommend(payload | {"temperature": temperature}, 21)
            return next(row["reference_match_pct"] for row in result["recommendations"] if row["crop_id"] == "banana")
        self.assertEqual(banana_score(25), 100)
        self.assertLess(banana_score(35), banana_score(25))

    def test_transform_and_no_external_training_dependency(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for relative in SOURCES:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                source = self.pipeline.data_root / relative
                with source.open(encoding="utf-8-sig", newline="") as stream:
                    reader = csv.DictReader(stream)
                    with target.open("w", encoding="utf-8", newline="") as output:
                        writer = csv.DictWriter(output, fieldnames=reader.fieldnames)
                        writer.writeheader()
                        writer.writerow(next(reader))
            pipeline = DataOnlyPipeline(root)
            pipeline.transform(root / "out.json")
            report = json.loads((root / "out.json").read_text(encoding="utf-8"))
            self.assertEqual(len(report["crop_profiles"]), 1)
            self.assertEqual(len(report["locations"]), 1)
            self.assertEqual(pipeline.recommend({"ph": 6})["candidate_count"], 1)
