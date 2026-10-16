"""Transform and query only the supplied Sri Lankan Data/ reference tables."""
import argparse
import json
from pathlib import Path

from crop_ml.local_pipeline import DataOnlyPipeline

# Edit these readings or pass --input path/to/reading.json.
# N/P/K and rainfall are retained but not scored because measurement bases differ.
reading = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 25,
    "humidity": 80,
    "ph": 6.5,
    "rainfall": 200,
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON reading; otherwise use the dictionary in this script")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/local_pipeline"))
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8-sig")) if args.input else reading
    pipeline = DataOnlyPipeline()
    result = pipeline.recommend(payload, limit=args.limit)
    pipeline.transform(args.output_dir / "transformed_reference.json")
    destination = args.output_dir / "recommendation.json"
    destination.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    for row in result["recommendations"]:
        score = row["reference_match_pct"]
        match = f"{score:.2f}%" if score is not None else "unavailable"
        coverage = row["match_coverage"]
        print(f"{row['crop_name']}: reference match {match} "
              f"({coverage['assessed']}/{coverage['total']} inputs assessed); {row['status']}")
    if not result["recommendations"]:
        print("No crop profiles passed the available checks.")
    print("Reference-match percentages are heuristic scores, not predicted growth or harvest yield.")
    for warning in result["warnings"]:
        print("Note:", warning)
    print(f"Full report: {destination.resolve()}")


if __name__ == "__main__":
    main()
