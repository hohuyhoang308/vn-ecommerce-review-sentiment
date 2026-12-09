"""Build and extend the local Shopee training corpus without losing source labels."""

import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .label_reviews import SUMMARY
from .prepare_data import (
    COLLECTED_ORIGIN,
    MAIN_DATASET,
    PUBLIC_ORIGIN,
    PUBLIC_V2_ORIGIN,
    PUBLIC_V3_ORIGIN,
    annotation_reference,
    load_source,
)

PUBLIC_INPUT = Path("data/raw/shopee_public_reference/v1/shopee_reviews_dataset.jsonl")
PUBLIC_SHA256 = "9e9c1c19b68c9d758ad5b006ae65777f97fce0f6b8ed8bbd75fe368321c11270"
PREFIXES = {
    PUBLIC_ORIGIN: "kaggle:",
    PUBLIC_V2_ORIGIN: "khuongxuandinh:",
    PUBLIC_V3_ORIGIN: "nhtlongcs:",
    COLLECTED_ORIGIN: "collected:",
}


def serialize(rows, stream):
    for row in rows:
        record = {"id": row["review_id"], "review": row["text"], "label": row["label"],
                  "rating": row["rating"], "source": row["source"]}
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def namespace(rows, origin):
    return [{**row, "review_id": PREFIXES[origin] + row["review_id"]} for row in rows]


def validate_rows(rows, invalid, *, origin=None):
    if not rows or invalid:
        raise ValueError("Nguồn rỗng hoặc có review/nhãn không hợp lệ; không thay đổi corpus.")
    if origin is not None and any(row["source"] != origin for row in rows):
        raise ValueError("Nguồn từng review không khớp thao tác đang thực hiện.")
    if len({row["review_id"] for row in rows}) != len(rows):
        raise ValueError("Trùng ID review; không thay đổi corpus.")


def initialize(source: Path, output: Path) -> int:
    if output.exists():
        raise FileExistsError("Corpus đã tồn tại; không ghi đè. Dùng --collected ... --append để bổ sung.")
    rows, invalid, digest = load_source(source, default_source=PUBLIC_ORIGIN)
    if digest != PUBLIC_SHA256:
        raise ValueError("SHA-256 không khớp bộ Shopee công khai v1 của dduongdev.")
    validate_rows(rows, invalid, origin=PUBLIC_ORIGIN)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        serialize(namespace(rows, PUBLIC_ORIGIN), stream)
    return len(rows)


def _append_batch(source: Path, output: Path, *, origin: str, summary_path: Path | None = None,
                  require_summary: bool = True) -> int:
    if source.resolve() == output.resolve():
        raise ValueError("Tệp bổ sung phải khác tệp corpus chính.")
    current, invalid, digest = load_source(output, default_source=None)
    validate_rows(current, invalid)
    if (not any(row["source"] == PUBLIC_ORIGIN for row in current)
            or any(not row["review_id"].startswith(PREFIXES.get(row["source"], "\x00")) for row in current)):
        raise ValueError("Corpus chưa khởi tạo từ dữ liệu công khai hoặc nguồn/ID không đúng định dạng.")
    new, invalid, batch_hash = load_source(source, default_source=origin)
    validate_rows(new, invalid, origin=origin)
    if require_summary:
        annotation_reference(summary_path or source.with_name(SUMMARY), batch_hash, new, invalid)
    merged = current + namespace(new, origin)
    validate_rows(merged, {})

    pending = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=output.parent,
                                prefix=".shopee-training-", suffix=".tmp", delete=False) as stream:
            pending = Path(stream.name)
            serialize(merged, stream)
        _, _, latest_digest = load_source(output, default_source=None)
        if latest_digest != digest:
            raise ValueError("Corpus đã thay đổi trong lúc bổ sung; chạy lại sau khi lưu xong.")
        os.replace(pending, output)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return len(new)


def append_collected(source: Path, output: Path, *, summary_path: Path | None = None) -> int:
    return _append_batch(source, output, origin=COLLECTED_ORIGIN,
                         summary_path=summary_path, require_summary=True)


def append_public(source: Path, output: Path, *, origin: str = PUBLIC_V2_ORIGIN) -> int:
    if origin not in (PUBLIC_V2_ORIGIN, PUBLIC_V3_ORIGIN):
        raise ValueError("Nguồn công khai bổ sung chưa được khai báo hợp lệ.")
    return _append_batch(source, output, origin=origin, require_summary=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--public", type=Path, nargs="?", const=PUBLIC_INPUT,
                      help="Tạo mới từ JSONL công khai v1; mặc định đọc tệp đã tải trong data/raw/.")
    mode.add_argument("--public-extra", type=Path,
                      help="Bổ sung JSONL từ nguồn công khai thứ hai đã chuẩn hóa.")
    mode.add_argument("--collected", type=Path, help="Tệp JSONL tự thu đã hoàn tất gán nhãn.")
    parser.add_argument("--append", action="store_true", help="Bổ sung một lô vào corpus hiện có.")
    parser.add_argument("--origin", default=PUBLIC_V2_ORIGIN, help="Mã nguồn cho --public-extra.")
    parser.add_argument("--annotation-summary", type=Path, help="Mặc định dùng tệp tổng hợp cạnh lô tự thu.")
    parser.add_argument("--output", type=Path, default=MAIN_DATASET)
    args = parser.parse_args()
    if args.public is not None and (args.append or args.annotation_summary):
        parser.error("--append và --annotation-summary chỉ dùng với --collected/--public-extra.")
    if (args.collected is not None or args.public_extra is not None) and not args.append:
        parser.error("Thêm --append để xác nhận bổ sung vào corpus hiện có.")
    try:
        if args.public is not None:
            count = initialize(args.public, args.output)
            print(f"Đã tạo corpus chính với {count} review công khai.")
        elif args.public_extra is not None:
            count = append_public(args.public_extra, args.output, origin=args.origin)
            print(f"Đã bổ sung {count} review công khai ({args.origin}) vào corpus chính.")
        else:
            count = append_collected(args.collected, args.output, summary_path=args.annotation_summary)
            print(f"Đã bổ sung {count} review tự thu vào corpus chính.")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Không cập nhật được corpus: {error}\n")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
