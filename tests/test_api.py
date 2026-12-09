"""Contract checks against the model and evaluation bundled in Git."""

import csv
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from reviewscope.api.main import create_app
from reviewscope.ml.predict import MAX_CHARS, MAX_CSV_BYTES, MAX_ROWS


ROOT = Path(__file__).resolve().parents[1]


class CurrentDemoTest(unittest.TestCase):
    def test_demo_bundle_handles_negation_in_single_and_csv_predictions(self):
        cases = [
            ("Đóng gói kỹ, hàng không bị móp méo.", "positive"),
            ("Hàng bị móp méo.", "negative"),
            ("Hộp không bị móp nhưng máy không lên nguồn.", "negative"),
            ("Shop tư vấn nhiệt tình, hàng nhận được nguyên vẹn.", "positive"),
        ]
        with TestClient(create_app(ROOT / "artifacts" / "demo-v3")) as client:
            evaluation = client.get("/api/evaluation").json()
            self.assertEqual(evaluation["model"]["dataset"], "shopee-vn-demo-v3")
            self.assertEqual(evaluation["test_rows"], 2994)
            source = io.StringIO()
            writer = csv.writer(source)
            writer.writerow(["text"])
            writer.writerows([text] for text, _ in cases)
            batch = client.post("/api/predict/batch", content=source.getvalue().encode("utf-8"),
                                headers={"Content-Type": "text/csv"})
            self.assertEqual(batch.status_code, 200)
            self.assertEqual([row["predicted_label"] for row in batch.json()["rows"]],
                             [label for _, label in cases])
            for text, label in cases:
                self.assertEqual(client.post("/api/predict", json={"text": text}).json(), {"label": label})


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(ROOT / "artifacts")))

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
        with tempfile.TemporaryDirectory() as folder, self.assertLogs("reviewscope.api.main", "ERROR"):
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
            with self.assertLogs("reviewscope.api.main", "WARNING"), TestClient(create_app(bundle)) as client:
                self.assertEqual(client.get("/api/evaluation").status_code, 404)
                self.assertEqual(client.post("/api/predict", json={"text": "Giao nhanh"}).status_code, 200)

    def test_optional_id_is_omitted_in_json_and_csv(self):
        payload = b'text,stars\r\n"Great,\r\nthanks",1\r\n'
        headers = {"Content-Type": "text/csv; charset=utf-8"}
        url = "/api/predict/batch"
        result = self.client.post(url, content=payload, headers=headers)
        self.assertEqual(result.status_code, 200)
        row, = result.json()["rows"]
        self.assertNotIn("review_id", row)
        self.assertNotIn("stars", row)
        self.assertEqual(row["text"], "Great,\r\nthanks")
        export = self.client.post(f"{url}?format=csv", content=payload, headers=headers)
        self.assertEqual(list(csv.DictReader(io.StringIO(export.content.decode("utf-8-sig"), newline=""))), [row])

    def test_single_review_unicode_boundary_and_invalid_json(self):
        url = "/api/predict"
        for n, expected in ((MAX_CHARS, 200), (MAX_CHARS + 1, 422)):
            with self.subTest(code_points=n):
                self.assertEqual(self.client.post(url, json={"text": "😀" * n}).status_code, expected)
        for data in (b'{"text":', b'{"text":null}', b'[]', b'{"text":"\\ud800"}'):
            with self.subTest(body=data):
                response = self.client.post(url, content=data, headers={"Content-Type": "application/json"})
                self.assertEqual(response.status_code, 422)
                self.assertIsInstance(response.json()["detail"], str)

    def test_csv_preserves_all_failed_rows_and_ids(self):
        payload = (f'review_id,text\r\na," "\r\nb,{"x" * (MAX_CHARS + 1)}\r\n').encode("utf-8-sig")
        result = self.client.post("/api/predict/batch", content=payload, headers={"Content-Type": "text/csv"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["summary"], {"total": 2, "positive": 0, "negative": 0, "errors": 2})
        rows = result.json()["rows"]
        self.assertEqual([row["review_id"] for row in rows], ["a", "b"])
        self.assertTrue(all(row["status"] == "error" and row["predicted_label"] == "" for row in rows))
        self.assertIn("5.000", rows[1]["error_reason"])

    def test_csv_limits_exact_and_streamed(self):
        url = "/api/predict/batch"
        headers = {"Content-Type": "text/csv"}
        rows = b'text\n' + b'x\n' * MAX_ROWS
        supported = self.client.post(url, content=rows, headers=headers)
        self.assertEqual(supported.status_code, 200)
        self.assertEqual(supported.json()["summary"]["total"], MAX_ROWS)
        self.assertEqual(self.client.post(url, content=rows+b"x\n", headers=headers).status_code, 422)
        prefix = b'text,ignored\nx,'
        chunks = (prefix, b"a" * (MAX_CSV_BYTES - len(prefix)))
        self.assertEqual(self.client.post(url, content=iter(chunks), headers=headers).status_code, 200)
        self.assertEqual(self.client.post(url, content=iter((*chunks, b"a")), headers=headers).status_code, 413)

    def test_csv_errors_do_not_leak_upload_and_can_retry(self):
        headers = {"Content-Type": "text/csv"}
        url = "/api/predict/batch"
        for payload in (b'text\n\xff', b'text,text\nx,y', b'text,id\nPRIVATE_REVIEW',
                        b'text\n"PRIVATE_REVIEW', b"text\n"):
            with self.subTest(payload=payload):
                result = self.client.post(url, content=payload, headers=headers)
                self.assertEqual(result.status_code, 422)
                self.assertIsInstance(result.json()["detail"], str)
                self.assertNotIn("PRIVATE_REVIEW", result.text)
        self.assertEqual(self.client.post(url + "?format=xml", content=b"text\nx", headers=headers).status_code, 422)
        self.assertEqual(self.client.post(url, content=b"text\nx", headers=headers).status_code, 200)

    def test_evaluation_rejects_mixed_artifacts_without_blocking_predictions(self):
        artifacts = ROOT / "artifacts"
        for corruption in ("matrix", "duplicate ID"):
            with self.subTest(corruption=corruption), tempfile.TemporaryDirectory() as folder:
                bundle = Path(folder)
                for name in ("metadata.json", "sentiment_pipeline.joblib", "test_metrics.csv", "confusion_matrix.csv"):
                    shutil.copyfile(artifacts / name, bundle / name)
                if corruption == "matrix":
                    path = bundle / "confusion_matrix.csv"
                    path.write_text(path.read_text(encoding="utf-8").replace("1142,51", "1141,52"), encoding="utf-8")
                else:
                    path = bundle / "test_metrics.csv"
                    text = path.read_text(encoding="utf-8")
                    path.write_text(text + text.splitlines()[1] + "\n", encoding="utf-8")
                with self.assertLogs("reviewscope.api.main", "WARNING"), TestClient(create_app(bundle)) as client:
                    self.assertEqual(client.get("/api/health").json()["status"], "ready")
                    self.assertEqual(client.get("/api/evaluation").status_code, 404)
                    self.assertEqual(client.post("/api/predict/batch", content=b"text\nx", headers={"Content-Type": "text/csv"}).status_code, 200)
