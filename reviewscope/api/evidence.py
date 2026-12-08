"""Expose aggregate metrics for the loaded bundle without publishing review data."""

import csv
from math import isclose
from pathlib import Path

from reviewscope.ml.predict import LABELS

from .schemas import Evaluation, ModelInfo, ModelScores


def model_info(metadata: dict) -> ModelInfo:
    return ModelInfo(
        name=metadata.get("model_name") or "Mô hình phân loại",
        dataset=metadata.get("dataset") or "Không xác định",
        train_sources=metadata.get("split_lock", {}).get("train_source_counts", {}),
    )


def read_evaluation(directory: Path, metadata: dict, model: ModelInfo) -> Evaluation:
    if not metadata.get("evaluation"):
        raise FileNotFoundError("No saved evaluation in the model bundle")
    with (directory / "test_metrics.csv").open(encoding="utf-8", newline="") as stream:
        scores = [ModelScores(
            id=row["model_id"], name=row["model_name"], selected=row["selected"] == "True",
            macro_f1=row["f1_macro"], accuracy=row["accuracy"], recall_negative=row["recall_negative"],
        ) for row in csv.DictReader(stream)]
    selected = [score for score in scores if score.selected]
    if len(selected) != 1 or selected[0].id != metadata.get("model_id"):
        raise ValueError("Evaluation does not identify the loaded model")
    if len({score.id for score in scores}) != len(scores):
        raise ValueError("Evaluation repeats a model ID")

    with (directory / "confusion_matrix.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if tuple(row["true_label"] for row in rows) != LABELS:
        raise ValueError("Confusion matrix labels do not match the loaded model")
    matrix = tuple(tuple(int(row[label]) for label in LABELS) for row in rows)
    if any(count < 0 for row in matrix for count in row) or not (total := sum(map(sum, matrix))):
        raise ValueError("Confusion matrix has invalid counts")
    (tn, fp), (fn, tp) = matrix
    # Catch mixed artifacts from different runs before presenting them as one evaluation.
    false_predictions = fp + fn
    f1 = [(2 * correct / denom if (denom := 2 * correct + false_predictions) else 0.0)
          for correct in (tn, tp)]
    expected = ((tn + tp) / total, sum(f1) / 2, tn / (tn + fp) if tn + fp else 0.0)
    winner = selected[0]
    actual = (winner.accuracy, winner.macro_f1, winner.recall_negative)
    if not all(isclose(a, b, rel_tol=0, abs_tol=1e-6) for a, b in zip(actual, expected)):
        raise ValueError("Evaluation metrics do not match the confusion matrix")
    return Evaluation(model=model, scores=scores, labels=LABELS, matrix=matrix, test_rows=total)
