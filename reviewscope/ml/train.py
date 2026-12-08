"""Select and export a sentiment pipeline using only the locked training split."""

import argparse
import csv
import hashlib
import json
import platform
import re
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import joblib
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate

from .modeling import FOLDS, LABELS, MODEL_NAMES, SEED, build_model, read_split, write_csv, write_json

TOLERANCE = 0.005
SIMPLICITY = ("B1", "M2", "M1")
FILENAME = "sentiment_pipeline.joblib"
SCORING = {"accuracy": "accuracy", "f1_macro": "f1_macro"}
LR_BASELINE = {"tfidf__ngram_range": (1, 1), "model__C": 1, "model__max_iter": 2000}
FIXED_RUNS = (
    ("B0", {}, True),
    ("B1", LR_BASELINE, True),
    # The n-gram comparison is descriptive; it cannot replace the fixed baseline.
    ("B1", {**LR_BASELINE, "tfidf__ngram_range": (1, 2)}, False),
)
GRIDS = {
    "M1": {
        "tfidf__ngram_range": [(1, 1), (1, 2)],
        "model__C": [0.1, 1, 10],
        "model__class_weight": [None, "balanced"],
    },
    "M2": {
        "tfidf__ngram_range": [(1, 1), (1, 2)],
        "model__alpha": [0.1, 0.5, 1],
    },
}


def candidate_row(model_id: str, params: dict, scores: dict, best: bool) -> dict:
    return {
        "model_id": model_id,
        "model_name": MODEL_NAMES[model_id],
        "params_json": json.dumps(params, sort_keys=True),
        "best_for_model": best,
        **{key: float(value) for key, value in scores.items()},
    }


def choose_model(best: dict) -> tuple[str, str]:
    score = max(best[model]["mean_f1_macro"] for model in SIMPLICITY)
    near_best = (
        model for model in SIMPLICITY if score - best[model]["mean_f1_macro"] < TOLERANCE
    )
    chosen = min(near_best, key=lambda model: (
        best[model]["params"]["tfidf__ngram_range"][1], SIMPLICITY.index(model)
    ))
    if best[chosen]["mean_f1_macro"] == score:
        return chosen, "Highest mean CV macro-F1; exact ties favor the simpler configuration."
    return chosen, "Within 0.005 of the best mean CV macro-F1; prefer the simpler configuration."


def read_split_lock(manifest_path: Path, train_sha256: str) -> dict:
    """Carry split identity into selection without opening the held-out test CSV."""
    content = manifest_path.read_bytes()
    try:
        manifest = json.loads(content.decode("utf-8-sig"))
        lock = {
            "manifest_file": manifest_path.name,
            "manifest_sha256": hashlib.sha256(content).hexdigest(),
            "source": manifest["source"],
            "input_sha256": manifest["input_sha256"],
            "train_sha256": manifest["splits"]["train"]["sha256"],
            "test_sha256": manifest["splits"]["test"]["sha256"],
        }
        train_entry = manifest["splits"]["train"]
        if "source_counts" in train_entry:
            counts = train_entry["source_counts"]
            if (not isinstance(counts, dict) or not counts
                    or any(not key or type(value) is not int or value <= 0 for key, value in counts.items())
                    or sum(counts.values()) != train_entry["rows"]):
                raise ValueError("Invalid training review counts by source")
            lock["train_source_counts"] = counts
        if not isinstance(lock["source"], str) or not lock["source"].strip():
            raise ValueError("Missing source")
        for key in ("input_sha256", "train_sha256", "test_sha256"):
            if not isinstance(lock[key], str) or not re.fullmatch(r"[0-9a-f]{64}", lock[key]):
                raise ValueError(f"Invalid {key}")
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Invalid split manifest {manifest_path.name}: {error}") from error
    if lock["train_sha256"] != train_sha256:
        raise ValueError("Training file does not match the split manifest")
    if lock["train_sha256"] == lock["test_sha256"]:
        raise ValueError("Split manifest must not lock the same file as both train and test")
    return lock


def train(train_path: Path, output_dir: Path, dataset: str = "unspecified", jobs: int = 1,
          manifest_path: Path | None = None) -> dict:
    if (output_dir / "test_metrics.csv").exists():
        raise ValueError("Output already contains test results; use a new run directory")
    split = read_split(train_path, min_per_label=FOLDS)
    lock = read_split_lock(manifest_path, split.sha256) if manifest_path is not None else None
    if lock is not None and lock.get("train_source_counts", split.source_counts) != split.source_counts:
        raise ValueError("Training CSV sources do not match the split manifest")
    cv = StratifiedKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    rows, best, fitted = [], {}, {}
    for model_id, params, use_for_selection in FIXED_RUNS:
        model = build_model(model_id, params)
        result = cross_validate(model, split.texts, split.labels, cv=cv, scoring=SCORING,
                                n_jobs=jobs, error_score="raise")
        scores = {f"{kind}_{metric}": float(getattr(result[f"test_{metric}"], kind)())
                  for metric in SCORING for kind in ("mean", "std")}
        scores["mean_fit_seconds"] = float(result["fit_time"].mean())
        rows.append(candidate_row(model_id, params, scores, use_for_selection))
        if use_for_selection:
            best[model_id] = {"params": params, **scores}
            if model_id != "B0":
                fitted[model_id] = model.fit(split.texts, split.labels)

    for model_id, grid in GRIDS.items():
        search = GridSearchCV(build_model(model_id), grid, cv=cv, scoring=SCORING,
                              refit="f1_macro", n_jobs=jobs, error_score="raise")
        search.fit(split.texts, split.labels)
        results = search.cv_results_
        for i, params in enumerate(results["params"]):
            scores = {f"{kind}_{metric}": float(results[f"{kind}_test_{metric}"][i])
                      for metric in SCORING for kind in ("mean", "std")}
            scores["mean_fit_seconds"] = float(results["mean_fit_time"][i])
            is_best = i == search.best_index_
            rows.append(candidate_row(model_id, params, scores, is_best))
            if is_best:
                best[model_id] = {"params": params, **scores}
        fitted[model_id] = search.best_estimator_

    selected, reason = choose_model(best)
    best["B0"]["tfidf_features"] = None  # Dummy does not use text features.
    for model_id, pipeline in fitted.items():
        best[model_id]["tfidf_features"] = len(pipeline.named_steps["tfidf"].vocabulary_)
    versions = {package: version(package) for package in ("scikit-learn", "numpy", "scipy", "joblib")}
    versions["python"] = platform.python_version()
    selection = {
        "selected_model_id": selected,
        "seed": SEED,
        "cv_folds": FOLDS,
        "dataset": dataset,
        "train_file": train_path.name,
        "train_sha256": split.sha256,
        "train_rows": len(split.ids),
        "train_labels": dict(Counter(split.labels)),
        "rule": "Rank B1/M1/M2 by mean CV macro-F1. Within <0.005 of the best, "
                "prefer unigrams, then B1, M2, M1. B0 is comparison only.",
        "reason": reason,
        "models": best,
        "versions": versions,
    }
    if lock is not None:
        selection["split_lock"] = lock
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "cv_results.csv", list(rows[0]), rows)
    pipeline_path = output_dir / FILENAME
    joblib.dump(fitted[selected], pipeline_path, compress=3)
    selection["pipeline_sha256"] = hashlib.sha256(pipeline_path.read_bytes()).hexdigest()
    write_json(output_dir / "selection.json", selection)
    write_json(output_dir / "metadata.json", {
        "model_name": MODEL_NAMES[selected],
        "model_id": selected,
        "labels": LABELS,
        "input_column": "text",
        "dataset": dataset,
        "train_file": train_path.name,
        "train_sha256": split.sha256,
        "pipeline_sha256": selection["pipeline_sha256"],
        "seed": SEED,
        "versions": versions,
        "params": best[selected]["params"],
        "tfidf_features": best[selected]["tfidf_features"],
        "pipeline": FILENAME,
        "selection": "selection.json",
        "cv_results": "cv_results.csv",
        **({"split_lock": lock} if lock is not None else {}),
    })
    return selection


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=Path("data/processed/train.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts"))
    parser.add_argument("--dataset", default="unspecified", help="Source/version recorded in metadata")
    parser.add_argument("--manifest", type=Path, help="Lock train/test to the prepared split manifest")
    parser.add_argument("--jobs", type=int, default=1, help="CV jobs; -1 uses all processors")
    args = parser.parse_args()
    try:
        selection = train(args.train, args.output_dir, args.dataset, args.jobs, manifest_path=args.manifest)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Training failed: {error}\n")
    print(f"Selected {selection['selected_model_id']} using train CV; test was not read.")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
