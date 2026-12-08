import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from reviewscope.dataset.validate_dataset import REQUIRED_COLUMNS, main


class DatasetValidationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.train = Path(directory.name) / "train.csv"
        self.test = Path(directory.name) / "test.csv"
        self.train_rows = [
            (f"{i:03}", f"Văn bản huấn luyện {i}", label, "shopee_vn", "")
            for i, label in enumerate(["negative", "positive"] * 5)
        ]
        self.test_rows = [
            ("100", "Hàng vỡ,\nkhông dùng được", "negative", "shopee_vn", ""),
            ("101", "👍", "positive", "shopee_vn", "5"),
        ]

    def write(self, path, rows, *, header=REQUIRED_COLUMNS):
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)

    def audit(self):
        with redirect_stdout(io.StringIO()) as output:
            status = main(["--train", str(self.train), "--test", str(self.test)])
        return status, output.getvalue()

    def test_accepts_bom_blank_rating_quoted_multiline_and_emoji(self):
        self.write(self.train, self.train_rows)
        self.write(self.test, self.test_rows)
        status, output = self.audit()
        self.assertEqual(status, 0, output)
        self.assertIn("train: 10 rows (negative=5, positive=5)", output)
        self.assertIn("test: 2 rows (negative=1, positive=1)", output)
        self.assertNotIn("không dùng được", output)

    def test_accepts_unaccented_nan_as_literal_review_text(self):
        self.write(self.train, self.train_rows)
        self.write(self.test, self.test_rows + [("102", "nan", "negative", "shopee_vn", "")])
        status, output = self.audit()
        self.assertEqual(status, 0, output)

    def test_detects_cross_split_id_and_text_leakage_after_normalization(self):
        self.write(self.train, self.train_rows)
        self.write(
            self.test,
            self.test_rows
            + [(" 000 ", " VA\u0306N\tBẢN  HUẤN LUYỆN 0 ", "negative", "shopee_vn", "1")],
        )
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [train/test] overlapping review_id: 1", output)
        self.assertIn("ERROR [train/test] overlapping normalized text: 1", output)
        self.assertIn("train line 2, test line 5", output)
        self.assertNotIn("000", output)
        self.assertNotIn("LUYỆN", output)

    def test_rejects_duplicates_within_a_split_even_with_conflicting_label(self):
        self.write(self.train, self.train_rows)
        self.write(
            self.test,
            self.test_rows + [("101", "👍", "negative", "shopee_vn", "1")],
        )
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [test] duplicate review_id: 1", output)
        self.assertIn("ERROR [test] duplicate normalized text: 1", output)

    def test_rejects_missing_values_bad_labels_and_ragged_records(self):
        self.write(self.train, self.train_rows)
        self.write(
            self.test,
            self.test_rows + [("", "  ", "neutral", "", "3"), ("short", "row")],
        )
        status, output = self.audit()
        self.assertEqual(status, 1)
        for issue in (
            "missing review_id",
            "missing text",
            "missing source",
            "label must be exactly negative or positive",
            "wrong number of fields",
        ):
            with self.subTest(issue=issue):
                self.assertIn(f"ERROR [test] {issue}: 1", output)
        self.assertNotIn("neutral", output)

    def test_rejects_missing_and_duplicate_headers(self):
        self.write(self.train, self.train_rows)
        self.write(self.test, [], header=("review_id", "text", "label", "label"))
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [test] duplicate column names", output)
        self.assertIn("ERROR [test] missing required column: source", output)
        self.assertIn("ERROR [test] missing required column: rating", output)

    def test_requires_enough_train_examples_for_cv_and_both_test_classes(self):
        self.write(self.train, self.train_rows[:-1])
        self.write(self.test, self.test_rows[:1])
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [train] too few positive rows: 1 (found 4, need 5)", output)
        self.assertIn("ERROR [test] too few positive rows: 1 (found 0, need 1)", output)

    def test_reports_missing_and_non_utf8_inputs_without_traceback(self):
        self.test.write_bytes(b"\xff\xff")
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [train] cannot open or read CSV", output)
        self.assertIn("ERROR [test] CSV is not valid UTF-8", output)

    def test_reports_unclosed_quoted_field(self):
        self.write(self.train, self.train_rows)
        self.test.write_text(
            ','.join(REQUIRED_COLUMNS) + '\n100,"broken\n', encoding="utf-8"
        )
        status, output = self.audit()
        self.assertEqual(status, 1)
        self.assertIn("ERROR [test] malformed CSV", output)


if __name__ == "__main__":
    unittest.main()
