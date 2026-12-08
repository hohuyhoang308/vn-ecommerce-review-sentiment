"""Modeling checks with synthetic reviews only; no external dataset required."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

import joblib

from reviewscope.ml.evaluate import evaluate
from reviewscope.ml.modeling import LABELS, check_disjoint, normalize_text, read_split
from reviewscope.ml.train import choose_model, read_split_lock, train

ROOT = Path(__file__).resolve().parents[1]


def write_split(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["review_id", "text", "label"])
        writer.writerows(rows)


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ModelingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.train = self.root / "train.csv"
        self.test = self.root / "test.csv"
        self.output = self.root / "artifacts"

    def cli(self, module, *args):
        result = subprocess.run([sys.executable, "-m", module, *map(str, args)],
                                cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_normalization_keeps_vietnamese_negation_and_emoji(self):
        decomposed = unicodedata.normalize("NFD", " KHÔNG   tốt\n😡! ")
        self.assertEqual(normalize_text(decomposed), "không tốt 😡!")

    def test_rejects_csv_rows_that_do_not_match_header(self):
        self.train.write_text("review_id,text,label\n1,too,narrow,negative\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "row width"):
            read_split(self.train)

    def test_rejects_repeated_review_with_equivalent_text(self):
        write_split(self.train, [("1", "Không tốt", "negative"),
                                 ("2", " KHÔNG    TỐT ", "positive")])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read_split(self.train)

    def test_split_overlap_is_checked_by_id_and_normalized_text(self):
        write_split(self.train, [("1", "Không tốt", "negative"), ("2", "Hàng đẹp", "positive")])
        for review_id, text, message in [("1", "Hàng hỏng", "review_id"),
                                          ("3", " KHÔNG    TỐT\n", "normalized text")]:
            with self.subTest(message=message):
                write_split(self.test, [(review_id, text, "negative"), ("4", "Áo đẹp", "positive")])
                with self.assertRaisesRegex(ValueError, message):
                    check_disjoint(read_split(self.train), read_split(self.test))

    def test_selection_excludes_dummy_and_prefers_simplicity_only_near_best(self):
        def config(score, ngrams):
            return {"mean_f1_macro": score, "params": {"tfidf__ngram_range": (1, ngrams)}}

        best = {"B0": config(1.0, 1), "B1": config(0.80, 1),
                "M1": config(0.804, 2), "M2": config(0.77, 1)}
        self.assertEqual(choose_model(best)[0], "B1")
        best["M1"] = config(0.81, 2)
        self.assertEqual(choose_model(best)[0], "M1")

    def test_split_manifest_rejects_mismatched_training_file_and_invalid_hashes(self):
        manifest = self.root / "split_manifest.json"
        data = {"source": "synthetic", "input_sha256": "a" * 64,
                "splits": {"train": {"sha256": "b" * 64}, "test": {"sha256": "c" * 64}}}
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Training file does not match"):
            read_split_lock(manifest, "d" * 64)
        data["splits"]["test"]["sha256"] = "not-a-hash"
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid test_sha256"):
            read_split_lock(manifest, "b" * 64)

    def test_training_checks_manifest_source_counts_against_csv(self):
        with self.train.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("review_id", "text", "label", "source"))
            writer.writerows((str(i), f"Mẫu {i}", ("negative", "positive")[i % 2], "public")
                             for i in range(12))
        manifest = self.root / "split_manifest.json"
        manifest.write_text(json.dumps({
            "source": "synthetic", "input_sha256": "a" * 64,
            "splits": {"train": {"sha256": hashlib.sha256(self.train.read_bytes()).hexdigest(),
                                 "rows": 12, "source_counts": {"public": 11, "collected": 1}},
                       "test": {"sha256": "c" * 64}},
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sources do not match"):
            train(self.train, self.output, manifest_path=manifest)

    def test_train_and_evaluate_from_independent_processes(self):
        write_split(self.train, [
            (f"N{i}", f"Hàng bị lỗi, không dùng được {i}", "negative") for i in range(10)
        ] + [
            (f"P{i}", f"Hàng đẹp và đóng gói tốt {i}", "positive") for i in range(10)
        ])
        locked_rows = [("T1", "Không dùng được\nLỗi khi mở.", "negative"),
                       ("T2", "Hàng đẹp, đóng gói tốt", "positive")]
        write_split(self.test, locked_rows)
        test_hash = hashlib.sha256(self.test.read_bytes()).hexdigest()
        self.test.unlink()
        manifest = self.root / "split_manifest.json"
        manifest.write_text(json.dumps({
            "source": "synthetic",
            "input_sha256": "a" * 64,
            "splits": {"train": {"sha256": hashlib.sha256(self.train.read_bytes()).hexdigest()},
                       "test": {"sha256": test_hash}},
        }), encoding="utf-8")
        self.cli("reviewscope.ml.train", "--train", self.train, "--output-dir", self.output,
                 "--dataset", "synthetic-test-fixture", "--manifest", manifest)
        self.assertFalse(self.test.exists())
        self.assertFalse((self.output / "test_metrics.csv").exists())
        selection = json.loads((self.output / "selection.json").read_text(encoding="utf-8"))
        cv = read_rows(self.output / "cv_results.csv")
        self.assertEqual(len(cv), 21)
        self.assertEqual({row["model_id"] for row in cv}, {"B0", "B1", "M1", "M2"})
        self.assertEqual(sum(row["best_for_model"] == "True" for row in cv), 4)
        lr_rows = [row for row in cv if row["model_id"] == "B1"]
        self.assertEqual(len(lr_rows), 2)
        configs = {row["best_for_model"]: json.loads(row["params_json"]) for row in lr_rows}
        self.assertEqual(configs["True"].pop("tfidf__ngram_range"), [1, 1])
        self.assertEqual(configs["False"].pop("tfidf__ngram_range"), [1, 2])
        self.assertEqual(configs["True"], configs["False"])
        self.assertEqual(selection["models"]["B1"]["params"]["tfidf__ngram_range"], [1, 1])
        self.assertNotEqual(selection["selected_model_id"], "B0")
        self.assertEqual(selection["split_lock"]["test_sha256"], test_hash)
        self.assertIsNone(selection["models"]["B0"]["tfidf_features"])
        self.assertTrue(all(selection["models"][key]["tfidf_features"] > 0 for key in ("B1", "M1", "M2")))

        write_split(self.test, [("T1", "Sản phẩm bị hỏng", "negative"), locked_rows[1]])
        with self.assertRaisesRegex(ValueError, "Test file does not match the split manifest"):
            evaluate(self.train, self.test, self.output)
        self.assertFalse((self.output / "test_metrics.csv").exists())
        write_split(self.test, locked_rows)
        self.cli("reviewscope.ml.evaluate", "--train", self.train, "--test", self.test, "--output-dir", self.output)
        metadata = json.loads((self.output / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["labels"], list(LABELS))
        self.assertEqual(metadata["input_column"], "text")
        self.assertEqual(metadata["split_lock"], selection["split_lock"])
        evaluation = json.loads((self.output / "evaluation.json").read_text(encoding="utf-8"))
        self.assertEqual(evaluation["split_manifest_sha256"], selection["split_lock"]["manifest_sha256"])
        model = joblib.load(self.output / metadata["pipeline"])
        self.assertEqual(metadata["tfidf_features"], len(model.named_steps["tfidf"].vocabulary_))
        self.assertIn(model.predict(["Hàng đẹp"])[0], LABELS)
        metrics = read_rows(self.output / metadata["evaluation"]["metrics"])
        self.assertEqual(len(metrics), 4)
        self.assertEqual([row["model_id"] for row in metrics if row["selected"] == "True"],
                         [selection["selected_model_id"]])
        predictions = read_rows(self.output / metadata["evaluation"]["predictions"])
        self.assertEqual(len(predictions), 8)
        self.assertEqual(set(predictions[0]), {"review_id", "true_label", "predicted_label", "model_id"})
        matrix = read_rows(self.output / metadata["evaluation"]["confusion_matrix_csv"])
        self.assertEqual([row["true_label"] for row in matrix], list(LABELS))
        self.assertEqual(sum(int(row[label]) for row in matrix for label in LABELS), 2)
        self.assertTrue((self.output / "confusion_matrix.png").read_bytes().startswith(b"\x89PNG"))
        self.assertTrue((self.output / "error_analysis.md").exists())

        with self.train.open("a", encoding="utf-8") as stream:
            stream.write("\n")
        with self.assertRaisesRegex(ValueError, "Training file changed"):
            evaluate(self.train, self.test, self.output)


if __name__ == "__main__":
    unittest.main()
