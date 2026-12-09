"""Reproduce the expanded demo model and its held-out scores."""

import argparse
import csv
import hashlib
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, recall_score
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from reviewscope.dataset.prepare_data import MAIN_DATASET, prepare

from .modeling import LABELS, SEED, normalize_text, read_split, text_key, write_csv, write_json
from .predict import load_predictor


def contrast_examples():
    """Generate balanced training pairs; no text rules run during inference."""
    for subject, damage, frame in product(
        ("kiện hàng", "sản phẩm", "bưu phẩm", "hộp đựng"),
        ("móp", "móp méo", "bẹp", "rách", "nứt", "trầy xước", "vỡ", "xước"),
        ("Sau khi kiểm tra, {}.", "Nhận về thấy {}.", "Mở ra thì {}."),
    ):
        yield frame.format(f"{subject} bị {damage}"), "negative"
        yield frame.format(f"{subject} không bị {damage}"), "positive"


def build_model():
    options = dict(preprocessor=normalize_text, lowercase=False, sublinear_tf=True)
    return Pipeline([
        ("features", FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 3), min_df=2, **options)),
            ("character", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), min_df=3, **options)),
        ])),
        ("model", LinearSVC(C=2, random_state=SEED)),
    ])


def macro_f1(split, predictions):
    return f1_score(split.labels, predictions, labels=LABELS, average="macro")


def train(output):
    if output.exists():
        raise FileExistsError(f"Choose a new model directory: {output}")
    baseline = load_predictor(Path("artifacts"))
    with TemporaryDirectory() as folder:
        root = Path(folder)
        manifest = prepare(MAIN_DATASET, root / "expanded")
        prepare(MAIN_DATASET, root / "original", sources=["kaggle_dduongdev_v1"])
        train = read_split(root / "expanded/train.csv")
        with (root / "expanded/train.csv").open(encoding="utf-8", newline="") as stream:
            origins = {row["review_id"]: row["source"] for row in csv.DictReader(stream)}
        test = read_split(root / "expanded/test.csv")
        original = read_split(root / "original/test.csv")

    blocked_ids = set(test.ids) | set(original.ids)
    seen = {text_key(text) for text in test.texts + original.texts}
    sources = Counter()
    texts, labels, weights = [], [], []
    for review_id, text, label in zip(train.ids, train.texts, train.labels):
        key = text_key(text)
        if review_id not in blocked_ids and key not in seen:
            seen.add(key)
            sources[origins[review_id]] += 1
            texts.append(text)
            labels.append(label)
            weights.append(1)
    synthetic = Counter()
    for text, label in contrast_examples():
        key = text_key(text)
        if key not in seen:
            seen.add(key)
            synthetic[label] += 1
            texts.append(text)
            labels.append(label)
            weights.append(2)

    model = build_model().fit(texts, labels, model__sample_weight=weights)
    predicted = model.predict(test.texts)
    row = dict(model_id="M3", model_name="TF-IDF (từ và ký tự) + LinearSVC", selected=True,
               accuracy=accuracy_score(test.labels, predicted), f1_macro=macro_f1(test, predicted),
               recall_negative=recall_score(test.labels, predicted, pos_label="negative"))
    original_v1 = macro_f1(original, baseline.pipeline.predict(original.texts))
    original_demo = macro_f1(original, model.predict(original.texts))
    output.mkdir(parents=True)
    pipeline = output / "sentiment_pipeline.joblib"
    joblib.dump(model, pipeline, compress=3)
    write_csv(output / "test_metrics.csv", list(row), [row])
    columns = ["true_label", *LABELS]
    matrix = confusion_matrix(test.labels, predicted, labels=LABELS)
    write_csv(output / "confusion_matrix.csv", columns, [
        dict(zip(columns, (label, *counts))) for label, counts in zip(LABELS, matrix)
    ])
    write_json(output / "metadata.json", {
        "model_id": row["model_id"], "model_name": row["model_name"], "dataset": "shopee-vn-demo-v3",
        "labels": LABELS, "input_column": "text",
        "pipeline_sha256": hashlib.sha256(pipeline.read_bytes()).hexdigest(),
        "split_lock": {"train_source_counts": dict(sources)},
        "training": {"synthetic_labels": dict(synthetic), "synthetic_weight": 2,
                     "corpus_sha256": manifest["input_sha256"]},
        "evaluation": {"metrics": "test_metrics.csv", "confusion_matrix_csv": "confusion_matrix.csv",
                       "test_rows": len(test.ids), "test_sha256": test.sha256},
        "original_test": {"rows": len(original.ids), "sha256": original.sha256,
                          "v1_macro_f1": original_v1, "demo_macro_f1": original_demo},
    })
    print(f"Public train: {sum(sources.values())}, synthetic train: {sum(synthetic.values())}; "
          f"expanded test: {len(test.ids)} (Macro-F1 {row['f1_macro']:.5f}); "
          f"original test Macro-F1: {original_v1:.5f} -> {original_demo:.5f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    train(parser.parse_args().output_dir)
