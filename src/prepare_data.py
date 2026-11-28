"""Clean the original Shopee JSONL and create a reproducible 80/20 split."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from sklearn.model_selection import train_test_split

from .modeling import FOLDS, LABELS, SEED, text_key, write_csv, write_json

COLUMNS = ("review_id", "text", "label", "source", "rating")
REQUIRED = {"id", "review", "label", "rating"}
TEST_SIZE = 0.2


def valid_rating(value):
    return value if type(value) is int and 1 <= value <= 5 else None


def load_source(path: Path):
    rows, invalid = [], Counter()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for line, raw in enumerate(stream, start=1):
            digest.update(raw)
            try:
                item = json.loads(raw.decode("utf-8-sig" if line == 1 else "utf-8"))
            except (UnicodeError, ValueError) as error:
                raise ValueError(f"JSONL không hợp lệ ở dòng {line}") from error
            if not isinstance(item, dict) or not REQUIRED <= item.keys():
                raise ValueError(f"Thiếu cột bắt buộc hoặc sai schema ở dòng {line}")
            review_id, text, label = item["id"], item["review"], item["label"]
            if not isinstance(review_id, str) or not review_id.strip():
                invalid["invalid_id"] += 1
            elif not isinstance(text, str) or not text.strip():
                invalid["invalid_text"] += 1
            elif not isinstance(label, str) or label.strip().casefold() not in LABELS:
                invalid["invalid_label"] += 1
            else:
                rows.append({"review_id": review_id.strip(), "text": text.strip(),
                             "label": label.strip().casefold(), "source": "shopee_vn",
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


def prepare(source: Path, output: Path) -> dict:
    names = ("train.csv", "test.csv", "cleaning_log.csv", "split_manifest.json")
    if any((output / name).exists() for name in names):
        raise ValueError("Đã có kết quả trong thư mục đích; chọn --output-dir mới để giữ nguyên split cũ")
    rows, invalid, input_hash = load_source(source)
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
        "splits": {
            name: {"rows": sum(counts[name].values()), "labels": dict(counts[name]),
                   "sha256": hashlib.sha256((output / f"{name}.csv").read_bytes()).hexdigest()}
            for name in counts
        },
    }
    write_json(output / "split_manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/shopee_authorized_labeled.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    try:
        manifest = prepare(args.input, args.output_dir)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Không chuẩn bị được dữ liệu: {error}\n")
    sizes = manifest["splits"]
    print(f"Giữ {manifest['clean_rows']}/{manifest['input_rows']} dòng: "
          f"train={sizes['train']['rows']}, test={sizes['test']['rows']}.")


if __name__ == "__main__":
    main()
