import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from reviewscope.dataset.label_reviews import (
    ADJUDICATION,
    DATASET,
    SHEETS,
    AdjudicationRequired,
    agreement,
    combine_labels,
    export_sheets,
    read_source,
)


class LabelReviewsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.source = root / "input.jsonl"
        self.sheets = root / "annotation"
        self.output = root / "labeled"
        self.rows = [
            {"id": "A1", "review": "Gói hàng đẹp,\nrất hài lòng", "rating": 1, "username": "not-exported"},
            {"id": "A2", "review": "=ghi chú lỗi", "rating": 5},
            {"id": "A3", "review": "Mình chưa dùng", "rating": None},
            {"id": "A4", "review": "Pin ổn nhưng đóng gói tệ", "rating": 3},
        ]
        self.write_source()

    def write_source(self):
        self.source.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.rows),
                               encoding="utf-8")

    def fill(self, name, labels):
        path = self.sheets / name
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            rows = list(reader)
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            for row in rows:
                writer.writerow({**row, "label": labels[row["id"]]})
        return columns, rows

    def test_independent_sheets_and_adjudication_ignore_stars(self):
        self.assertEqual(export_sheets(self.source, self.sheets), 4)
        columns, rows = self.fill(SHEETS[0], {"A1": "positive", "A2": "negative", "A3": "neutral", "A4": "negative"})
        self.assertEqual(columns, ["id", "review", "label"])
        self.assertIn("\n", rows[0]["review"])
        self.assertEqual(rows[1]["review"], "'=ghi chú lỗi")
        self.fill(SHEETS[1], {"A1": "positive", "A2": "negative", "A3": "neutral", "A4": "positive"})
        with self.assertRaises(AdjudicationRequired):
            combine_labels(self.source, self.sheets, self.output)
        self.assertFalse(self.output.exists())
        self.fill(ADJUDICATION, {"A4": "unclear"})
        summary = combine_labels(self.source, self.sheets, self.output)
        self.assertEqual(summary["annotator_agreement"]["rate"], 0.75)
        self.assertEqual(summary["adjudicated_rows"], 1)
        self.assertEqual((summary["binary_rows"], summary["excluded_rows"]), (2, 2))
        labeled = (self.output / DATASET).read_bytes()
        self.assertEqual(summary["labeled_sha256"], hashlib.sha256(labeled).hexdigest())
        dataset = [json.loads(line) for line in labeled.splitlines()]
        self.assertEqual([(row["label"], row["rating"]) for row in dataset], [("positive", 1), ("negative", 5)])
        self.assertEqual(set(dataset[0]), {"id", "review", "rating", "label"})
        self.assertEqual(dataset[1]["review"], "=ghi chú lỗi")
        with self.assertRaisesRegex(ValueError, "Đã có kết quả"):
            combine_labels(self.source, self.sheets, self.output)

    def test_detects_changed_raw_file_and_protects_sheets(self):
        export_sheets(self.source, self.sheets)
        with self.assertRaisesRegex(ValueError, "không ghi đè"):
            export_sheets(self.source, self.sheets)
        self.rows[0]["review"] = "Nội dung đã sửa"
        self.write_source()
        with self.assertRaisesRegex(ValueError, "nguồn đã thay đổi"):
            combine_labels(self.source, self.sheets, self.output)

    def test_blank_label_rejected(self):
        export_sheets(self.source, self.sheets)
        with self.assertRaisesRegex(ValueError, "chưa có nhãn hợp lệ"):
            combine_labels(self.source, self.sheets, self.output)
        self.assertFalse(self.output.exists())

    def test_csv_input_accepts_empty_rating_and_quoted_multiline(self):
        source = self.source.with_suffix(".csv")
        source.write_text('id,review,rating\nR1,"Tốt,\nđóng gói đẹp",5\nR2,Hàng bị lỗi,\n', encoding="utf-8-sig", newline="\n")
        reviews, sha = read_source(source)
        self.assertEqual(reviews["R1"], {"id": "R1", "review": "Tốt,\nđóng gói đẹp", "rating": 5})
        self.assertIsNone(reviews["R2"]["rating"])
        self.assertEqual(sha, hashlib.sha256(source.read_bytes()).hexdigest())
        self.assertEqual(export_sheets(source, self.sheets), 2)

    def test_no_kappa_without_label_variation(self):
        self.assertIsNone(agreement({"A": "neutral"}, {"A": "neutral"})["cohen_kappa"])


if __name__ == "__main__":
    unittest.main()
