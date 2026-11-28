import csv
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
from sklearn.dummy import DummyClassifier
from streamlit.testing.v1 import AppTest

from src.predict import MAX_CHARS, MAX_CSV_BYTES, MAX_ROWS, classify_reviews, export_reviews, load_predictor, read_reviews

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
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            load_predictor(self.artifacts)

    def test_ui_reports_incomplete_evaluation_without_crashing(self):
        metadata_path = self.artifacts / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["evaluation"] = {"metrics": "test_metrics.csv"}
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        (self.artifacts / "test_metrics.csv").write_text("model_name,f1_macro,accuracy,recall_negative\n", encoding="utf-8")
        (self.artifacts / "confusion_matrix.png").write_bytes(b"incomplete fixture")
        with patch.dict("os.environ", {"SENTIMENT_ARTIFACTS": str(self.artifacts)}):
            ui = AppTest.from_file(str(ROOT / "app.py")).run()
            self.assertFalse(ui.exception)
            self.assertTrue(any("không đọc được kết quả test" in item.value for item in ui.warning))

    def test_ui_displays_training_sources_without_reference_banner(self):
        metadata_path = self.artifacts / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["dataset"] = "shopee-vn-main-v1"
        metadata["split_lock"] = {"train_source_counts": {"kaggle_dduongdev_v1": 15}}
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        with patch.dict("os.environ", {"SENTIMENT_ARTIFACTS": str(self.artifacts)}):
            ui = AppTest.from_file(str(ROOT / "app.py")).run()
            self.assertFalse(ui.exception or ui.warning)
            self.assertFalse(ui.button[0].disabled)
            self.assertTrue(any("Kaggle" in item.value and "Nhóm tự thu: 0" in item.value for item in ui.caption))

    def test_ui_no_model_and_no_stale_prediction(self):
        with patch.dict("os.environ", {"SENTIMENT_ARTIFACTS": str(self.artifacts / "missing")}):
            ui = AppTest.from_file(str(ROOT / "app.py")).run()
            self.assertFalse(ui.exception)
            self.assertTrue(ui.button[0].disabled)
            self.assertIn("Chưa có pipeline", ui.warning[0].value)
        with patch.dict("os.environ", {"SENTIMENT_ARTIFACTS": str(self.artifacts)}):
            ui = AppTest.from_file(str(ROOT / "app.py")).run()
            self.assertFalse(ui.exception)
            ui.button[0].click().run()
            self.assertIn("Cần nhập", ui.error[0].value)
            ui.text_area[0].set_value("Giao nhanh").run()
            ui.button[0].click().run()
            self.assertTrue(any("Nhãn dự đoán" in item.value for item in ui.info))
            ui.text_area[0].set_value("Hàng bị vỡ").run()
            self.assertFalse(any("Nhãn dự đoán" in item.value for item in ui.info))


if __name__ == "__main__":
    unittest.main()
