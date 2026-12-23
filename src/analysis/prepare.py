"""Lập bảng tỷ số, chia theo CIK và học các phép biến đổi trên tập huấn luyện."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler, StandardScaler

SEED = 42
INPUT = Path("data/companies.csv")
OUT = Path("results")
AMOUNTS = ("assets liabilities equity revenue net_income assets_current "
           "liabilities_current cash operating_income operating_cf inventory ppe "
           "receivables gross_profit cost_revenue capex retained_earnings interest_expense").split()
# (tử số, mẫu số, nhãn ngắn). Dùng số dư cuối kỳ cho các khoản mục bảng cân đối.
FORMULAS = {
    "roa": ("net_income", "assets", "ROA"),
    "roe": ("net_income", "equity", "ROE"),
    "margin": ("net_income", "revenue", "Biên ròng"),
    "current": ("assets_current", "liabilities_current", "Thanh toán NH"),
    "leverage": ("liabilities", "assets", "Nợ / TS"),
    "turnover": ("revenue", "assets", "Vòng quay TS"),
    "cash_share": ("cash", "assets", "Tiền / TS"),
    "ppe_share": ("ppe", "assets", "TSCĐ / TS"),
    "cfo_share": ("operating_cf", "assets", "CFO / TS"),
    "inventory_share": ("inventory", "assets", "Tồn kho / TS"),
}
MAIN = list(FORMULAS)
FIN = ["roa", "roe", "leverage", "cash_share", "cfo_share"]


def save(table, filename):
    OUT.mkdir(exist_ok=True)
    table.to_csv(OUT / filename, index=False, float_format="%.12g")


def read_companies(path=INPUT):
    d = pd.read_csv(path, dtype={"adsh": str, "cik": "Int64", "sic": "Int64"})
    if d.cik.isna().any() or d.cik.duplicated().any() or d.adsh.duplicated().any():
        raise ValueError("Cần đúng một hồ sơ cho mỗi CIK.")
    d[AMOUNTS] = d[AMOUNTS].apply(pd.to_numeric, errors="raise").replace([np.inf, -np.inf], np.nan)
    return d.sort_values("cik").reset_index(drop=True)


def ratios(d):
    # Không diễn giải ROE khi vốn chủ âm. Các mẫu số <= 0 đều được đánh dấu thiếu.
    return pd.DataFrame({
        name: d[num] / d[den].where(d[den] > 0)
        for name, (num, den, _) in FORMULAS.items()
    }).replace([np.inf, -np.inf], np.nan)


def select(d, financial=False):
    cols = FIN if financial else MAIN
    x = ratios(d)[cols]
    tests = {
        "Hồ sơ 10-K duy nhất": pd.Series(True, index=d.index),
        "Có SIC hợp lệ": d.sic.between(100, 9999),
        "Tài chính" if financial else "Phi tài chính": d.sic.between(6000, 6799) == financial,
        "Tài sản ≥ 10 triệu USD": d.assets >= 10_000_000,
        "Có ≥ 80% tỷ số": x.notna().mean(axis=1) >= .8,
    }
    keep = pd.Series(True, index=d.index)
    rows = []
    for rule, test in tests.items():
        before = int(keep.sum())
        keep &= test.fillna(False)
        rows.append((rule, int(keep.sum()), before - int(keep.sum())))
    a = d.loc[keep].join(x.loc[keep]).copy()
    a["sic2"] = (a.sic // 100).astype(int)
    a["available"] = x.loc[keep].notna().sum(axis=1)
    a["split"] = split(a.index)
    return a, pd.DataFrame(rows, columns=["rule", "kept", "removed"])


def split(index):
    # Bảng đã được sắp theo CIK. Hai lần tách cho tỷ lệ xấp xỉ 60/20/20.
    train, rest = train_test_split(index, test_size=.4, random_state=SEED)
    dev, test = train_test_split(rest, test_size=.5, random_state=SEED)
    s = pd.Series("train", index=index)
    s.loc[dev], s.loc[test] = "dev", "test"
    return s


@dataclass
class Transform:
    winsor: bool = True
    scale: str = "Robust"

    def fit(self, x):
        self.median = x.median()
        if self.median.isna().any():
            raise ValueError("Có cột không quan sát được trên train.")
        self.lo, self.hi = x.quantile(.01), x.quantile(.99)
        self.scaler = {"Robust": RobustScaler, "Standard": StandardScaler}[self.scale]()
        self.scaler.fit(self.clean(x))
        return self

    def clean(self, x):
        y = x.fillna(self.median)
        return y.clip(self.lo, self.hi, axis=1) if self.winsor else y

    def apply(self, x):
        return self.scaler.transform(self.clean(x))


def flag_outliers(a):
    """Xếp hạng riêng tập train, giữ nguyên phần đuôi để đối chiếu chứng từ."""
    d = a.loc[a.split == "train"].copy()
    x = d[MAIN]
    forest = IsolationForest(n_estimators=400, max_samples=256, contamination="auto",
                             random_state=SEED, n_jobs=1)
    filled = x.fillna(x.median())
    d["anomaly"] = -forest.fit(filled).score_samples(filled)
    # Gợi ý rà soát bằng vị trí trong phân phối biên, không phải giải thích cây.
    tails = (x.rank(pct=True) - .5).abs()
    d["inspect"] = tails.apply(lambda s: ", ".join(s.dropna().nlargest(3).index), axis=1)
    d = d.sort_values(["anomaly", "cik"], ascending=[False, True])
    d.insert(0, "rank", range(1, len(d)+1))
    save(d, "outliers_train.csv")
    save(d.head(10), "outliers_top10.csv")
    return d.head(10)


if __name__ == "__main__":
    sample, flow = select(read_companies())
    print(flow.to_string(index=False))
    print(flag_outliers(sample)[["rank", "adsh", "name", "anomaly", "inspect"]].to_string(index=False))
