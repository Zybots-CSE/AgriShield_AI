"""Strict dataset validation; usable without third-party dependencies."""
import csv
import math
from pathlib import Path

FEATURES = ("N", "P", "K", "temperature", "humidity", "ph", "rainfall")
DEFAULT_DATA = Path(__file__).resolve().parents[1] / "Data/ml_training/crop_recommendation_kaggle.csv"


def load_dataset(path=DEFAULT_DATA):
    rows, labels, seen = [], [], set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set((*FEATURES, "label")) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")
        for line, record in enumerate(reader, 2):
            try:
                values = tuple(float(record[name]) for name in FEATURES)
                label = record["label"].strip()
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"Invalid record at line {line}") from exc
            if not label or not all(math.isfinite(v) for v in values):
                raise ValueError(f"Empty label or non-finite feature at line {line}")
            if values in seen:
                raise ValueError(f"Duplicate feature vector at line {line}; resolve before splitting")
            seen.add(values)
            rows.append(values)
            labels.append(label)
    if len(set(labels)) < 2:
        raise ValueError("At least two crop classes are required")
    return rows, labels
