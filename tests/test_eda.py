import csv
import tempfile
import unittest
from pathlib import Path

from reviewscope.ml.eda import generate, phrase_stats


class EdaTest(unittest.TestCase):
    def test_counts_phrase_once_per_review(self):
        texts = {"negative": ["không tốt không tốt"] * 5, "positive": ["giao nhanh"] * 5}
        rows = {row["phrase"]: row for row in phrase_stats(texts, {key: 5 for key in texts})}
        self.assertEqual(rows["không tốt"]["negative_count"], 5)
        self.assertEqual(rows["không tốt"]["positive_minus_negative_pp"], -100)

    def test_does_not_join_words_across_numeric_tokens(self):
        texts = {"negative": ["pin 5 sao"] * 5, "positive": ["giao nhanh"] * 5}
        rows = phrase_stats(texts, {key: 5 for key in texts})
        self.assertEqual([row["phrase"] for row in rows], ["giao nhanh"])

    def test_writes_five_figures_and_data_without_test(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train = root / "train.csv"
            with train.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["review_id", "text", "label", "rating"])
                writer.writerows([("a", "Hàng hỏng", "negative", "1"),
                                  ("b", "Rất tốt", "positive", "")])
            output = root / "eda"
            generate(train, output)
            self.assertEqual(len(list(output.glob("*.png"))), 5)
            self.assertEqual(len(list(output.glob("*.csv"))), 5)
            self.assertIn("1/2 review có sao hợp lệ", (output / "summary.md").read_text(encoding="utf-8"))
            self.assertEqual(len((output / "05_phrases.csv").read_text().splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
