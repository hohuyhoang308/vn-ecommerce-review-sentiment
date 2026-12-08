"""Prepare two independent annotation sheets and reconcile authorized Shopee reviews."""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

BINARY = ("negative", "positive")
LABELS = (*BINARY, "neutral", "unclear")
SHEETS = ("annotator_a.csv", "annotator_b.csv")
SOURCE_MANIFEST = "annotation_source.json"
ADJUDICATION = "adjudication.csv"
DATASET = "shopee_authorized_labeled.jsonl"
SUMMARY = "annotation_summary.json"
ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")


class AdjudicationRequired(ValueError):
    """Two annotators disagree; the human adjudicator needs to complete the sheet."""


def raw_rows(contents: str, *, csv_input: bool):
    stream = io.StringIO(contents, newline="")
    if csv_input:
        reader = csv.DictReader(stream, strict=True)
        columns = reader.fieldnames or []
        if not {"id", "review", "rating"} <= set(columns) or len(columns) != len(set(columns)):
            raise ValueError("CSV cần cột id, review, rating và không có tên cột trùng.")
        for item in reader:
            line = reader.line_num
            if None in item or None in item.values():
                raise ValueError(f"CSV sai số cột gần dòng {line}.")
            rating = item["rating"].strip()
            item["rating"] = int(rating) if rating in ("1", "2", "3", "4", "5") else rating or None
            yield line, item
    else:
        for line, record in enumerate(stream, start=1):
            try:
                item = json.loads(record)
            except ValueError as error:
                raise ValueError(f"JSONL không hợp lệ ở dòng {line}.") from error
            if not isinstance(item, dict) or not {"id", "review", "rating"} <= item.keys():
                raise ValueError(f"Cần id, review, rating ở dòng {line}.")
            yield line, item


def read_source(path: Path):
    """Use an already de-identified, authorized export, never a remote URL."""
    if path.suffix.lower() not in {".csv", ".jsonl"}:
        raise ValueError("Nguồn đã khử nhận diện phải là CSV hoặc JSONL UTF-8.")
    payload = path.read_bytes()
    try:
        contents = payload.decode("utf-8-sig")
    except UnicodeError as error:
        raise ValueError("Nguồn phải dùng UTF-8 hoặc UTF-8 BOM.") from error
    reviews = {}
    for number, item in raw_rows(contents, csv_input=path.suffix.lower() == ".csv"):
        review_id, review, rating = (item[key] for key in ("id", "review", "rating"))
        if not isinstance(review_id, str) or not ID_PATTERN.fullmatch(review_id):
            raise ValueError(f"ID nội bộ không hợp lệ ở dòng {number}.")
        if review_id in reviews:
            raise ValueError(f"ID nội bộ bị trùng ở dòng {number}.")
        if not isinstance(review, str) or not review.strip():
            raise ValueError(f"Review phải là văn bản không rỗng ở dòng {number}.")
        if rating is not None and (type(rating) is not int or not 1 <= rating <= 5):
            raise ValueError(f"Rating phải là số nguyên 1–5 hoặc để trống ở dòng {number}.")
        reviews[review_id] = {"id": review_id, "review": review, "rating": rating}
    if not reviews:
        raise ValueError("Nguồn chưa có review để gán nhãn.")
    return reviews, hashlib.sha256(payload).hexdigest()

def write_json(path: Path, content: dict):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(content, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def spreadsheet_text(text: str) -> str:
    if text.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def write_sheet(path: Path, header, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def export_sheets(source: Path, directory: Path) -> int:
    reviews, source_hash = read_source(source)
    if any((directory / name).exists() for name in (*SHEETS, SOURCE_MANIFEST, ADJUDICATION)):
        raise ValueError("Đã có phiếu gán nhãn; chọn thư mục mới để không ghi đè.")
    directory.mkdir(parents=True, exist_ok=True)
    for name in SHEETS:
        write_sheet(directory / name, ("id", "review", "label"),
                    ((key, spreadsheet_text(row["review"]), "") for key, row in reviews.items()))
    write_json(directory / SOURCE_MANIFEST, {"input_sha256": source_hash, "rows": len(reviews)})
    return len(reviews)


def read_labels(path: Path, expected_ids: set[str]) -> dict[str, str]:
    labels = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if not {"id", "label"} <= set(header) or len(header) != len(set(header)):
            raise ValueError(f"{path.name}: cần cột id, label và không có tên trùng.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: sai số cột ở dòng {reader.line_num}.")
            review_id, label = row["id"], row["label"].strip().casefold()
            if review_id not in expected_ids or review_id in labels:
                raise ValueError(f"{path.name}: ID lạ hoặc trùng ở dòng {reader.line_num}.")
            if label not in LABELS:
                raise ValueError(f"{path.name}: chưa có nhãn hợp lệ ở dòng {reader.line_num}.")
            labels[review_id] = label
    if labels.keys() != expected_ids:
        raise ValueError(f"{path.name}: thiếu {len(expected_ids - labels.keys())} nhãn.")
    return labels


def agreement(first, second):
    count = len(first)
    matches = sum(first[key] == second[key] for key in first)
    counts_a, counts_b = Counter(first.values()), Counter(second.values())
    expected = sum(counts_a[label] * counts_b[label] for label in LABELS)
    denominator = count * count - expected
    kappa = (matches * count - expected) / denominator if denominator else None
    return {"matched": matches, "total": count, "rate": matches / count, "cohen_kappa": kappa}


def combine_labels(source: Path, directory: Path, output: Path) -> dict:
    dataset_path, summary_path = output / DATASET, output / SUMMARY
    if dataset_path.exists() or summary_path.exists():
        raise ValueError("Đã có kết quả gán nhãn; chọn thư mục đầu ra mới.")
    reviews, source_hash = read_source(source)
    manifest = json.loads((directory / SOURCE_MANIFEST).read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("input_sha256") != source_hash:
        raise ValueError("Tệp nguồn đã thay đổi kể từ lúc xuất phiếu; không ghép nhãn với bản khác.")
    first, second = (read_labels(directory / name, set(reviews)) for name in SHEETS)
    diff = [key for key in reviews if first[key] != second[key]]
    decisions = {}
    if diff:
        path = directory / ADJUDICATION
        if not path.exists():
            write_sheet(path, ("id", "review", "label_a", "label_b", "label"),
                        ((key, spreadsheet_text(reviews[key]["review"]), first[key], second[key], "")
                         for key in diff))
            raise AdjudicationRequired(f"Có {len(diff)} bất đồng. Người thứ ba điền cột label trong {ADJUDICATION}.")
        decisions = read_labels(path, set(diff))
    final = {key: decisions.get(key, first[key]) for key in reviews}
    counts = Counter(final.values())
    if not all(counts[label] for label in BINARY):
        raise ValueError("Sau phân xử cần có cả nhãn negative và positive; không ép nhãn để đủ lớp.")
    summary = {
        "input_sha256": source_hash,
        "annotator_agreement": agreement(first, second),
        "adjudicated_rows": len(diff),
        "final_label_counts": {label: counts[label] for label in LABELS},
        "binary_rows": sum(counts[label] for label in BINARY),
        "excluded_rows": counts["neutral"] + counts["unclear"],
    }
    output.mkdir(parents=True, exist_ok=True)
    with dataset_path.open("x", encoding="utf-8", newline="\n") as stream:
        for key, label in final.items():
            if label in BINARY:
                stream.write(json.dumps({**reviews[key], "label": label}, ensure_ascii=False) + "\n")
    summary["labeled_sha256"] = hashlib.sha256(dataset_path.read_bytes()).hexdigest()
    write_json(summary_path, summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/shopee_authorized_unlabeled.jsonl"),
                        help="Bản xuất đã được phép và khử nhận diện: CSV hoặc JSONL UTF-8.")
    parser.add_argument("--annotation-dir", type=Path, default=Path("data/raw/annotation"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("export", help="Tạo hai phiếu độc lập, không lộ số sao.")
    combine = sub.add_parser("combine", help="Tạo bảng phân xử hoặc xuất JSONL nhị phân đã duyệt.")
    combine.add_argument("--output-dir", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    try:
        if args.command == "export":
            size = export_sheets(args.input, args.annotation_dir)
            print(f"Đã tạo hai phiếu độc lập, mỗi phiếu có {size} review.")
        else:
            summary = combine_labels(args.input, args.annotation_dir, args.output_dir)
            print(f"Giữ {summary['binary_rows']} review nhị phân; loại {summary['excluded_rows']} trung tính/mơ hồ.")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Chưa hoàn tất gán nhãn: {error}\n")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
