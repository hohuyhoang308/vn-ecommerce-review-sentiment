"""Clean the original Shopee JSONL and create a reproducible 80/20 split."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from sklearn.model_selection import train_test_split

from .label_reviews import DATASET, SUMMARY
from reviewscope.ml.modeling import FOLDS, LABELS, SEED, text_key, write_csv, write_json

COLUMNS = ("review_id", "text", "label", "source", "rating")
REQUIRED = {"id", "review", "label", "rating"}
TEST_SIZE = 0.2
MAIN_DATASET = Path("data/raw/shopee_training.jsonl")
PUBLIC_ORIGIN = "kaggle_dduongdev_v1"
PUBLIC_V2_ORIGIN = "kaggle_khuongxuandinh_v1"
PUBLIC_V3_ORIGIN = "github_nhtlongcs_v1"
COLLECTED_ORIGIN = "shopee_vn_collected"
ORIGINS = {"shopee_vn", PUBLIC_ORIGIN, PUBLIC_V2_ORIGIN, PUBLIC_V3_ORIGIN, COLLECTED_ORIGIN}


def valid_rating(value):
    return value if type(value) is int and 1 <= value <= 5 else None


def load_source(path: Path, *, default_source: str | None = "shopee_vn", sources=None):
    """Read a JSONL corpus. With ``sources``, keep only those origins; the hash then covers kept lines."""
    rows, invalid = [], Counter()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for line, raw in enumerate(stream, start=1):
            try:
                item = json.loads(raw.decode("utf-8-sig" if line == 1 else "utf-8"))
            except (UnicodeError, ValueError) as error:
                raise ValueError(f"JSONL không hợp lệ ở dòng {line}") from error
            if not isinstance(item, dict) or not REQUIRED <= item.keys():
                raise ValueError(f"Thiếu cột bắt buộc hoặc sai schema ở dòng {line}")
            origin = item.get("source", default_source)
            if not isinstance(origin, str) or origin not in ORIGINS:
                raise ValueError(f"Nguồn review không hợp lệ ở dòng {line}.")
            if sources is not None and origin not in sources:
                continue
            digest.update(raw)
            review_id, text, label = item["id"], item["review"], item["label"]
            if not isinstance(review_id, str) or not review_id.strip():
                invalid["invalid_id"] += 1
            elif not isinstance(text, str) or not text.strip():
                invalid["invalid_text"] += 1
            elif not isinstance(label, str) or label.strip().casefold() not in LABELS:
                invalid["invalid_label"] += 1
            else:
                rows.append({"review_id": review_id.strip(), "text": text.strip(),
                             "label": label.strip().casefold(), "source": origin,
                             "rating": valid_rating(item["rating"])})
    return rows, invalid, digest.hexdigest()


def deduplicate(rows):
    ids, texts = defaultdict(set), defaultdict(set)
    keys = [text_key(row["text"]) for row in rows]
    for row, key in zip(rows, keys, strict=True):
        ids[row["review_id"]].add(row["label"])
        texts[key].add(row["label"])
    kept, seen_ids, seen_texts = [], set(), set()
    removed = Counter()
    for row, key in zip(rows, keys, strict=True):
        review_id = row["review_id"]
        if len(ids[review_id]) > 1 or len(texts[key]) > 1:
            removed["label_conflict"] += 1
        elif review_id in seen_ids or key in seen_texts:
            removed["duplicate"] += 1
        else:
            kept.append(row)
            seen_ids.add(review_id)
            seen_texts.add(key)
    return kept, removed


def annotation_reference(path: Path, input_hash: str, rows: list[dict], invalid: Counter) -> dict:
    payload = path.read_bytes()
    summary = json.loads(payload.decode("utf-8-sig"))
    if not isinstance(summary, dict) or summary.get("labeled_sha256") != input_hash:
        raise ValueError("Hash tệp đã gán nhãn không khớp annotation_summary.json.")
    raw_hash = summary.get("input_sha256")
    if not isinstance(raw_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", raw_hash):
        raise ValueError("Thiếu hash tệp đầu vào trong annotation_summary.json.")
    counts = Counter(row["label"] for row in rows)
    declared = summary.get("final_label_counts")
    if (invalid or summary.get("binary_rows") != len(rows) or not isinstance(declared, dict)
            or any(declared.get(label) != counts[label] for label in LABELS)):
        raise ValueError("Số dòng hoặc số nhãn không khớp annotation_summary.json.")
    return {"summary_file": path.name, "summary_sha256": hashlib.sha256(payload).hexdigest(),
            "raw_input_sha256": raw_hash}


def prepare(source: Path, output: Path, *, annotation_summary: Path | None = None,
            sources=None) -> dict:
    names = ("train.csv", "test.csv", "cleaning_log.csv", "split_manifest.json")
    if any((output / name).exists() for name in names):
        raise ValueError("Đã có kết quả trong thư mục đích; chọn --output-dir mới để giữ nguyên split cũ")
    summary_path = annotation_summary
    if summary_path is None and source.name == DATASET:
        summary_path = source.with_name(SUMMARY)
    default_source = None if source.name == MAIN_DATASET.name else COLLECTED_ORIGIN if summary_path else "shopee_vn"
    if sources is not None:
        sources = sorted(set(sources))
        unknown = set(sources) - ORIGINS
        if unknown or not sources:
            raise ValueError(f"Nguồn không hợp lệ: {', '.join(sorted(unknown)) or 'rỗng'}")
    rows, invalid, input_hash = load_source(source, default_source=default_source, sources=sources)
    annotation = annotation_reference(summary_path, input_hash, rows, invalid) if summary_path else None
    clean, duplicates = deduplicate(rows)
    if set(row["label"] for row in clean) != set(LABELS):
        raise ValueError("Dữ liệu sau làm sạch phải có đủ hai nhãn")
    train, test = train_test_split(clean, test_size=TEST_SIZE, random_state=SEED,
                                   stratify=[row["label"] for row in clean])
    counts = {name: Counter(row["label"] for row in split)
              for name, split in (("train", train), ("test", test))}
    if any(counts["train"][label] < FOLDS or counts["test"][label] == 0 for label in LABELS):
        raise ValueError(f"Cần tối thiểu {FOLDS} mẫu mỗi lớp ở train và cả hai lớp ở test")

    before = len(rows) + sum(invalid.values())
    log, remaining = [], before
    for step, removed, reason in (
        ("invalid_id", invalid["invalid_id"], "ID thiếu, rỗng hoặc không phải chuỗi"),
        ("invalid_text", invalid["invalid_text"], "Review thiếu, rỗng hoặc không phải chuỗi"),
        ("invalid_label", invalid["invalid_label"], "Nhãn ngoài hai giá trị sau chuẩn hóa"),
        ("label_conflict", duplicates["label_conflict"], "Cùng ID hoặc khóa text nhưng khác nhãn"),
        ("duplicate", duplicates["duplicate"], "Giữ lần xuất hiện hợp lệ đầu tiên theo thứ tự nguồn"),
    ):
        log.append({"step": step, "before": remaining, "removed": removed,
                    "after": remaining - removed, "reason": reason})
        remaining -= removed
    output.mkdir(parents=True, exist_ok=True)
    for name, data in (("train", train), ("test", test)):
        write_csv(output / f"{name}.csv", list(COLUMNS), data)
    write_csv(output / "cleaning_log.csv", list(log[0]), log)
    manifest = {
        "input_file": source.name, "input_sha256": input_hash, "source": "shopee_vn",
        "seed": SEED, "test_size": TEST_SIZE, "input_rows": before, "clean_rows": len(clean),
        "rating_missing_or_invalid_retained": sum(row["rating"] is None for row in clean),
        "duplicate_key": "NFC + casefold + collapsed whitespace; exact only",
        "source_counts": dict(Counter(row["source"] for row in clean)),
        "splits": {
            name: {"rows": len(data), "labels": dict(counts[name]),
                   "source_counts": dict(Counter(row["source"] for row in data)),
                   "sha256": hashlib.sha256((output / f"{name}.csv").read_bytes()).hexdigest()}
            for name, data in (("train", train), ("test", test))
        },
    }
    if sources is not None:
        manifest["source_filter"] = sources
        manifest["file_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    if annotation is not None:
        manifest["annotation"] = annotation
    write_json(output / "split_manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=MAIN_DATASET)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--annotation-summary", type=Path,
                        help="Đối chiếu SHA-256 và số nhãn; tự dùng tệp cạnh nguồn shopee_authorized_labeled.jsonl.")
    parser.add_argument("--sources", nargs="+", choices=sorted(ORIGINS), metavar="SOURCE",
                        help="Chỉ giữ các nguồn này, ví dụ kaggle_dduongdev_v1 để tái tạo bộ v1.")
    args = parser.parse_args()
    try:
        manifest = prepare(args.input, args.output_dir, annotation_summary=args.annotation_summary,
                           sources=args.sources)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Không chuẩn bị được dữ liệu: {error}\n")
    sizes = manifest["splits"]
    print(f"Giữ {manifest['clean_rows']}/{manifest['input_rows']} dòng: "
          f"train={sizes['train']['rows']}, test={sizes['test']['rows']}.")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
