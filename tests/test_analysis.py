"""Kiểm tra công thức, tách tập và tính nhất quán giữa các bảng kết quả."""
import unittest

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from src.analysis.models import industry_table, internal
from src.analysis.prepare import (FIN, MAIN, OUT, Transform, ratios,
                                  read_companies, select)


class CleaningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = read_companies()

    def test_nonpositive_denominators(self):
        one = self.d.iloc[:1].copy()
        one.loc[:, ["assets", "net_income", "revenue", "equity", "liabilities_current"]] = [20, -5, 0, -4, 0]
        x = ratios(one).iloc[0]
        self.assertEqual(x.roa, -.25)
        self.assertEqual(x.turnover, 0)
        self.assertTrue(x[["roe", "current", "margin"]].isna().all())

    def test_unseen_values_do_not_modify_train_cutoffs(self):
        train = pd.DataFrame({"x": [1., 2., 3., 4., 5.]})
        dev = pd.DataFrame({"x": [-1e8, np.nan, 1e8]})
        for scale in ("Standard", "Robust"):
            prep = Transform(True, scale).fit(train)
            np.testing.assert_allclose(prep.clean(dev).x, [1.04, 3, 4.96])
            self.assertTrue(np.isfinite(prep.apply(dev)).all())
            self.assertEqual(prep.median.x, 3)
            np.testing.assert_allclose(Transform(False, scale).fit(train).clean(dev).x, [-1e8, 3, 1e8])

    def test_financial_separation_and_reproducible_split(self):
        regular = select(self.d)[0]
        financial = select(self.d, True)[0]
        self.assertTrue(set(regular.cik).isdisjoint(financial.cik))
        for d, cols in [(regular, MAIN), (financial, FIN)]:
            self.assertTrue(d.cik.is_unique)
            self.assertEqual(set(d.split), {"train", "dev", "test"})
            self.assertTrue(d.assets.ge(10_000_000).all())
            self.assertTrue(d[cols].notna().mean(axis=1).ge(.8).all())
            self.assertFalse(np.isinf(d[cols]).any().any())
        pd.testing.assert_series_equal(regular.split, select(self.d)[0].split)

    def test_degenerate_clusters_are_not_scored(self):
        scores = internal(np.array([[1.], [2.]]), np.array([0, 0]), 2)
        self.assertEqual(scores["min_share"], 0)
        self.assertTrue(np.isnan(scores["silhouette"]) and np.isnan(scores["db"]))

    def test_normalized_entropy(self):
        s = pd.Series([28, 28, 73, 73], name="sic2")
        y = pd.Series([1, 2, 1, 1])
        t = industry_table(s, y, 2).set_index("sic2")
        self.assertAlmostEqual(t.loc[28, "entropy"], 1)
        self.assertAlmostEqual(t.loc[73, "entropy"], 0)
        self.assertFalse(t.rankable.any())


class PublishedResultsTests(unittest.TestCase):
    def test_cluster_counts_and_holdout_scores(self):
        for prefix, methods in [("", ["KMeans", "GMM"]), ("fin_", ["KMeans"])]:
            a = pd.read_csv(OUT / f"{prefix}assignments.csv")
            scores = pd.read_csv(OUT / f"{prefix}test.csv").query("kind == 'fitted'").set_index("method")
            grid = pd.read_csv(OUT / f"{prefix}selection_dev.csv").query("chosen").set_index("method")
            test = a.loc[a.split == "test"]
            for method in methods:
                self.assertEqual(grid.loc[method, "k"], scores.loc[method, "k"])
                self.assertEqual(len(test), scores.loc[method, "n"])
                computed = pd.crosstab(a.sic2, a[method]).sort_index()
                saved = pd.read_csv(OUT / f"{prefix}sic_{method}.csv", index_col="sic2").sort_index()
                np.testing.assert_array_equal(saved.filter(regex=r"^C\d+$").values, computed.values)
                self.assertAlmostEqual(adjusted_rand_score(test.sic2, test[method]), scores.loc[method, "ari"])
                self.assertAlmostEqual(normalized_mutual_info_score(test.sic2, test[method]), scores.loc[method, "nmi"])

    def test_outliers_are_top_ten_train_only(self):
        a = pd.read_csv(OUT / "assignments.csv")
        rank = pd.read_csv(OUT / "outliers_train.csv")
        top = pd.read_csv(OUT / "outliers_top10.csv")
        self.assertEqual(set(rank.cik), set(a.loc[a.split == "train", "cik"]))
        self.assertTrue(rank.anomaly.is_monotonic_decreasing)
        self.assertEqual(list(top.cik), list(rank.head(10).cik))
        self.assertEqual(len(top), 10)


if __name__ == "__main__":
    unittest.main()
