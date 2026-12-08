import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewscope.dataset.build_dataset import append_collected, append_public, initialize
from reviewscope.dataset.label_reviews import DATASET, SUMMARY
from reviewscope.dataset.prepare_data import COLLECTED_ORIGIN, MAIN_DATASET, PUBLIC_ORIGIN, PUBLIC_V2_ORIGIN, prepare


class BuildDatasetTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.public = root / "public.jsonl"
        self.collected = root / DATASET
        self.output = root / MAIN_DATASET.name
        self.processed = root / "processed"
        self.summary = root / SUMMARY
        self.public_rows = [{"id": f"R{i}", "review": f"Mẫu công khai {i}", "rating": 3,
                             "label": "positive" if i % 2 else "negative"} for i in range(24)]
        self.write(self.public, self.public_rows)
        self.collected_rows = [
            {"id": "R0", "review": "Hàng hỏng từ lô tự thu", "rating": 1, "label": "negative"},
            {"id": "R1", "review": "Hàng dùng ổn từ lô tự thu", "rating": 5, "label": "positive"},
        ]
        self.write(self.collected, self.collected_rows)
        self.summary.write_text(json.dumps({
            "input_sha256": "a" * 64, "labeled_sha256": self.sha256(self.collected),
            "binary_rows": 2, "final_label_counts": {"negative": 1, "positive": 1},
        }), encoding="utf-8")

    @staticmethod
    def write(path, rows):
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")

    @staticmethod
    def sha256(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def initialize_fixture(self):
        with patch("reviewscope.dataset.build_dataset.PUBLIC_SHA256", self.sha256(self.public)):
            return initialize(self.public, self.output)

    def test_public_seed_and_collected_batch_share_one_corpus(self):
        self.assertEqual(self.initialize_fixture(), 24)
        self.assertEqual(append_collected(self.collected, self.output), 2)
        rows = [json.loads(line) for line in self.output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([row["source"] for row in rows], [PUBLIC_ORIGIN] * 24 + [COLLECTED_ORIGIN] * 2)
        self.assertEqual((rows[0]["id"], rows[-2]["id"]), ("kaggle:R0", "collected:R0"))
        result = prepare(self.output, self.processed)
        self.assertEqual(result["source_counts"], {PUBLIC_ORIGIN: 24, COLLECTED_ORIGIN: 2})
        for origin, count in result["source_counts"].items():
            self.assertEqual(sum(x["source_counts"].get(origin, 0) for x in result["splits"].values()), count)

    def test_rejects_modified_public_seed_and_does_not_overwrite_existing_corpus(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            initialize(self.public, self.output)
        self.assertFalse(self.output.exists())
        self.initialize_fixture()
        old = self.output.read_bytes()
        with self.assertRaises(FileExistsError):
            self.initialize_fixture()
        self.assertEqual(self.output.read_bytes(), old)

    def test_rejects_changed_annotation_or_duplicate_batch_without_writing(self):
        self.initialize_fixture()
        old = self.output.read_bytes()
        self.collected_rows[0]["review"] = "Changed after labeling"
        self.write(self.collected, self.collected_rows)
        with self.assertRaisesRegex(ValueError, "Hash"):
            append_collected(self.collected, self.output)
        self.assertEqual(self.output.read_bytes(), old)
        self.collected_rows[0]["review"] = "Hàng hỏng từ lô tự thu"
        self.write(self.collected, self.collected_rows)
        append_collected(self.collected, self.output)
        merged = self.output.read_bytes()
        with self.assertRaisesRegex(ValueError, "Trùng ID"):
            append_collected(self.collected, self.output)
        self.assertEqual(self.output.read_bytes(), merged)

    def test_public_extra_source_can_be_appended_without_summary(self):
        self.initialize_fixture()
        extra = self.output.with_name("extra_public.jsonl")
        extra_rows = [
            {"id": "row_1", "review": "Sản phẩm tốt lắm", "rating": 5, "label": "positive"},
            {"id": "row_2", "review": "Giao hàng chậm quá", "rating": 1, "label": "negative"},
        ]
        self.write(extra, extra_rows)
        self.assertEqual(append_public(extra, self.output, origin=PUBLIC_V2_ORIGIN), 2)
        rows = [json.loads(line) for line in self.output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[-2]["source"], PUBLIC_V2_ORIGIN)
        self.assertEqual(rows[-2]["id"], "khuongxuandinh:row_1")


if __name__ == "__main__":
    unittest.main()
