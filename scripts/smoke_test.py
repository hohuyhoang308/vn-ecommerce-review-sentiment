"""Run the sentiment project end to end on disposable, synthetic data."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
DATASET = "synthetic-smoke-fixture"
LABELS = ("negative", "positive")
MODELS = {"B0", "B1", "M1", "M2"}
PNG_HEADER = b"\x89PNG\r\n\x1a\n"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(stage, *args):
    print(f"\n== {stage} ==", flush=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    command = [sys.executable, *(str(arg) for arg in args)]
    try:
        subprocess.run(command, cwd=ROOT, env=env, check=True, timeout=180)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"{stage} failed (exit {error.returncode}).") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"{stage} exceeded 180 seconds.") from error


def fixture(path):
    rows = [
        {"id": f"{label[0]}{i:03}", "review": f"{text} Mẫu số {i}.",
         "label": label, "rating": (None if i == 0 else rating)}
        for label, text, rating in (
            ("negative", "Giao trễ, hàng bị hỏng.\nKhông dùng được.", 1),
            ("positive", "Đóng gói tốt, sản phẩm đúng mô tả.", 5),
        )
        for i in range(30)
    ]
    rows += [
        {**rows[0], "id": "duplicate", "review": f"  {rows[0]['review'].upper()}  "},
        {"id": "empty-review", "review": " ", "label": "negative", "rating": 3},
    ]
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                    encoding="utf-8")


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_split(source, processed):
    manifest = read_json(processed / "split_manifest.json")
    require(manifest["input_sha256"] == sha256(source), "Source hash differs from manifest.")
    require((manifest["input_rows"], manifest["clean_rows"]) == (62, 60),
            "Preparation did not remove exactly the planted invalid and duplicate rows.")
    for split, size in (("train", 48), ("test", 12)):
        path = processed / f"{split}.csv"
        entry = manifest["splits"][split]
        require(entry["sha256"] == sha256(path), f"{split} hash differs from manifest.")
        counts = Counter(row["label"] for row in read_rows(path))
        require(counts == {label: size // 2 for label in LABELS},
                f"Unexpected {split} size or stratification.")


def check_eda(eda, train):
    plots = list(eda.glob("*.png"))
    require(len(plots) == 5, "EDA must export five plots.")
    for plot in plots:
        require(plot.read_bytes().startswith(PNG_HEADER), f"Invalid PNG: {plot.name}.")
        require(plot.with_suffix(".csv").is_file(), f"Missing CSV behind {plot.name}.")
    require(sha256(train) in (eda / "summary.md").read_text(encoding="utf-8"),
            "EDA summary does not identify the training split.")


def check_evaluation(artifacts, train, test):
    metadata = read_json(artifacts / "metadata.json")
    selection = read_json(artifacts / "selection.json")
    refs = metadata["evaluation"]
    evaluation = read_json(artifacts / refs["manifest"])
    require(metadata["dataset"] == DATASET and metadata["labels"] == list(LABELS)
            and metadata["input_column"] == "text", "Unexpected demo metadata.")
    require(sha256(train) == selection["train_sha256"] == evaluation["train_sha256"],
            "Selected and evaluated models disagree on the training split.")
    require(sha256(test) == evaluation["test_sha256"], "Evaluation used the wrong test file.")
    metrics = read_rows(artifacts / refs["metrics"])
    chosen = selection["selected_model_id"]
    require(len(metrics) == len(MODELS) and {row["model_id"] for row in metrics} == MODELS,
            "Missing model comparison in the test metrics.")
    require(metadata["model_id"] == evaluation["selected_model_id"] == chosen
            and [row["model_id"] for row in metrics if row["selected"] == "True"] == [chosen],
            "Selection, evaluation, and demo disagree on the selected model.")
    actual_test = {row["review_id"]: row["label"] for row in read_rows(test)}
    predictions = read_rows(artifacts / refs["predictions"])
    for model in MODELS:
        rows = [row for row in predictions if row["model_id"] == model]
        require(len(rows) == len(actual_test)
                and {row["review_id"]: row["true_label"] for row in rows} == actual_test
                and all(row["predicted_label"] in LABELS for row in rows),
                f"Invalid test prediction handoff for {model}.")
    require((artifacts / refs["confusion_matrix"]).read_bytes().startswith(PNG_HEADER),
            "Invalid confusion matrix image for the demo.")
    pipeline = artifacts / metadata["pipeline"]
    require(sha256(pipeline) == metadata["pipeline_sha256"], "Demo pipeline hash mismatch.")
    manifest_hash = sha256(train.parent / "split_manifest.json")
    require(selection["split_lock"] == metadata["split_lock"]
            and manifest_hash == selection["split_lock"]["manifest_sha256"]
            == evaluation["split_manifest_sha256"], "The locked manifest was not preserved.")


def check_demo(artifacts, test):
    import io

    from src.predict import classify_reviews, export_reviews, load_predictor, read_reviews

    predictor = load_predictor(artifacts)
    refs = predictor.metadata["evaluation"]
    chosen = predictor.metadata["model_id"]
    expected = {row["review_id"]: row["predicted_label"]
                for row in read_rows(artifacts / refs["predictions"]) if row["model_id"] == chosen}
    test_rows = read_rows(test)
    require(predictor.predict([row["text"] for row in test_rows])
            == [expected[row["review_id"]] for row in test_rows],
            "Demo predictions differ from the selected pipeline's evaluation predictions.")
    sample = ROOT / "data" / "samples" / "reviews_sample.csv"
    reviews = read_reviews(sample.read_bytes())
    results = classify_reviews(predictor, reviews)
    exported = list(csv.DictReader(io.StringIO(export_reviews(results).decode("utf-8-sig"))))
    require(exported == results and [row["review_id"] for row in exported]
            == [row["review_id"] for row in reviews], "CSV export changed sample rows or order.")
    require(Counter(row["status"] for row in exported) == {"ok": 4, "error": 1},
            "Expected four demo predictions and one rejected blank row.")
    require(all(row["predicted_label"] in LABELS if row["status"] == "ok"
                else not row["predicted_label"] and row["error_reason"] for row in exported),
            "Demo CSV includes an invalid label or failed to explain an error.")
    print("Demo agrees with evaluation; CSV round-trip kept 4 predictions and 1 row error.")


def smoke(root):
    source, processed, artifacts = root / "reviews.jsonl", root / "processed", root / "artifacts"
    train, test, eda = processed / "train.csv", processed / "test.csv", artifacts / "eda"
    fixture(source)
    run("Prepare synthetic split", "-m", "src.prepare_data", "--input", source, "--output-dir", processed)
    check_split(source, processed)
    run("Validate split", ROOT / "scripts" / "validate_dataset.py", "--train", train, "--test", test)
    run("EDA on train only", "-m", "src.eda", "--train", train, "--output-dir", eda)
    check_eda(eda, train)
    run("Select from train only", "-m", "src.train", "--train", train,
        "--output-dir", artifacts, "--dataset", DATASET,
        "--manifest", processed / "split_manifest.json")
    require(not (artifacts / "test_metrics.csv").exists(), "Training produced test metrics.")
    run("Evaluate locked test", "-m", "src.evaluate", "--train", train,
        "--test", test, "--output-dir", artifacts)
    check_evaluation(artifacts, train, test)
    run("Load exported pipeline through the demo in a fresh process", "-c",
        "import sys; from pathlib import Path; from scripts.smoke_test import check_demo; "
        "check_demo(Path(sys.argv[1]), Path(sys.argv[2]))", artifacts, test)


def main():
    try:
        with TemporaryDirectory(prefix="sentiment-smoke-") as folder:
            smoke(Path(folder))
    except (RuntimeError, OSError, ValueError, KeyError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("\nPASS: synthetic workflow; no real data or official scores were used.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
