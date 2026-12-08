import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reviewscope.dataset.validate_dataset import find_overlap, read_split
from reviewscope.dataset.label_reviews import DATASET, SUMMARY
from reviewscope.dataset.prepare_data import prepare


class PrepareDataTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "reviews.jsonl"

    def write_source(self, rows):
        self.source.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")

    def test_cleans_stratifies_and_reproduces_bytes(self):
        rows = [{"id": str(i), "review": f"Bình luận {i}", "rating": 3,
                 "label": "negative" if i < 15 else "positive"} for i in range(25)]
        rows[0]["rating"] = 9
        rows.extend([
            {**rows[0], "id": "duplicate", "review": "  BÌNH  LUẬN 0 "},
            {**rows[1], "label": "positive"},
            {**rows[2], "id": "conflict", "review": "BÌNH LUẬN 2", "label": "positive"},
            {**rows[3], "id": "blank", "review": " "},
            {**rows[3], "id": "invalid", "label": "neutral"},
        ])
        self.write_source(rows)
        output = self.root / "one"
        manifest = prepare(self.source, output)
        self.assertEqual(manifest, prepare(self.source, self.root / "two"))
        self.assertEqual(manifest["input_rows"], 30)
        self.assertEqual(manifest["clean_rows"], 23)
        self.assertEqual(manifest["rating_missing_or_invalid_retained"], 1)
        train = read_split(output / "train.csv", min_per_label=5)
        test = read_split(output / "test.csv", min_per_label=1)
        self.assertFalse(train.issues or test.issues or find_overlap(train, test))
        with (output / "cleaning_log.csv").open(encoding="utf-8", newline="") as stream:
            log = {row["step"]: int(row["removed"]) for row in csv.DictReader(stream)}
        self.assertEqual(log, {"invalid_id": 0, "invalid_text": 1, "invalid_label": 1,
                               "label_conflict": 4, "duplicate": 1})
        with self.assertRaisesRegex(ValueError, "split cũ"):
            prepare(self.source, output)

    def test_authorized_split_binds_exact_annotation_summary(self):
        self.source = self.root / DATASET
        self.write_source([{"id": f"R{i}", "review": f"Bình luận {i}", "rating": 3,
                            "label": "positive" if i % 2 else "negative"} for i in range(20)])
        output = self.root / "output"
        with self.assertRaises(FileNotFoundError):
            prepare(self.source, output)
        path = self.source.with_name(SUMMARY)
        summary = {"input_sha256": "a" * 64, "labeled_sha256": "b" * 64,
                   "binary_rows": 20, "final_label_counts": {"negative": 10, "positive": 10}}
        path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "không khớp"):
            prepare(self.source, output)
        self.assertFalse(output.exists())
        summary["labeled_sha256"] = hashlib.sha256(self.source.read_bytes()).hexdigest()
        summary["final_label_counts"]["positive"] = 11
        path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Số dòng hoặc số nhãn"):
            prepare(self.source, output)
        self.assertFalse(output.exists())
        summary["final_label_counts"]["positive"] = 10
        path.write_text(json.dumps(summary), encoding="utf-8")
        result = prepare(self.source, output)
        self.assertEqual(result["annotation"]["summary_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(result["annotation"]["raw_input_sha256"], summary["input_sha256"])

    def test_source_filter_reproduces_subset_split_and_hash(self):
        def make(i, origin):
            return {"id": f"{origin}:{i}", "review": f"{origin} bình luận {i}", "rating": 3,
                    "label": "positive" if i % 2 else "negative", "source": origin}
        base = [make(i, "kaggle_dduongdev_v1") for i in range(20)]
        extra = [make(i, "kaggle_khuongxuandinh_v1") for i in range(10)]
        self.source = self.root / "shopee_training.jsonl"
        self.write_source(base)
        subset_hash = hashlib.sha256(self.source.read_bytes()).hexdigest()
        only_base = prepare(self.source, self.root / "base")
        self.write_source(base + extra)
        filtered = prepare(self.source, self.root / "filtered", sources=["kaggle_dduongdev_v1"])
        self.assertEqual(filtered["input_sha256"], subset_hash)
        self.assertEqual(filtered["splits"], only_base["splits"])
        self.assertEqual(filtered["source_filter"], ["kaggle_dduongdev_v1"])
        self.assertEqual(filtered["file_sha256"], hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.assertEqual(prepare(self.source, self.root / "all")["clean_rows"], 30)
        with self.assertRaisesRegex(ValueError, "Nguồn không hợp lệ"):
            prepare(self.source, self.root / "bad", sources=["unknown"])

    def test_cli_handles_redirected_legacy_console(self):
        self.write_source([{"id": str(i), "review": f"Review {i}", "rating": 3,
                            "label": "positive" if i % 2 else "negative"} for i in range(20)])
        output = self.root / "cli"
        command = [sys.executable, "-m", "reviewscope.dataset.prepare_data", "--input", str(self.source),
                   "--output-dir", str(output)]
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
        result = subprocess.run(command, capture_output=True, env=env, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        self.assertIn("Gi\u1eef 20/20 d\u00f2ng", result.stdout.decode("utf-8"))
        result = subprocess.run(command, capture_output=True, env=env, timeout=30)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Kh\u00f4ng chu\u1ea9n b\u1ecb", result.stderr.decode("utf-8"))

    def test_bad_jsonl_reports_only_line_number_and_writes_nothing(self):
        output = self.root / "out"
        self.source.write_text("not JSON: do not display this content\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hợp lệ ở dòng 1$"):
            prepare(self.source, output)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
