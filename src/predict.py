"""Load the team's local pipeline and validate single or CSV review inputs."""

import csv
import hashlib
import io
import json
from dataclasses import dataclass
from pathlib import Path

import joblib

LABELS = ("negative", "positive")
MAX_CHARS = 5_000
MAX_CSV_BYTES = 2_000_000
MAX_ROWS = 2_000


@dataclass
class Predictor:
    pipeline: object
    metadata: dict

    def predict(self, texts: list[str]) -> list[str]:
        for text in texts:
            problem = input_error(text)
            if problem:
                raise ValueError(problem)
        if not texts:
            return []
        labels = list(self.pipeline.predict(texts))
        if len(labels) != len(texts) or any(label not in LABELS for label in labels):
            raise ValueError("Pipeline trả về kết quả không đúng hợp đồng hai nhãn.")
        return labels


def load_predictor(directory: Path) -> Predictor:
    """Only use this with local artifacts produced by the team's training command."""
    metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
    if (not isinstance(metadata, dict) or metadata.get("labels") != list(LABELS)
            or metadata.get("input_column") != "text"):
        raise ValueError("Metadata không khớp đầu vào text và thứ tự hai nhãn.")
    payload = (directory / "sentiment_pipeline.joblib").read_bytes()
    if hashlib.sha256(payload).hexdigest() != metadata.get("pipeline_sha256"):
        raise ValueError("Pipeline không khớp SHA-256 trong metadata.")
    pipeline = joblib.load(io.BytesIO(payload))
    if not callable(getattr(pipeline, "predict", None)):
        raise ValueError("Pipeline không có hàm dự đoán.")
    return Predictor(pipeline, metadata)


def input_error(text: str) -> str:
    if not text.strip():
        return "Cần nhập nội dung review."
    if len(text) > MAX_CHARS:
        return "Review vượt giới hạn 5.000 ký tự."
    return ""


def read_reviews(data: bytes) -> list[dict[str, str]]:
    if not data:
        raise ValueError("Tệp CSV rỗng.")
    if len(data) > MAX_CSV_BYTES:
        raise ValueError("Tệp CSV vượt giới hạn 2 MB.")
    try:
        source = data.decode("utf-8-sig")
    except UnicodeError as error:
        raise ValueError("Tệp CSV phải dùng UTF-8 hoặc UTF-8 BOM.") from error

    # The input is already bounded to 2 MB. Parse long fields so they can be reported per row.
    csv.field_size_limit(max(csv.field_size_limit(), MAX_CSV_BYTES))
    reader = csv.reader(io.StringIO(source, newline=""), strict=True)
    try:
        header = next(reader, [])
        if not header or not any(h.strip() for h in header):
            raise ValueError("Tệp CSV rỗng hoặc không có dòng tiêu đề.")
        if "text" not in header or len(header) != len(set(header)):
            raise ValueError("CSV phải có cột text và không được trùng tên cột.")
        positions = {name: header.index(name) for name in ("review_id", "text") if name in header}
        reviews = []
        for row in reader:
            if len(reviews) == MAX_ROWS:
                raise ValueError("Tệp CSV vượt giới hạn 2.000 hàng.")
            if not row:
                row = [""] * len(header)
            if len(row) != len(header):
                raise ValueError(f"Sai số trường gần dòng {reader.line_num} của CSV.")
            reviews.append({name: row[index] for name, index in positions.items()})
    except csv.Error as error:
        raise ValueError(f"Cấu trúc CSV không hợp lệ gần dòng {reader.line_num}.") from error
    if not reviews:
        raise ValueError("Tệp CSV chưa có hàng dữ liệu.")
    return reviews


def classify_reviews(predictor: Predictor, reviews: list[dict[str, str]]) -> list[dict[str, str]]:
    errors = [input_error(review["text"]) for review in reviews]
    predicted = iter(predictor.predict([review["text"] for review, error in zip(reviews, errors) if not error]))
    return [{**review, "predicted_label": "" if error else next(predicted),
             "status": "error" if error else "ok", "error_reason": error}
            for review, error in zip(reviews, errors)]


def export_reviews(rows: list[dict[str, str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        safe = dict(row)
        for name in ("text", "review_id"):
            if safe.get(name, "").lstrip().startswith(("=", "+", "-", "@")):
                safe[name] = "'" + safe[name]  # Keep the field literal in spreadsheets.
        writer.writerow(safe)
    return stream.getvalue().encode("utf-8-sig")
