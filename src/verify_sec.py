"""Đối chiếu số liệu đã đọc trên báo cáo 10-K với bảng trích từ SEC."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"

# Mốc đối chứng nhập từ báo cáo gốc (cột năm hiện tại, đơn vị triệu USD).
# Mỗi dòng lần lượt là adsh, ngày thực, trang BS và IS, tài sản, doanh thu, lãi ròng.
SAMPLE = [
    ("0000320193-25-000079", "2025-09-27", "31 / 29", 359241, 416161, 112010),
    ("0001193125-26-323660", "2026-06-30", "52 / 50", 758376, 331839, 133749),
    ("0001045810-26-000021", "2026-01-25", "53 / 51", 206803, 215938, 120067),
]

# Mốc đọc từ 10-K, độc lập với số trong companies.csv. Đơn vị là USD hoặc nghìn USD.
# adsh, trang BS / IS / CF, hệ số USD, tài sản, doanh thu, lãi ròng, dòng tiền HĐKD,
# tín hiệu theo tỷ số chưa chặn đuôi và diễn giải theo báo cáo.
CASES = [
    ("0001493152-26-016896", "F-2 / F-3 / F-6", 1, 11063353, 81835279, -85738617, -14497300,
     "Vòng quay tài sản 7,40 lần, ROA −7,75.",
     "Doanh thu lớn so với tài sản cuối kỳ, chi phí quản lý 65,87 triệu USD. Lỗ hợp nhất 88,18 triệu USD gồm 2,44 triệu của cổ đông không kiểm soát. Phần lỗ còn lại trước cổ tức ưu đãi là 85,74 triệu."),
    ("0001213900-26-037529", "F-3 / F-4 / F-7", 1, 16516781, 3195, -43101451, -25688359,
     "Biên ròng −13.490,28 lần.",
     "Doanh thu chỉ 3.195 USD trong khi chi phí hoạt động là 19,57 triệu USD. Số lỗ 43,10 triệu USD là phần quy cho ADiTx sau điều chỉnh cổ tức và lợi ích không kiểm soát. Lỗ hợp nhất là 42,79 triệu."),
    ("0001213900-26-026247", "F-4 / F-5 / F-7", 1, 10697684, 5804369, -36718071, -13250533,
     "ROE −153,33 lần.",
     "Vốn chủ cuối kỳ chỉ 239.466 USD. Lỗ do đánh giá lại công cụ SAFE là 17,37 triệu USD, góp phần làm khoản lỗ lớn hơn rất nhiều so với vốn chủ."),
    ("0001213900-26-103598", "F-3 / F-4 / F-6", 1, 32947909, 1250, -6531524, -5065357,
     "Biên ròng −5.225,22 lần, thanh toán hiện hành 37,88 lần.",
     "Doanh thu 1.250 USD từ tư vấn, trong khi chi nghiên cứu và phát triển 4,33 triệu USD. Tài sản ngắn hạn 32,68 triệu USD so với nợ ngắn hạn 0,86 triệu USD."),
    ("0001493152-26-011616", "F-3 / F-4 / F-6", 1000, 19027, 8, -32145, -25268,
     "Biên ròng −4.018,13 lần.",
     "Bảng ghi 8 theo đơn vị nghìn USD, tức doanh thu 8.000 USD. Chi phí nghiên cứu và phát triển 19,85 triệu USD. Doanh thu rất nhỏ làm biên ròng có độ lớn cao."),
    ("0001104659-26-036214", "F-3 / F-4 / F-6", 1000, 44916, 642, -69897, -57615,
     "Nợ phải trả trên tài sản 3,13 lần.",
     "Nợ dài hạn 84,66 triệu USD đã lớn hơn tổng tài sản 44,92 triệu USD. Tổng nợ phải trả 140,38 triệu USD và vốn chủ âm 95,46 triệu USD khớp với nhau."),
    ("0001193125-26-119818", "91 / 92 / 94", 1000, 98726, 3477, -242026, -30244,
     "ROA −2,45 lần, tiền chiếm 90,40% tài sản.",
     "Tiền và tương đương tiền 89,25 triệu USD. Khoản lỗ 104,85 triệu USD do đánh giá lại nghĩa vụ theo đợt tài trợ được cộng lại khi tính dòng tiền kinh doanh."),
    ("0002007919-26-000006", "108 / 109 / 111", 1000, 146478, 1300, -140055, -129794,
     "ROE −17,52 lần, tiền chiếm 84,81% tài sản.",
     "Vốn chủ chỉ còn 7,99 triệu USD. Chi nghiên cứu và phát triển 113,03 triệu USD so với doanh thu phí cấp phép 1,30 triệu USD. Tiền và tương đương tiền 124,22 triệu USD."),
    ("0001193125-26-130483", "F-3 / F-4 / F-7", 1000, 15772, 15230, -28755, -28946,
     "Nợ phải trả trên tài sản 5,89 lần.",
     "Riêng nghĩa vụ tài trợ gắn với doanh thu đã là 47,70 triệu USD. Tổng nợ phải trả 92,96 triệu USD, tài sản 15,77 triệu USD và vốn chủ âm 77,19 triệu USD."),
    ("0001213900-26-036370", "F-4 / F-5 / F-7", 1000, 32351, 50, -45933, -22582,
     "Biên ròng −918,66 lần.",
     "Doanh thu 50 nghìn USD. Chi phí nghiên cứu và phát triển 20,66 triệu USD, cộng thêm khoản giảm giá trị tài sản nghiên cứu dở dang 16,51 triệu USD."),
]


def compare(row, pages, multiplier, values):
    result = {k: row[k] for k in ["name", "cik", "adsh", "period", "filing_url"]}
    result.update(pages=pages, usd_per_unit=multiplier)
    differences = []
    for metric, observed in zip(["assets", "revenue", "net_income", "operating_cf"], values):
        delta = row[metric] - multiplier * observed
        result[f"{metric}_10k"] = observed
        result[f"{metric}_usd"] = row[metric]
        differences.append(abs(delta))
    result["max_abs_diff_usd"] = max(differences)
    result["n_correct"] = sum(d == 0 for d in differences)
    if result["n_correct"] != len(values):
        raise ValueError(f"Cần xem lại {row.name} với {row.filing_url}: {differences}")
    return result


def verify_long_table(data):
    facts = pd.read_csv(DATA / "facts.csv.gz")
    mapping = pd.read_csv(DATA / "mapping.csv")
    f = facts.merge(mapping, on=["metric", "tag"], validate="m:1", how="left")
    if f.duplicated(["adsh", "metric"]).any() or not f.qtrs.eq(f.expected).all():
        raise ValueError("Trùng chỉ tiêu hoặc sai độ dài kỳ")
    if not f.ddate.eq(f.adsh.map(data.period)).all():
        raise ValueError("Có ngày không khớp giữa SUB và NUM")
    wide = facts.pivot(index="adsh", columns="metric", values="value")
    pd.testing.assert_frame_equal(
        wide.reindex(index=data.index), data[wide.columns], check_names=False, check_exact=True
    )
    print(f"{len(data):,} CIK, {len(facts):,} giá trị đúng kỳ và khớp giữa bảng dài và bảng rộng.")


def main():
    data = pd.read_csv(DATA / "companies.csv").set_index("adsh", drop=False)
    if not data.index.is_unique:
        raise ValueError("Trùng mã hồ sơ adsh")
    if not data.cik.is_unique:
        raise ValueError("Trùng doanh nghiệp")
    verify_long_table(data)
    checks = []
    for key, date, pages, *values in SAMPLE:
        result = compare(data.loc[key], pages, 1_000_000, values)
        result["fiscal_end_10k"] = date
        checks.append(result)
    pd.DataFrame(checks).to_csv(DATA / "checks.csv", index=False)
    print("Khớp 9/9 số liệu mẫu.")
    top = pd.read_csv(RESULTS / "outliers_top10.csv").sort_values("rank")
    if list(top.adsh) != [case[0] for case in CASES]:
        raise ValueError("Danh sách ngoại lai đã thay đổi. Đọc lại 10-K trước khi cập nhật CASES.")
    reviewed = []
    for i, (key, pages, unit, a, r, n, cf, signal, why) in enumerate(CASES, 1):
        result = compare(data.loc[key], pages, unit, [a, r, n, cf])
        reviewed.append(dict(rank=i, **result, signal=signal, explanation=why,
                             classification="Đặc thù tài chính", confirmed_data_error=0))
    pd.DataFrame(reviewed).to_csv(RESULTS / "outlier_checks.csv", index=False)
    print("Khớp 40/40 số liệu trong 10 hồ sơ ngoại lai.")


if __name__ == "__main__":
    main()
