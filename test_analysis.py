import unittest
import pandas as pd
from analyze import ROOT, brands_to_analyze, mentions
from prioritize import rank


class AnalysisTests(unittest.TestCase):
    def test_spelling_and_repeated_mentions(self):
        texts = pd.Series(["Oral‑B", "Oral-B, OralB", "coral blue", "Head & Shoulders"])
        self.assertEqual(mentions(texts, brands_to_analyze["Oral-B"]).tolist(),
                         [True, True, False, False])
        self.assertEqual(mentions(texts, brands_to_analyze["Head & Shoulders"]).sum(), 1)

    def test_every_link_counts(self):
        scores = rank(pd.Series(["a.ru b.ru", "", "a.ru"]), []).set_index("Site")
        self.assertEqual(scores.Links.to_dict(), {"a.ru": 2, "b.ru": 1})
        self.assertEqual(scores.loc["a.ru", "Score"], 5)

    def test_coverage(self):
        df = pd.read_csv(ROOT / "data/responses.csv")
        self.assertEqual(len(df), 150)
        self.assertEqual(df.groupby("category").response.count().to_dict(),
                         {"Baby care": 50, "Hair care": 30, "Oral care": 50})


if __name__ == "__main__":
    unittest.main()
