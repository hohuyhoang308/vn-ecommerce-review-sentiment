"""Contract checks against the model and evaluation bundled in Git."""

import csv
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import create_app
from src.predict import MAX_CSV_BYTES


ROOT = Path(__file__).resolve().parents[1]


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app()))

    def test_health_and_single_prediction(self):
        health = self.client.get("/api/health")
        self.assertEqual(health.json()["status"], "ready")
        self.assertEqual(health.json()["model"]["dataset"], "shopee-vn-main-v1")
        for text, label in [
            ("Đóng gói cẩn thận, hàng đúng mô tả.", "positive"),
            ("Sản phẩm bị lỗi, shop không hỗ trợ đổi trả.", "negative"),
        ]:
            with self.subTest(text=text):
                response = self.client.post("/api/predict", json={"text": text})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {"label": label})

    def test_invalid_review_does_not_echo_input(self):
        for text in ("   ", 10, "sensitive" * 600):
            with self.subTest(kind=type(text)):
                response = self.client.post("/api/predict", json={"text": text})
                self.assertEqual(response.status_code, 422)
                self.assertNotIn("sensitive", response.text)
                self.assertIsInstance(response.json()["detail"], str)

    def test_sample_batch_and_export_keep_errors_and_order(self):
        sample = self.client.get("/api/sample.csv")
        self.assertEqual(sample.status_code, 200)
        self.assertIn("reviews_sample.csv", sample.headers["content-disposition"])
        headers = {"Content-Type": "text/csv"}
        response = self.client.post("/api/predict/batch", content=sample.content, headers=headers)
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["summary"]["total"], 5)
        self.assertEqual(result["summary"]["errors"], 1)
        self.assertEqual(result["summary"]["positive"] + result["summary"]["negative"], 4)
        self.assertEqual(result["rows"][3]["status"], "error")
        output = self.client.post("/api/predict/batch?format=csv", content=sample.content, headers=headers)
        self.assertEqual(output.status_code, 200)
        self.assertIn("sentiment_results.csv", output.headers["content-disposition"])
        self.assertTrue(output.content.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(list(csv.DictReader(io.StringIO(output.content.decode("utf-8-sig")))), result["rows"])
        literal = self.client.post("/api/predict/batch?format=csv", content=b"text\n=1+1\n", headers=headers)
        self.assertIn("'=1+1", literal.content.decode("utf-8-sig"))

    def test_batch_rejects_invalid_or_oversized_body(self):
        url = "/api/predict/batch"
        self.assertEqual(self.client.post(url, content=b"text\nx").status_code, 415)
        headers = {"Content-Type": "text/csv"}
        self.assertEqual(self.client.post(url, content=b"wrong\nx", headers=headers).status_code, 422)
        self.assertEqual(self.client.post(url, content=b"x" * (MAX_CSV_BYTES + 1), headers=headers).status_code, 413)

    def test_locked_evaluation(self):
        response = self.client.get("/api/evaluation")
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["labels"], ["negative", "positive"])
        self.assertEqual(result["test_rows"], 1920)
        self.assertEqual(result["matrix"], [[1142, 51], [61, 666]])
        winner, = [score for score in result["scores"] if score["selected"]]
        self.assertEqual(winner["id"], "M1")
        self.assertAlmostEqual(winner["macro_f1"], 0.9378, places=4)
        self.assertEqual(result["model"]["train_sources"], {"kaggle_dduongdev_v1": 7679})

    def test_missing_bundle_keeps_sample_available(self):
        with tempfile.TemporaryDirectory() as folder, self.assertLogs("backend.main", "ERROR"):
            with TestClient(create_app(Path(folder))) as client:
                self.assertEqual(client.get("/api/health").json(), {"status": "unavailable", "model": None})
                self.assertEqual(client.get("/api/sample.csv").status_code, 200)
                self.assertEqual(client.post("/api/predict", json={"text": "Giao nhanh"}).status_code, 503)
                self.assertEqual(client.get("/api/evaluation").status_code, 503)

    def test_incomplete_evaluation_keeps_predictions_available(self):
        with tempfile.TemporaryDirectory() as folder:
            bundle = Path(folder)
            for name in ("metadata.json", "sentiment_pipeline.joblib"):
                shutil.copyfile(ROOT / "artifacts" / name, bundle / name)
            (bundle / "test_metrics.csv").write_text("model_id,selected\n", encoding="utf-8")
            with self.assertLogs("backend.main", "WARNING"), TestClient(create_app(bundle)) as client:
                self.assertEqual(client.get("/api/evaluation").status_code, 404)
                self.assertEqual(client.post("/api/predict", json={"text": "Giao nhanh"}).status_code, 200)
