"""Evaluate already-selected pipelines on the locked test split."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import joblib
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)

from .modeling import LABELS, MODEL_NAMES, build_model, check_disjoint, read_split, write_csv, write_json
from .train import FILENAME

METRICS = "test_metrics.csv"
PREDICTIONS = "test_predictions.csv"
CONFUSION_CSV = "confusion_matrix.csv"
CONFUSION_PNG = "confusion_matrix.png"
ERROR_ANALYSIS = "error_analysis.md"
EVALUATION = "evaluation.json"


def write_confusion(output_dir: Path, matrix, model_id: str) -> None:
    rows = [dict(zip(LABELS, row)) | {"true_label": label} for row, label in zip(matrix, LABELS)]
    write_csv(output_dir / CONFUSION_CSV, ["true_label", *LABELS], rows)
    figure = Figure(figsize=(5.5, 4.5), layout="constrained")
    FigureCanvasAgg(figure)
    ax = figure.subplots()
    ConfusionMatrixDisplay(matrix, display_labels=LABELS).plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set(title=f"Ma trận nhầm lẫn – tập test ({model_id})",
           xlabel="Nhãn dự đoán", ylabel="Nhãn tham chiếu")
    figure.savefig(output_dir / CONFUSION_PNG, dpi=140)


def write_error_list(path: Path, model_id: str, predictions: list[dict]) -> None:
    groups = {(true, predicted): [] for true in LABELS for predicted in LABELS if true != predicted}
    for row in predictions:
        direction = row["true_label"], row["predicted_label"]
        if direction in groups:
            groups[direction].append(row["review_id"])
    lines = [
        f"# Mẫu lỗi cần đọc — {model_id}", "",
        "Chọn tối đa 8 ID mỗi hướng, theo ID đã sắp xếp. Đây là danh sách lỗi để nhóm đọc thủ công, "
        "không phải kết luận về nguyên nhân. Đối chiếu ID với test cục bộ; chỉ trích đoạn đã ẩn thông tin.", "",
        "| Nhãn tham chiếu | Nhãn dự đoán | Số lỗi |", "|---|---|---:|",
        *(f"| {true} | {predicted} | {len(ids)} |" for (true, predicted), ids in groups.items()),
        "", "| Review ID | Nhãn tham chiếu | Nhãn dự đoán | Nhóm lỗi / lý giải / cải thiện |",
        "|---|---|---|---|",
    ]
    for (true, predicted), ids in groups.items():
        for review_id in sorted(ids)[:8]:
            cell = " ".join(review_id.split())
            cell = cell.replace("\\", "\\\\").replace("|", "\\|").replace("<", "&lt;")
            lines.append(f"| {cell} | {true} | {predicted} | Chờ đọc thủ công |")
    if not any(groups.values()):
        lines += ["", "Không có lỗi trên tập test này; không suy ra mô hình luôn đúng."]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def evaluate(train_path: Path, test_path: Path, output_dir: Path) -> dict:
    selection = json.loads((output_dir / "selection.json").read_text(encoding="utf-8"))
    metadata_path = output_dir / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    train = read_split(train_path)
    if train.sha256 != selection["train_sha256"]:
        raise ValueError("Training file changed after model selection")
    pipeline_path = output_dir / FILENAME
    if hashlib.sha256(pipeline_path.read_bytes()).hexdigest() != selection["pipeline_sha256"]:
        raise ValueError("Pipeline artifact does not match model selection")
    test = read_split(test_path)
    lock = selection.get("split_lock")
    if lock is not None and test.sha256 != lock["test_sha256"]:
        raise ValueError("Test file does not match the split manifest locked at training")
    check_disjoint(train, test)
    if (output_dir / EVALUATION).exists():
        previous = json.loads((output_dir / EVALUATION).read_text(encoding="utf-8"))
        if test.sha256 != previous["test_sha256"]:
            raise ValueError("Test file changed after evaluation; use a new run directory")

    chosen = selection["selected_model_id"]
    # Only load artifacts created by the team; joblib deserialization executes Python code.
    selected_model = joblib.load(pipeline_path)
    metrics, predictions = [], []
    for model_id, model_name in MODEL_NAMES.items():
        config = selection["models"][model_id]
        model = selected_model if model_id == chosen else build_model(model_id, config["params"])
        if model_id != chosen:
            model.fit(train.texts, train.labels)
        predicted = model.predict(test.texts)
        precision, recall, f1, support = precision_recall_fscore_support(
            test.labels, predicted, labels=LABELS, zero_division=0,
        )
        row = {
            "model_id": model_id,
            "model_name": model_name,
            "selected": model_id == chosen,
            "cv_mean_f1_macro": config["mean_f1_macro"],
            "cv_std_f1_macro": config["std_f1_macro"],
            "accuracy": accuracy_score(test.labels, predicted),
            "f1_macro": f1_score(test.labels, predicted, labels=LABELS, average="macro", zero_division=0),
        }
        for i, label in enumerate(LABELS):
            row.update({f"precision_{label}": precision[i], f"recall_{label}": recall[i],
                        f"f1_{label}": f1[i], f"support_{label}": support[i]})
        metrics.append(row)
        model_predictions = [{"review_id": review_id, "true_label": true,
                              "predicted_label": prediction, "model_id": model_id}
                             for review_id, true, prediction in zip(test.ids, test.labels, predicted)]
        predictions.extend(model_predictions)
        if model_id == chosen:
            selected_predictions = model_predictions
            matrix = confusion_matrix(test.labels, predicted, labels=LABELS)

    write_csv(output_dir / METRICS, list(metrics[0]), metrics)
    write_csv(output_dir / PREDICTIONS, list(predictions[0]), predictions)
    write_confusion(output_dir, matrix, chosen)
    if not (output_dir / ERROR_ANALYSIS).exists():
        write_error_list(output_dir / ERROR_ANALYSIS, chosen, selected_predictions)
    evaluation = {
        "selected_model_id": chosen,
        "train_sha256": train.sha256,
        "test_file": test_path.name,
        "test_sha256": test.sha256,
        "test_rows": len(test.ids),
        "test_labels": dict(Counter(test.labels)),
        **({"split_manifest_sha256": lock["manifest_sha256"]} if lock is not None else {}),
    }
    write_json(output_dir / EVALUATION, evaluation)
    metadata["evaluation"] = {
        "manifest": EVALUATION, "metrics": METRICS, "predictions": PREDICTIONS,
        "confusion_matrix": CONFUSION_PNG, "confusion_matrix_csv": CONFUSION_CSV,
        "error_analysis": ERROR_ANALYSIS,
    }
    write_json(metadata_path, metadata)
    return evaluation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, epilog="Only load artifacts created by the team.")
    parser.add_argument("--train", type=Path, default=Path("data/processed/train.csv"))
    parser.add_argument("--test", type=Path, default=Path("data/processed/test.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    try:
        evaluation = evaluate(args.train, args.test, args.output_dir)
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.exit(2, f"Evaluation failed: {error}\n")
    print(f"Evaluated four models on {evaluation['test_rows']} test reviews.")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
