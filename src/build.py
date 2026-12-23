"""Ghép bảng SEC theo quý, giữ một báo cáo 10-K/năm gần nhất cho mỗi CIK."""
from __future__ import annotations
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import time
from urllib.request import Request, urlopen
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
QUARTERS = ("2025q4", "2026q1", "2026q2", "2026q3")
REVISION = "10990903244941e14a354db9882057f32968a2a7"
MIRROR = f"https://huggingface.co/datasets/syncster-data/economic-data/resolve/{REVISION}/sec/financial_statements"
SEC = "https://www.sec.gov/files/dera/data/financial-statement-data-sets"
# Mỗi danh sách từ trái sang phải theo thứ tự ưu tiên. Không cộng các tag chồng lấn.
INSTANT = {
    "assets": ["Assets"],
    "liabilities": ["Liabilities"],
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "PartnersCapital"],
    "assets_current": ["AssetsCurrent"],
    "liabilities_current": ["LiabilitiesCurrent"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue", "Cash"],
    "inventory": ["InventoryNet"],
    "ppe": ["PropertyPlantAndEquipmentNet"],
    "receivables": ["AccountsReceivableNetCurrent", "AccountsNotesAndLoansReceivableNetCurrent"],
    "retained_earnings": ["RetainedEarningsAccumulatedDeficit"],
}
ANNUAL = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "operating_income": ["OperatingIncomeLoss"],
    "operating_cf": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "gross_profit": ["GrossProfit"],
    "cost_revenue": ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "interest_expense": ["InterestExpenseNonOperating", "InterestExpense", "InterestAndDebtExpense"],
}
MAPPING = pd.DataFrame([
    (metric, tag, qtrs, priority) for qtrs, group in [(0, INSTANT), (4, ANNUAL)]
    for metric, tags in group.items() for priority, tag in enumerate(tags, 1)
], columns=["metric", "tag", "expected", "priority"])

COLS = {
    "sub": "adsh cik name sic form period filed fp instance".split(),
    "tag": "tag version custom abstract datatype iord".split(),
    "pre": "adsh tag version stmt inpth".split(),
    "num": "adsh tag version ddate qtrs uom coreg segments value".split(),
}


def read_table(raw, q, table, source):
    columns = COLS[table]
    if source == "mirror":
        import pyarrow.parquet as pq
        file = pq.ParquetFile(raw / f"{q}-{table}.parquet")
        chunks = (batch.to_pandas() for batch in file.iter_batches(200_000, columns=columns))
    else:
        archive = zipfile.ZipFile(raw / f"{q}.zip")
        chunks = pd.read_csv(archive.open(f"{table}.txt"), sep="\t", usecols=columns,
                             dtype=str, na_filter=False, chunksize=200_000,
                             encoding="utf-8-sig", quoting=csv.QUOTE_NONE)
    parts, total = [], 0
    for part in chunks:
        total += len(part)
        if table != "sub":
            part = part.loc[part.tag.isin(MAPPING.tag)]
        parts.append(part)
    return pd.concat(parts, ignore_index=True), total


def extract(raw, source, q):
    stat = {"quarter": q}
    sub, stat["sub"] = read_table(raw, q, "sub", source)
    stat["10-K/A"] = sub.form.eq("10-K/A").sum()
    sub = sub.loc[sub.form.eq("10-K")].copy()
    stat["10-K"] = len(sub)
    sub = sub.loc[sub.fp.eq("FY") & sub.period.str.fullmatch(r"\d{8}")].copy()
    sub["quarter"] = q
    stat["10-K_FY"] = len(sub)
    tag, stat["tag"] = read_table(raw, q, "tag", source)
    tag = tag.loc[tag.custom.eq("0") & tag.abstract.eq("0") & tag.datatype.eq("monetary")
                  & tag.version.str.startswith("us-gaap/")]
    tag = tag.merge(MAPPING, on="tag", validate="m:1")
    tag = tag[tag.iord.eq(tag.expected.map({0: "I", 4: "D"}))]
    pre, stat["pre"] = read_table(raw, q, "pre", source)
    keys = ["adsh", "tag", "version"]
    pre = pre.loc[pre.inpth.eq("0"), keys + ["stmt"]].drop_duplicates()
    pre = pre.merge(tag, on=["tag", "version"], validate="m:1")
    pre["target"] = "IS"
    pre.loc[pre.expected.eq(0), "target"] = "BS"
    pre.loc[pre.metric.isin(["operating_cf", "capex"]), "target"] = "CF"
    pre = pre[pre.stmt.eq(pre.target) | (pre.target.eq("IS") & pre.stmt.eq("CI"))]
    pre = pre.sort_values("stmt", ascending=False).drop_duplicates(keys)
    num, stat["num"] = read_table(raw, q, "num", source)
    num = num.merge(sub[["adsh", "period"]], on="adsh", validate="m:1")
    stat["num_10K_mapped_tag"] = len(num)
    num = num.loc[num.uom.eq("USD") & num.coreg.fillna("").eq("") &
                  num.segments.fillna("").eq("") & num.ddate.eq(num.period)]
    stat["num_consolidated_USD_period"] = len(num)
    num = num.merge(pre, on=keys, validate="m:1")
    num["value"] = pd.to_numeric(num.value, errors="coerce")
    num = num[num.qtrs.eq(num.expected.astype(str)) & num.value.notna()].copy()
    stat["num_after_qtrs_tag_pre"] = len(num)
    conflict = num.groupby(keys).value.transform("nunique").gt(1)
    stat["conflicting_rows"] = conflict.sum()
    num = num[~conflict].sort_values(["adsh", "metric", "priority", "version"])
    facts = num.drop_duplicates(["adsh", "metric"])
    stat["n_chosen"] = len(facts)
    print(stat, flush=True)
    return sub, facts, stat


def link(row):
    directory = f"https://www.sec.gov/Archives/edgar/data/{row.cik}/{row.adsh.replace('-', '')}/"
    if row.instance.endswith(("_htm.xml", "_html.xml")):
        return directory + row.instance[:-4].rsplit("_", 1)[0] + "." + row.instance[:-4].rsplit("_", 1)[1]
    return directory + row.adsh + "-index.html"


def build(raw, source, out):
    out.mkdir(parents=True, exist_ok=True)
    subs, facts, flow = zip(*(extract(raw, source, q) for q in QUARTERS))
    sub = pd.concat(subs, ignore_index=True)
    sub = sub.sort_values(["cik", "period", "filed", "adsh"]).drop_duplicates("cik", keep="last")
    sub["filing_url"] = sub.apply(link, axis=1)
    sub["sic"] = pd.to_numeric(sub.sic, errors="coerce").astype("Int64")
    sub["cik"] = sub.cik.astype(int)
    facts = pd.concat(facts, ignore_index=True)
    facts = facts.loc[facts.adsh.isin(sub.adsh)]
    pivot = facts.pivot(index="adsh", columns="metric", values="value")
    metrics = list(INSTANT) + list(ANNUAL)
    data = sub.drop(columns=["form", "fp", "instance"]).merge(
        pivot.reindex(columns=metrics), on="adsh", how="left", validate="1:1").sort_values("cik")
    assert data.cik.is_unique and data.adsh.is_unique
    data.to_csv(out / "companies.csv", index=False)
    pd.DataFrame(flow).to_csv(out / "flow.csv", index=False)
    MAPPING.to_csv(out / "mapping.csv", index=False)
    facts[["adsh", "metric", "tag", "version", "stmt", "ddate", "qtrs", "value"]].to_csv(
        out / "facts.csv.gz", index=False,
        compression={"method": "gzip", "compresslevel": 6, "mtime": 0})
    stats = data[metrics].count().rename("n_present").to_frame()
    stats.loc["all_18"] = data[metrics].notna().all(axis=1).sum()
    stats["n_total"] = len(data)
    stats["pct"] = (100 * stats.n_present / len(data)).round(2)
    stats.to_csv(out / "coverage.csv", index_label="metric")
    print(stats.to_string())


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for piece in iter(lambda: f.read(1024 * 1024), b""):
            h.update(piece)
    return h.hexdigest()


def download(url, path, user_agent, expected=None):
    if not path.exists():
        if not user_agent:
            raise RuntimeError("Đặt SEC_USER_AGENT gồm tên nhóm và email liên hệ thật để tải từ SEC.")
        # Tải tuần tự và chờ 1 giây. Dừng khi máy chủ từ chối.
        time.sleep(1)
        temp = path.with_suffix(".part")
        print("Tải", path.name, flush=True)
        with urlopen(Request(url, headers={"User-Agent": user_agent}), timeout=180) as src, temp.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        if expected and file_hash(temp) != expected:
            raise ValueError(f"{path.name} sai mã kiểm tra SHA-256.")
        if path.suffix == ".zip" and not zipfile.is_zipfile(temp):
            raise ValueError(f"{path.name} không phải tệp ZIP.")
        temp.replace(path)
    elif expected and file_hash(path) != expected:
        raise ValueError(f"{path.name} sai mã kiểm tra, hãy bỏ tệp hỏng rồi chạy lại.")


def prepare(raw, source):
    raw.mkdir(parents=True, exist_ok=True)
    if source == "mirror":
        manifest = pd.read_csv(ROOT / "data/mirror_hashes.csv").set_index("file")
        for q in QUARTERS:
            for table in COLS:
                f = raw / f"{q}-{table}.parquet"
                download(f"{MIRROR}/{table}/{q}.parquet", f, "DM26-09 academic replication",
                         manifest.loc[f.name, "sha256"])
    else:
        for q in QUARTERS:
            download(f"{SEC}/{q}.zip", raw / f"{q}.zip", os.environ.get("SEC_USER_AGENT"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["sec", "mirror"], default="mirror")
    parser.add_argument("--raw", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--out", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    prepare(args.raw, args.source)
    build(args.raw, args.source, args.out)
