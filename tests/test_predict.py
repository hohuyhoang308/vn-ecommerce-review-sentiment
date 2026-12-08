import csv
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import joblib
from sklearn.dummy import DummyClassifier

from reviewscope.ml.predict import MAX_CHARS, MAX_CSV_BYTES, MAX_ROWS, Predictor, classify_reviews, export_reviews, load_predictor, read_reviews

ROOT = Path(__file__).resolve().parents[1]


class PredictTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.artifacts = Path(directory.name)
        self.model = self.artifacts / "sentiment_pipeline.joblib"
        joblib.dump(DummyClassifier(strategy="constant", constant="positive").fit(["mẫu"], ["positive"]), self.model)
        metadata = {"model_name": "Fixture — không phải mô hình Shopee", "dataset": "synthetic",
                    "labels": ["negative", "positive"], "input_column": "text",
                    "pipeline_sha256": hashlib.sha256(self.model.read_bytes()).hexdigest()}
        (self.artifacts / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")

    def test_sample_keeps_ids_rows_and_utf8(self):
        reviews = read_reviews((ROOT / "data/samples/reviews_sample.csv").read_bytes())
        rows = classify_reviews(load_predictor(self.artifacts), reviews)
        self.assertEqual([r["review_id"] for r in rows], ["A01", "A02", "A03", "A04", "A05"])
        self.assertEqual([r["status"] for r in rows], ["ok", "ok", "ok", "error", "ok"])
        self.assertIn("Đóng gói", export_reviews(rows).decode("utf-8-sig"))
        self.assertEqual(rows[3]["predicted_label"], "")

    def test_csv_preserves_multiline_and_flags_too_long_rows(self):
        data = ('text,review_id\n"Hỏng,\nkhông dùng",42\n' + "a" * (MAX_CHARS + 1) + ',43\n').encode()
        rows = classify_reviews(load_predictor(self.artifacts), read_reviews(data))
        self.assertEqual(rows[0]["text"], "Hỏng,\nkhông dùng")
        self.assertEqual(rows[1]["status"], "error")
        self.assertIn("5.000", rows[1]["error_reason"])

    def test_invalid_file_errors(self):
        for payload, message in [(b"", "rỗng"), (b"\xff", "UTF-8"), (b"foo\nx\n", "cột text"),
                                 (b'text\n"bad\n', "Cấu trúc"), (b"text\n", "hàng dữ liệu"),
                                 (b"text\n" + b"x\n" * (MAX_ROWS + 1), "2.000"),
                                 (b"x" * (MAX_CSV_BYTES + 1), "2 MB")]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                read_reviews(payload)

    def test_download_keeps_formula_like_fields_literal(self):
        rows = classify_reviews(load_predictor(self.artifacts), read_reviews(b"review_id,text\n@x,=1+1\n"))
        result = next(csv.DictReader(io.StringIO(export_reviews(rows).decode("utf-8-sig"))))
        self.assertEqual(result["review_id"], "'@x")
        self.assertEqual(result["text"], "'=1+1")

    def test_corrupted_model_is_rejected_before_load(self):
        self.model.write_bytes(b"wrong bytes")
        with patch("reviewscope.ml.predict.joblib.load") as deserialize, self.assertRaisesRegex(ValueError, "SHA-256"):
            load_predictor(self.artifacts)
        deserialize.assert_not_called()

    def test_failed_rows_never_reach_model_and_labels_stay_aligned(self):
        pipeline = Mock()
        predictor = Predictor(pipeline, {})
        bad = [{"text": "\t "}, {"text": "a" * (MAX_CHARS + 1)}]
        self.assertEqual([row["status"] for row in classify_reviews(predictor, bad)], ["error", "error"])
        pipeline.predict.assert_not_called()
        pipeline.predict.return_value = ["negative", "positive"]
        rows = classify_reviews(predictor, [{"text": "Hỏng"}, *bad, {"text": "Tốt"}])
        pipeline.predict.assert_called_once_with(["Hỏng", "Tốt"])
        self.assertEqual([row["predicted_label"] for row in rows], ["negative", "", "", "positive"])

    def test_invalid_model_outputs_cannot_be_exported_as_predictions(self):
        for labels in ([], ["neutral"], ["positive", "negative"]):
            with self.subTest(labels=labels):
                pipeline = Mock()
                pipeline.predict.return_value = labels
                with self.assertRaisesRegex(ValueError, "hai nhãn"):
                    classify_reviews(Predictor(pipeline, {}), [{"text": "Good"}])


if __name__ == "__main__":
    unittest.main()
