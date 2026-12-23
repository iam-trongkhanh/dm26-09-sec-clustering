"""Kiểm tra các bộ lọc với ZIP thu nhỏ và đối soát dữ liệu bàn giao."""
import tempfile
import unittest
import zipfile
from pathlib import Path

import pandas as pd

from src.build import COLS, QUARTERS, extract
from src.verify_sec import CASES, DATA, RESULTS, SAMPLE, compare, verify_long_table


class ExtractionTests(unittest.TestCase):
    def test_filter_before_choosing_tags(self):
        # Ba hồ sơ dùng chung bộ tag. Chỉ một hồ sơ đáp ứng đồng thời form và fp.
        key = "A"
        period = "20251231"
        version = "us-gaap/2025"
        sub = [(k, 1, "Ví dụ", 2800, form, period, 20260228, fp, "demo_htm.xml")
               for k, form, fp in [(key, "10-K", "FY"), ("B", "10-K/A", "FY"),
                                   ("C", "10-K", "Q3")]]
        tags = [("Assets", "I", "BS"), ("Revenues", "D", "IS"),
                ("SalesRevenueNet", "D", "IS"), ("NetIncomeLoss", "D", "BS"),
                ("Liabilities", "I", "BS"), ("InventoryNet", "I", "BS")]
        tag = [(name, version, 0, 0, "monetary", kind) for name, kind, _ in tags]
        pre = [(k, name, version, stmt, int(name == "InventoryNet"))
               for k in ("A", "B", "C") for name, _, stmt in tags]

        def fact(name, qtrs, value, *, adsh=key, date=period, unit="USD", coreg="", segment=""):
            return (adsh, name, version, date, qtrs, unit, coreg, segment, value)

        num = [fact("Assets", 0, 101), fact("Assets", 0, 102, unit="EUR"),
               fact("Assets", 0, 103, date="20241231"), fact("Assets", 0, 104, coreg="X"),
               fact("Assets", 0, 105, segment="Y"), fact("Assets", 4, 106),
               fact("Assets", 0, 107, adsh="B"), fact("Assets", 0, 108, adsh="C"),
               fact("Revenues", 4, 80), fact("Revenues", 1, 20),
               fact("SalesRevenueNet", 4, 81), fact("NetIncomeLoss", 4, 5),
               fact("Liabilities", 0, 11), fact("Liabilities", 0, 12),
               fact("InventoryNet", 0, 10)]
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(Path(folder) / "2026q1.zip", "w") as archive:
                for name, rows in {"sub": sub, "tag": tag, "pre": pre, "num": num}.items():
                    table = pd.DataFrame(rows, columns=COLS[name])
                    archive.writestr(f"{name}.txt", table.to_csv(index=False, sep="\t"))
            kept, facts, flow = extract(Path(folder), "sec", "2026q1")
        self.assertEqual(kept.adsh.tolist(), [key])
        self.assertEqual(flow["conflicting_rows"], 2)
        self.assertEqual(facts.set_index("metric").value.to_dict(), {"assets": 101, "revenue": 80})
        self.assertEqual(facts.loc[facts.metric == "revenue", "tag"].item(), "Revenues")


class SourceChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = pd.read_csv(DATA / "companies.csv").set_index("adsh", drop=False)

    def test_periods_and_pivot(self):
        self.assertTrue(self.records.index.is_unique and self.records.cik.is_unique)
        self.assertEqual(set(self.records.quarter), set(QUARTERS))
        verify_long_table(self.records)

    def test_reference_values_and_top_ten_identity(self):
        for key, _, pages, *values in SAMPLE:
            self.assertEqual(compare(self.records.loc[key], pages, 10**6, values)["n_correct"], 3)
        top = pd.read_csv(RESULTS / "outliers_top10.csv").sort_values("rank")
        self.assertEqual(top.adsh.tolist(), [row[0] for row in CASES])
        for key, pages, unit, *items in CASES:
            self.assertEqual(compare(self.records.loc[key], pages, unit, items[:4])["n_correct"], 4)


if __name__ == "__main__":
    unittest.main()
