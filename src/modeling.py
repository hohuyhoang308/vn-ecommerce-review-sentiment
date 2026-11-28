"""Shared data contract and sklearn pipeline for training and prediction."""

import csv
import hashlib
import io
import json
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

LABELS = ("negative", "positive")
SEED = 42
FOLDS = 5
MODEL_NAMES = {
    "B0": "Dummy (most frequent)",
    "B1": "TF-IDF + Logistic Regression",
    "M1": "TF-IDF + LinearSVC",
    "M2": "TF-IDF + ComplementNB",
}


def normalize_text(text: str) -> str:
    """Standardize encoding, case, and spacing without dropping Vietnamese marks."""
    return " ".join(unicodedata.normalize("NFC", text.lower()).split())


def text_key(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


@dataclass
class Split:
    ids: list[str]
    texts: list[str]
    labels: list[str]
    sha256: str
    source_counts: Counter[str] = field(default_factory=Counter)


def read_split(path: Path, min_per_label: int = 1) -> Split:
    """Read a locked split, rejecting malformed rows or exact normalized duplicates."""
    content = path.read_bytes()
    split = Split([], [], [], hashlib.sha256(content).hexdigest())
    seen_ids, seen_texts = set(), set()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
    columns = reader.fieldnames or []
    if len(columns) != len(set(columns)) or not {"review_id", "text", "label"} <= set(columns):
        raise ValueError(f"{path.name}: expected unique columns including review_id, text, label")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"{path.name}:{reader.line_num}: row width differs from header")
        review_id, text, label = row["review_id"].strip(), row["text"], row["label"]
        key = text_key(text)
        if not review_id or not key or label not in LABELS:
            raise ValueError(f"{path.name}:{reader.line_num}: missing ID/text or invalid label")
        if review_id in seen_ids or key in seen_texts:
            raise ValueError(f"{path.name}:{reader.line_num}: duplicate review_id or normalized text")
        seen_ids.add(review_id)
        seen_texts.add(key)
        split.ids.append(review_id)
        split.texts.append(text)
        split.labels.append(label)
        if "source" in row:
            split.source_counts[row["source"]] += 1
    counts = Counter(split.labels)
    if any(counts[label] < min_per_label for label in LABELS):
        raise ValueError(f"{path.name}: needs at least {min_per_label} review(s) per label")
    return split


def check_disjoint(train: Split, test: Split) -> None:
    if set(train.ids).intersection(test.ids):
        raise ValueError("Train/test overlap by review_id")
    if {text_key(text) for text in train.texts} & {text_key(text) for text in test.texts}:
        raise ValueError("Train/test overlap by normalized text")


def build_model(model_id: str, params: dict | None = None):
    if model_id == "B0":
        return DummyClassifier(strategy="most_frequent")
    estimators = {
        "B1": LogisticRegression(C=1, max_iter=2000, random_state=SEED),
        "M1": LinearSVC(random_state=SEED),
        "M2": ComplementNB(),
    }
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=normalize_text, lowercase=False, min_df=2)),
        ("model", estimators[model_id]),
    ])
    config = dict(params or {})
    if "tfidf__ngram_range" in config:
        config["tfidf__ngram_range"] = tuple(config["tfidf__ngram_range"])
    return pipeline.set_params(**config)


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
