"""Run with python -m crop_ml.benchmark --help."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import time

from .data import DEFAULT_DATA, FEATURES, load_dataset


def build_tabpfn(device, seed):
    from tabpfn import TabPFNClassifier
    from tabpfn.constants import ModelVersion
    from tabpfn_extensions.many_class import ManyClassClassifier

    # Explicit checkpoint: do not let a package update silently change the model.
    base = TabPFNClassifier.create_default_for_version(
        ModelVersion.V2, device=device, random_state=seed, n_estimators=4,
        ignore_pretraining_limits=True,
    )
    return ManyClassClassifier(estimator=base, alphabet_size=10, random_state=seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--model", choices=("tabpfn", "random-forest", "all"), default="tabpfn")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--smoke", action="store_true", help="Use 10 rows per class; still retain all 22 classes")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("artifacts/tabpfn/benchmark.json"))
    args = parser.parse_args()

    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score, classification_report, f1_score, log_loss
    from sklearn.model_selection import train_test_split

    rows, labels = load_dataset(args.data)
    X, y = np.asarray(rows), np.asarray(labels)
    if min(Counter(labels).values()) < 5:
        raise ValueError("Each class needs at least five rows for a stratified holdout")
    indices = np.arange(len(y))
    if args.smoke:
        rng = np.random.default_rng(args.seed)
        indices = np.concatenate([
            rng.choice(np.flatnonzero(y == label), min(10, int((y == label).sum())), replace=False)
            for label in np.unique(y)
        ])
    train, test = train_test_split(indices, test_size=0.2, random_state=args.seed, stratify=y[indices])
    names = ("random-forest", "tabpfn") if args.model == "all" else (args.model,)
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "run_status": "running",
        "requested_models": list(names),
        "dataset_sha256": hashlib.sha256(args.data.read_bytes()).hexdigest(),
        "features": FEATURES, "seed": args.seed, "smoke": args.smoke,
        "train_indices": train.tolist(), "test_indices": test.tolist(),
        "class_counts": dict(Counter(labels)), "device": args.device,
        "warning": "Crop-label probabilities are not agronomic suitability percentages. No Sri Lankan field validation.",
        "versions": {p: version(p) for p in ("numpy", "scikit-learn")},
        "results": {},
    }
    for name in names:
        print(f"Running {name}: {len(train)} training / {len(test)} test rows", flush=True)
        if name == "tabpfn":
            model = build_tabpfn(args.device, args.seed)
            report["versions"].update({p: version(p) for p in ("tabpfn", "tabpfn-extensions", "torch")})
            report["checkpoint"] = "TabPFN V2; ManyClassClassifier alphabet_size=10"
        else:
            model = RandomForestClassifier(n_estimators=200, random_state=args.seed, n_jobs=-1)
        start = time.perf_counter()
        model.fit(X[train], y[train])
        fit_seconds = time.perf_counter() - start
        start = time.perf_counter()
        probabilities = np.asarray(model.predict_proba(X[test]))
        predict_seconds = time.perf_counter() - start
        classes = np.asarray(model.classes_)
        if probabilities.shape != (len(test), len(classes)) or not np.isfinite(probabilities).all():
            raise ValueError("Invalid probability shape or non-finite predictions")
        if (probabilities < 0).any() or not np.allclose(probabilities.sum(axis=1), 1, atol=1e-5):
            raise ValueError("Predictions must be normalized nonnegative probabilities")
        predicted = classes[probabilities.argmax(axis=1)]
        top3 = classes[np.argsort(-probabilities, axis=1, kind="stable")[:, :3]]
        result = {
            "accuracy": accuracy_score(y[test], predicted),
            "macro_f1": f1_score(y[test], predicted, average="macro", zero_division=0),
            "top3_accuracy": float(np.mean(np.any(top3 == y[test, None], axis=1))),
            "log_loss": log_loss(y[test], probabilities, labels=classes),
            "fit_seconds": fit_seconds, "predict_seconds": predict_seconds,
            "per_class": classification_report(y[test], predicted, output_dict=True, zero_division=0),
            "predictions": [{"row_index": int(i), "actual": str(actual), "top3": list(crops),
                             "top3_probabilities": sorted(map(float, probs), reverse=True)[:3]}
                            for i, actual, crops, probs in zip(test, y[test], top3, probabilities)],
        }
        report["results"][name] = result
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k not in ("per_class", "predictions")}), flush=True)
    report["run_status"] = "completed"
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(f"Report: {args.output.resolve()}")


if __name__ == "__main__":
    main()
