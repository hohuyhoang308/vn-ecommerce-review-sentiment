"""Read-only quality gate for the processed train/test CSV files in docs/03."""

from __future__ import annotations

import argparse
import csv
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


REQUIRED_COLUMNS = ("review_id", "text", "label", "source", "rating")
LABELS = ("negative", "positive")
MIN_TRAIN_PER_LABEL = 5  # StratifiedKFold with five folds (docs/05).


def text_key(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


@dataclass
class Issue:
    count: int = 0
    examples: list[str] = field(default_factory=list)

    def add(self, location: str) -> None:
        self.count += 1
        if len(self.examples) < 5:
            self.examples.append(location)


Issues = dict[str, Issue]


def record(issues: Issues, kind: str, location: str) -> None:
    issues.setdefault(kind, Issue()).add(location)


@dataclass
class Split:
    rows: int = 0
    labels: Counter[str] = field(default_factory=Counter)
    ids: dict[str, int] = field(default_factory=dict)
    texts: dict[str, int] = field(default_factory=dict)
    issues: Issues = field(default_factory=dict)


def remember(
    value: str, line: int, field_name: str, seen: dict[str, int], issues: Issues
) -> None:
    if value in seen:
        record(issues, f"duplicate {field_name}", f"lines {seen[value]} and {line}")
    else:
        seen[value] = line


def read_split(path: Path, *, min_per_label: int) -> Split:
    result = Split()
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, [])
            if len(set(header)) != len(header):
                record(result.issues, "duplicate column names", "header")
            for column in REQUIRED_COLUMNS:
                if column not in header:
                    record(result.issues, f"missing required column: {column}", "header")
            if result.issues:
                return result

            indexes = [header.index(column) for column in REQUIRED_COLUMNS]
            while True:
                line = reader.line_num + 1
                row = next(reader, None)
                if row is None:
                    break
                if not row:  # Ignore blank physical lines, not records with empty fields.
                    continue
                result.rows += 1
                location = f"line {line}"
                if len(row) != len(header):
                    record(result.issues, "wrong number of fields", location)
                    continue
                review_id, text, label, source, _rating = (row[i] for i in indexes)
                review_id = review_id.strip()
                key = text_key(text)
                if not review_id:
                    record(result.issues, "missing review_id", location)
                else:
                    remember(review_id, line, "review_id", result.ids, result.issues)
                if not key:
                    record(result.issues, "missing text", location)
                else:
                    remember(key, line, "normalized text", result.texts, result.issues)
                if label in LABELS:
                    result.labels[label] += 1
                else:
                    record(result.issues, "label must be exactly negative or positive", location)
                if not source.strip():
                    record(result.issues, "missing source", location)
    except OSError as exc:
        record(result.issues, "cannot open or read CSV", exc.strerror or type(exc).__name__)
        return result
    except UnicodeError:
        record(result.issues, "CSV is not valid UTF-8", "file")
        return result
    except csv.Error:
        record(result.issues, "malformed CSV", f"near line {reader.line_num}")
        return result

    for label in LABELS:
        count = result.labels[label]
        if count < min_per_label:
            record(result.issues, f"too few {label} rows", f"found {count}, need {min_per_label}")
    return result


def find_overlap(train: Split, test: Split) -> Issues:
    issues: Issues = {}
    for name, left, right in (
        ("review_id", train.ids, test.ids),
        ("normalized text", train.texts, test.texts),
    ):
        for value, line in left.items():
            if value in right:
                record(issues, f"overlapping {name}", f"train line {line}, test line {right[value]}")
    return issues


def print_issues(scope: str, issues: Issues) -> None:
    for kind, issue in issues.items():
        print(f"ERROR [{scope}] {kind}: {issue.count} ({'; '.join(issue.examples)})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check processed sentiment CSVs without modifying or printing review data."
    )
    parser.add_argument("--train", type=Path, default=Path("data/processed/train.csv"))
    parser.add_argument("--test", type=Path, default=Path("data/processed/test.csv"))
    args = parser.parse_args(argv)

    train = read_split(args.train, min_per_label=MIN_TRAIN_PER_LABEL)
    test = read_split(args.test, min_per_label=1)
    overlap = find_overlap(train, test)
    for scope, split in (("train", train), ("test", test)):
        counts = ", ".join(f"{label}={split.labels[label]}" for label in LABELS)
        print(f"{scope}: {split.rows} rows ({counts})")
        print_issues(scope, split.issues)
    print_issues("train/test", overlap)
    failed = bool(train.issues or test.issues or overlap)
    print("FAIL: dataset did not pass validation." if failed else "PASS: dataset checks passed.")
    return int(failed)


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    raise SystemExit(main())
