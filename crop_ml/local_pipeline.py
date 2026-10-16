"""Offline reference pipeline. Reads only the two explicitly listed Data/ CSVs."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re

DATA_ROOT = Path(__file__).resolve().parents[1] / "Data"
SOURCES = ("ml_training/srilankan_crop_nutrient_benchmarks.csv",
           "administrative/srilanka_gnd_soil_aer_mapping.csv")
NUMERIC_FIELDS = ("target_n_kg_ha", "target_p_kg_ha", "target_k_kg_ha", "ph_min", "ph_max",
                  "ec_max_ds_m", "opt_temp_min_c", "opt_temp_max_c", "opt_humidity_pct", "opt_rainfall_mm")
ADMIN_FIELDS = ("district", "ai_range", "gnd_name", "aer_code", "terrain", "major_soil", "annual_rf_mm")


def number(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result


def normalized(value):
    return " ".join(value.strip().split())


class DataOnlyPipeline:
    def __init__(self, data_root=DATA_ROOT):
        self.data_root = Path(data_root).resolve()
        self.manifest = []
        self.profiles = self._load_profiles()
        self.locations = self._load_locations()

    def _read(self, relative, required):
        path = (self.data_root / relative).resolve()
        if not path.is_relative_to(self.data_root):
            raise ValueError("Source must remain inside Data/")
        raw = path.read_bytes()
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        missing = set(required) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{relative}: missing columns {sorted(missing)}")
        rows = list(reader)
        self.manifest.append({"path": "Data/" + relative, "sha256": hashlib.sha256(raw).hexdigest(),
                              "source_rows": len(rows), "review_status": "not_independently_validated"})
        return rows

    def _load_profiles(self):
        rows = self._read(SOURCES[0], ("crop_id", "crop_name", "category", *NUMERIC_FIELDS))
        profiles, seen = [], set()
        for row in rows:
            profile = {key: normalized(row[key]) for key in ("crop_id", "crop_name", "category")}
            if not profile["crop_id"] or not profile["crop_name"] or profile["crop_id"] in seen:
                raise ValueError("Crop IDs must be unique and crop IDs/names nonempty")
            seen.add(profile["crop_id"])
            profile.update({key: number(row[key], key) for key in NUMERIC_FIELDS})
            if (not 0 <= profile["ph_min"] <= profile["ph_max"] <= 14
                    or profile["opt_temp_min_c"] > profile["opt_temp_max_c"]
                    or not 0 <= profile["opt_humidity_pct"] <= 100
                    or any(profile[key] < 0 for key in ("target_n_kg_ha", "target_p_kg_ha",
                                                       "target_k_kg_ha", "ec_max_ds_m", "opt_rainfall_mm"))):
                raise ValueError(f"Invalid reference ranges for {profile['crop_id']}")
            profiles.append(profile)
        if not profiles:
            raise ValueError("No crop reference profiles found")
        return profiles

    def _load_locations(self):
        records = self._read(SOURCES[1], ADMIN_FIELDS)
        locations, seen = [], set()
        for row in records:
            record = {key: normalized(row[key]) for key in ADMIN_FIELDS}
            match = re.fullmatch(r"([DIW][LMU]\d+)([a-z]?)(?:-.*)?", record["aer_code"], re.IGNORECASE)
            record["normalized_aer_code"] = match.group(1).upper() + match.group(2).lower() if match else None
            key = tuple(record.values())
            if key not in seen:
                seen.add(key)
                locations.append(record)
        return locations

    def transform(self, output):
        """Save cleaned records and exact input provenance without changing raw data."""
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({"schema_version": 1, "sources": self.manifest,
                                     "crop_profiles": self.profiles, "locations": self.locations},
                                    indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")

    def resolve_location(self, reading):
        filters = {key: normalized(reading[key]).casefold() for key in ("district", "ai_range", "gnd_name")
                   if key in reading and reading[key] is not None}
        if not filters:
            return None
        if "district" not in filters or "gnd_name" not in filters:
            raise ValueError("Location lookup requires district and gnd_name; add ai_range if ambiguous")
        matches = [row for row in self.locations if all(row[key].casefold() == value for key, value in filters.items())]
        if not matches:
            raise ValueError("No matching location in the provided Data/ mapping; no external fallback")
        if len(matches) != 1:
            raise ValueError("Ambiguous location; supply ai_range or resolve duplicate source mappings")
        return matches[0]

    def recommend(self, reading, limit=5):
        if not isinstance(reading, dict):
            raise ValueError("Input must be a JSON object")
        allowed = {"N", "P", "K", "temperature", "humidity", "ph", "rainfall", "ec_ds_m",
                   "district", "gnd_name", "ai_range", "water_regime"}
        if set(reading) - allowed:
            raise ValueError(f"Unsupported input fields: {sorted(set(reading) - allowed)}")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        values = {key: number(reading[key], key) for key in
                  ("N", "P", "K", "temperature", "humidity", "ph", "rainfall", "ec_ds_m") if key in reading}
        for key, value in values.items():
            if ((key != "temperature" and value < 0) or (key == "ph" and value > 14)
                    or (key == "humidity" and value > 100) or (key == "temperature" and value <= -273.15)):
                raise ValueError(f"Invalid {key}")
        for key in ("district", "gnd_name", "ai_range", "water_regime"):
            if key in reading and (not isinstance(reading[key], str) or not reading[key].strip()):
                raise ValueError(f"{key} must be a nonempty string")
        water = reading.get("water_regime")
        if water is not None and water not in ("irrigated", "rainfed"):
            raise ValueError("water_regime must be irrigated or rainfed")
        location = self.resolve_location(reading)
        aer = location["normalized_aer_code"] if location else None
        climate = "wet" if aer and aer.startswith("W") else "dry" if aer and aer.startswith(("D", "I")) else None
        warnings = ["Reference matching only; no ML training, pretrained model, Kaggle data, or network access.",
                    "Local source tables have not been independently agronomically validated.",
                    "AER is location context; this pipeline does not establish regional eligibility for non-rice crops."]
        missing = [key for key in ("ph", "ec_ds_m") if key not in values]
        if missing:
            warnings.append("Incomplete physiological checks: missing " + ", ".join(missing))
        if not location:
            warnings.append("No location supplied; rice zone variants cannot be resolved.")
        if water is None:
            warnings.append("No water_regime supplied; rice water-regime variants cannot be resolved.")
        ignored = [key for key in ("N", "P", "K", "rainfall") if key in values]
        if ignored:
            warnings.append("Not scored: " + ", ".join(ignored) + ". Nutrient application targets are not soil measurements; rainfall reference period is undocumented.")
        candidates, rejected = [], []
        for profile in self.profiles:
            reasons, checks = [], {}
            crop = profile["crop_id"]
            if crop.startswith("rice_"):
                if climate and not crop.endswith("_" + climate):
                    reasons.append("Rice reference zone differs from the mapped AER climate group")
                if water and not crop.startswith("rice_" + water + "_"):
                    reasons.append("Rice reference water regime differs from the input")
            if "ph" in values:
                checks["ph"] = profile["ph_min"] <= values["ph"] <= profile["ph_max"]
                if not checks["ph"]:
                    reasons.append(f"pH outside source range [{profile['ph_min']}, {profile['ph_max']}]")
            if "ec_ds_m" in values:
                checks["ec_ds_m"] = values["ec_ds_m"] <= profile["ec_max_ds_m"]
                if not checks["ec_ds_m"]:
                    reasons.append(f"EC exceeds source maximum {profile['ec_max_ds_m']} dS/m")
            distances = {}
            if "temperature" in values:
                distances["temperature_distance_c"] = max(profile["opt_temp_min_c"] - values["temperature"],
                                                          values["temperature"] - profile["opt_temp_max_c"], 0)
            if "humidity" in values:
                distances["humidity_distance_percentage_points"] = abs(values["humidity"] - profile["opt_humidity_pct"])
            # Explicit heuristic, not an outcome probability. Missing inputs do
            # not become zero-valued readings; report coverage separately.
            components = {key: float(passed) for key, passed in checks.items()}
            if "temperature" in values:
                width = profile["opt_temp_max_c"] - profile["opt_temp_min_c"]
                distance = distances["temperature_distance_c"]
                components["temperature"] = max(0.0, 1 - distance / width) if width else float(distance == 0)
            if "humidity" in values:
                components["humidity"] = max(0.0, 1 - distances["humidity_distance_percentage_points"] / 100)
            percentage = round(100 * sum(components.values()) / len(components), 2) if components else None
            result = {"crop_id": crop, "crop_name": profile["crop_name"], "checks": checks,
                      "preference_distances": distances, "reference": profile,
                      "reference_match_pct": percentage,
                      "match_components": {key: round(100 * score, 2) for key, score in components.items()},
                      "match_coverage": {"assessed": len(components), "total": 4,
                                         "missing": [key for key in ("ph", "ec_ds_m", "temperature", "humidity")
                                                     if key not in components]}}
            if reasons:
                rejected.append(result | {"reasons": reasons})
            else:
                candidates.append(result | {"status": "incomplete_checks" if missing else "passed_available_checks"})
        candidates.sort(key=lambda row: (-(row["reference_match_pct"] if row["reference_match_pct"] is not None else -1),
                                        row["preference_distances"].get("temperature_distance_c", 0),
                                        row["preference_distances"].get("humidity_distance_percentage_points", 0),
                                        row["crop_id"]))
        return {"method": "local_reference_filter_and_distance_ranking", "sources": self.manifest,
                "input": reading, "location": location, "warnings": warnings,
                "ranking_rule": "Descending reference-match percentage; ties use temperature distance, humidity distance, then crop_id.",
                "match_formula": "Equal mean of available components: pH/EC pass=100%, fail=0%; temperature=max(0,1-distance/range_width)*100; humidity=max(0,1-distance_in_percentage_points/100)*100. Missing inputs excluded; report coverage separately. No growth or yield prediction.",
                "missing_checks": missing, "candidate_count": len(candidates),
                "recommendations": candidates[:limit], "rejected": rejected}
