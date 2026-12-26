# DM26-09 · Nguồn dữ liệu và cách dựng bảng doanh nghiệp

[Quay lại README](../README.md) · [Notebook có kết quả](../notebooks/DM26-09.ipynb) · [Mã dựng dữ liệu](../src/build.py)

## Đọc phần này như người mới bắt đầu

Nếu chưa biết báo cáo tài chính, hãy học [bài ôn vấn đáp từ số 0](../ON_VAN_DAP_1.md) trước, đặc biệt chương 2 (tài sản, nợ, lãi, dòng tiền), chương 3 (từ hồ sơ đến bảng) và chương 4 (lọc mẫu). Tài liệu này là bản tham chiếu kỹ thuật: nơi tìm nguồn và kiểm tra một con số, không cần học thuộc mọi tên cột.

Ví dụ: muốn biết vì sao ROA của Apple khoảng 31,18%, ta không bắt đầu từ thuật toán. Ta bắt đầu từ mã CIK 320193, tìm hồ sơ ADSH tương ứng, tìm giá trị tài sản và lợi nhuận ròng đúng kỳ, quy đổi cùng đơn vị rồi chia. Sau đó mới đi đến các bước điền thiếu, chặn, chuẩn hóa và phân cụm.

| Bạn muốn biết gì? | Mở tệp nào? | Cách đọc |
|---|---|---|
| Một doanh nghiệp có số tiền gốc nào? | [companies.csv](../data/companies.csv) | Một dòng mỗi CIK; các khoản tiền bằng USD, không phải tỷ số. |
| Số đó đến từ tag XBRL nào? | [facts.csv.gz](../data/facts.csv.gz) | Nhiều dòng mỗi ADSH; tìm đúng metric, tag, version, kỳ và giá trị. |
| Máy ưu tiên tên khoản mục nào? | [mapping.csv](../data/mapping.csv) | Đọc metric và priority; số ưu tiên nhỏ hơn được chọn trước. |
| Bao nhiêu dữ liệu đi qua bước trích xuất? | [data/flow.csv](../data/flow.csv) | Đếm theo quý và loại dòng/hồ sơ; không nhầm với số công ty được phân cụm. |
| Bao nhiêu doanh nghiệp có từng khoản mục? | [coverage.csv](../data/coverage.csv) | Ô thiếu là chưa có giá trị phù hợp với quy tắc lọc, không mặc định bằng 0. |
| Bao nhiêu công ty vào mẫu học? | [results/flow.csv](../results/flow.csv) | Còn 2.738 phi tài chính sau điều kiện SIC, tài sản và ít nhất 8/10 tỷ số. |
| Tỷ số và nhãn của từng công ty? | [assignments.csv](../results/assignments.csv) | Tỷ số gốc, split và nhãn đã gán; không phải bảng đầu vào chuẩn hóa. |

**18 khoản mục khác 10 tỷ số:** 18 khoản mục là các con số tiền tệ được trích. 10 tỷ số là các phép chia dùng một phần trong 18 khoản mục để so sánh doanh nghiệp. Chỉ 78/5.478 công ty đủ cả 18 khoản mục không mâu thuẫn với việc 2.738 công ty đạt bộ lọc mẫu chính: mỗi mẫu chính chỉ cần tính được ít nhất 8/10 tỷ số, cùng các điều kiện khác. Thiếu chi phí lãi chẳng hạn không làm mất một tỷ số nào trong 10 công thức hiện tại.

**Nhớ ba lớp dữ liệu:** số gốc để truy chứng từ → tỷ số gốc để diễn giải tài chính → vector đã điền/chặn/chuẩn hóa để máy học. Xem [chương 5 của bài ôn](../ON_VAN_DAP_1.md#5-máy-học-từ-phần-nào-và-ta-làm-sạch-ra-sao) để tự tính từng bước và kiểm tra ví dụ Apple.

## 1. Nguồn, quyền truy cập và phiên bản

| Hạng mục | Chi tiết |
|---|---|
| Bộ gốc | [SEC Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets), trích từ báo cáo XBRL trên EDGAR. [Định nghĩa từng trường](https://www.sec.gov/files/financial-statement-data-sets.pdf). |
| Phạm vi | Bốn quý **nộp hồ sơ** 2025 Q4, 2026 Q1, 2026 Q2, 2026 Q3. Các báo cáo có thể kết thúc năm tài chính vào những ngày khác nhau. |
| Bản thực dùng | Tải ngày **23/12/2026 (GMT+7)**. Máy chủ SEC từ chối yêu cầu tải ZIP trực tiếp (HTTP 403). Dữ liệu thực nghiệm lấy từ [syncster-data/economic-data trên Hugging Face](https://huggingface.co/datasets/syncster-data/economic-data/tree/10990903244941e14a354db9882057f32968a2a7/sec/financial_statements), phiên bản `10990903244941e14a354db9882057f32968a2a7`. |
| Tệp | Mỗi quý gồm SUB, NUM, TAG, PRE. Tổng cộng 16 tệp Parquet, 190.826.560 byte. [Tên, số byte và SHA-256](../data/mirror_hashes.csv) ghi nhận từng tệp. |
| Quyền sử dụng | SEC mở truy cập công khai, có tuyên bố miễn trừ và không nêu giấy phép riêng trên trang bộ dữ liệu. [Kho bản sao](https://huggingface.co/datasets/syncster-data/economic-data) ghi `license: other`. Nên đọc điều kiện của từng nguồn trước khi tái phân phối. Repo chỉ chứa phần trích phục vụ phân tích cùng kết quả. |

Bản sao do bên thứ ba chuyển đổi sang Parquet. Kiểm tra SHA-256 chỉ xác nhận đúng phiên bản đã dùng. Chưa đối chiếu toàn bộ 16 bảng với ZIP gốc. SEC cũng lưu ý bộ dữ liệu có thể thiếu thông tin hoặc có sai sót khi trích xuất. Khi cần xác minh, xem báo cáo gốc qua `filing_url`.

## 2. Cách dựng lại

Chạy từ thư mục dự án sau khi cài [môi trường](../README.md). Người dùng dữ liệu đi kèm có thể bỏ qua mục này.

### A. Dựng đúng phiên bản đã phân tích

```sh
python src/build.py --source mirror --raw data/raw --out data
python -m src.analysis.pipeline
python src/verify_sec.py
python -m unittest discover -s tests -v
```

1. Script lấy tệp theo đường dẫn `sec/financial_statements/<bảng>/<quý>.parquet`, lưu cục bộ với tên `<quý>-<bảng>.parquet`. Nếu đã có tệp, script vẫn kiểm tra SHA-256. Khi gặp sai mã, kiểm tra phiên bản và tải lại tệp bị lỗi.
2. Đọc từng đợt 200.000 dòng, lọc và nối trong từng quý. Trên máy kiểm tra, bước dựng bảng từ 16 tệp đã có sẵn mất khoảng 4 giây. Tải lần đầu phụ thuộc tốc độ mạng và có khoảng nghỉ giữa các yêu cầu.
3. Lệnh ghi lại năm tệp `companies.csv`, `facts.csv.gz`, `mapping.csv`, `coverage.csv`, `flow.csv`. Muốn so sánh với bản bàn giao mà vẫn giữ nguyên năm tệp này, thay `--out data` bằng `--out data/raw/rebuilt` và chỉ chạy lệnh đầu. Hai lệnh phân tích và kiểm tra luôn đọc `data/`.
4. Giữ `data/raw/` ở máy cá nhân. Nếu thứ tự mười ngoại lai thay đổi, script đối chiếu dừng để yêu cầu đọc lại hồ sơ phù hợp.

### B. Đối chiếu với ZIP chính thức nếu truy cập được

Mở trang SEC hoặc tải từng tệp [2025 Q4](https://www.sec.gov/files/dera/data/financial-statement-data-sets/2025q4.zip), [2026 Q1](https://www.sec.gov/files/dera/data/financial-statement-data-sets/2026q1.zip), [2026 Q2](https://www.sec.gov/files/dera/data/financial-statement-data-sets/2026q2.zip) và [2026 Q3](https://www.sec.gov/files/dera/data/financial-statement-data-sets/2026q3.zip) vào `data/raw/`, giữ tên gốc. Mỗi ZIP chứa `sub.txt`, `num.txt`, `tag.txt`, `pre.txt` phân tách bằng tab.

```sh
python src/build.py --source sec --raw data/raw --out data/raw/sec_check
```

Nếu thiếu ZIP, lệnh trên có thể tải tuần tự khi đã đặt biến môi trường `SEC_USER_AGENT` chứa tên nhóm và email liên hệ thật theo [chính sách truy cập EDGAR](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data). Script chờ một giây trước mỗi lượt tải và dừng nếu máy chủ từ chối. Khi bị chặn, dừng yêu cầu và dùng bản trích đi kèm hoặc phương án A. Cách đọc ZIP đã được kiểm thử với tệp mô phỏng. Chưa xác nhận tải thành công bốn ZIP thật từ môi trường làm bài.

## 3. Quan hệ bảng và bộ lọc

```text
SUB  ───── adsh ──────▶ NUM
                         │
                  adsh, tag, version
                         │
                         ▼
TAG ── tag, version ──▶ PRE đã chọn báo cáo phù hợp
```

| Bảng | Vai trò, trường và bộ lọc |
|---|---|
| SUB | `adsh` định danh lần nộp, `cik` định danh doanh nghiệp, `sic` mã ngành, `filed` ngày nộp, `period` cuối kỳ đã làm tròn, `instance` hỗ trợ dựng liên kết EDGAR. Chỉ giữ `form=10-K`, `fp=FY`, `period` gồm tám chữ số. Loại 10-K/A. |
| TAG | Danh mục theo `tag, version`. Chỉ giữ phiên bản `us-gaap/`, `custom=0`, `abstract=0`, `datatype=monetary`. `iord=I` cho số dư, `D` cho dòng trong kỳ. |
| PRE | Vị trí chỉ tiêu trên báo cáo. Chọn `inpth=0`. Số dư lấy từ bảng cân đối (BS), dòng tiền hoạt động và chi đầu tư từ lưu chuyển tiền tệ (CF), các dòng khác từ báo cáo kết quả (IS) hoặc thu nhập toàn diện (CI). Ưu tiên IS nếu cả hai cùng có. Rút về một dòng mỗi `adsh, tag, version` trước khi nối NUM. |
| NUM | Giá trị `value` bằng USD, `coreg` và `segments` trống để loại số liệu của bên đồng đăng ký hoặc phân đoạn. Yêu cầu `ddate=period`, `qtrs=0` với số dư hoặc `qtrs=4` với dòng năm. Bỏ giá trị không đọc được và nhóm khóa có số liệu mâu thuẫn. |

Dùng [bảng ánh xạ](../data/mapping.csv) để chọn tag có `priority` nhỏ nhất cho mỗi `adsh, metric`. Không cộng các tag cùng nghĩa. Một số tag gần nghĩa có phạm vi kế toán khác nhau, chẳng hạn vốn chủ bao gồm hoặc loại trừ lợi ích không kiểm soát. Có thể truy vết tên và phiên bản tag thực chọn trong [facts.csv.gz](../data/facts.csv.gz).

Sau khi ghép bốn quý, giữ hồ sơ có `period` mới nhất mỗi CIK, nếu hòa thì chọn `filed` rồi `adsh` lớn nhất. Xoay bảng giá trị theo `adsh × metric`, nối trái với SUB để giữ cả doanh nghiệp không có giá trị phù hợp.

| Bước | Số lượng | Đơn vị |
|---|---:|---|
| Đọc bốn quý | 26.703 SUB, 15.037.982 NUM, 357.303 TAG, 2.969.140 PRE | Dòng đầu vào |
| Lọc 10-K và 10-K cả năm | 5.529 → 5.528 | Hồ sơ |
| NUM với tag trong danh sách và hồ sơ hợp lệ | 546.080 | Dòng |
| Giữ USD, hợp nhất, khớp ngày | 74.888 | Dòng |
| Lọc kỳ, TAG, PRE và giá trị | 71.995 | Dòng, không có dòng xung đột |
| Chọn tag cho từng chỉ tiêu | 69.021 | Giá trị trước chọn CIK |
| Giữ một hồ sơ mỗi CIK | 68.381 | Giá trị của 5.478 hồ sơ, gồm 39 hồ sơ không có giá trị phù hợp |

Xem [lưu lượng từng quý](../data/flow.csv), [độ phủ theo khoản mục](../data/coverage.csv) và [phân phối số khoản mục](../results/item_counts.csv). 78/5.478 doanh nghiệp có đủ 18 chỉ tiêu. Khoản mục khuyết được giữ trống.

## 4. Từ điển 18 khoản mục và 10 tỷ số

Các cột tiền tệ trong [companies.csv](../data/companies.csv) dùng **USD**. Ngày ở dạng YYYYMMDD. `quarter` là quý của bộ SEC, `name` là tên trên hồ sơ và `filing_url` là đường dẫn 10-K. Đọc `adsh` như văn bản để giữ số 0 đầu. Mã SIC hai chữ số bằng phần nguyên của `sic / 100`.

| Cột thời điểm, qtrs = 0 | Ý nghĩa | Cột cả năm, qtrs = 4 | Ý nghĩa |
|---|---|---|---|
| `assets` | Tổng tài sản | `revenue` | Doanh thu |
| `liabilities` | Tổng nợ phải trả | `net_income` | Lãi hoặc lỗ ròng |
| `equity` | Vốn chủ sở hữu | `operating_income` | Lợi nhuận hoạt động |
| `assets_current` | Tài sản ngắn hạn | `operating_cf` | Dòng tiền thuần từ hoạt động kinh doanh |
| `liabilities_current` | Nợ ngắn hạn | `gross_profit` | Lợi nhuận gộp |
| `cash` | Tiền và tương đương tiền hoặc tiền | `cost_revenue` | Giá vốn |
| `inventory` | Hàng tồn kho thuần | `capex` | Tiền chi mua tài sản cố định hữu hình |
| `ppe` | Tài sản cố định hữu hình thuần | `interest_expense` | Chi phí lãi |
| `receivables` | Phải thu ngắn hạn thuần | | |
| `retained_earnings` | Lợi nhuận giữ lại hoặc lỗ lũy kế | | |

| Tỷ số | Công thức theo cột | Dùng cho nhánh tài chính |
|---|---|---|
| `roa` | net_income / assets | Có |
| `roe` | net_income / equity | Có |
| `margin` | net_income / revenue | |
| `current` | assets_current / liabilities_current | |
| `leverage` | liabilities / assets | Có |
| `turnover` | revenue / assets | |
| `cash_share` | cash / assets | Có |
| `ppe_share` | ppe / assets | |
| `cfo_share` | operating_cf / assets | Có |
| `inventory_share` | inventory / assets | |

Mẫu số không dương hoặc thiếu làm tỷ số không xác định. Các số dư dùng giá trị cuối kỳ. Giữ SIC từ 0100 đến 9999, tách nhóm 6000–6799, lọc tài sản từ 10 triệu USD và yêu cầu quan sát ít nhất 80% tỷ số tương ứng. Xem [mẫu chính](../results/flow.csv) và [mẫu tài chính](../results/fin_flow.csv).

## 5. Kiểm tra nguồn

[Script đối chiếu](../src/verify_sec.py) kiểm tra khóa, kỳ và sự khớp nhau của bảng dài với bảng rộng. Sau đó so tiền trong bảng rộng với số đã đọc từ báo cáo nhân hệ số `usd_per_unit`. Tên trường đuôi `_10k` biểu thị đơn vị trên báo cáo, `_usd` là số sau trích xuất. Ngày báo cáo trong SUB/NUM được làm tròn về cuối tháng gần nhất.

- [Apple, Microsoft, NVIDIA](../data/checks.csv) có 9 giá trị đối chiếu gồm tài sản, doanh thu và lợi nhuận. Ví dụ [Apple 10-K](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) kết thúc năm 27/09/2025 còn `period` là 30/09/2025.
- [Mười ngoại lai](../results/outlier_checks.csv) bổ sung dòng tiền hoạt động. Mỗi dòng ghi liên kết, trang theo thứ tự BS/IS/CF, hệ số đơn vị, mức sai khác lớn nhất, tín hiệu và diễn giải. Mức khớp 40/40 chỉ áp dụng cho các con số đã đối chiếu.
- [Kiểm thử](../tests/test_sec.py) dùng thêm một ZIP nhỏ có chủ ý cài các trường hợp sai đơn vị, kỳ, phân đoạn, hồ sơ sửa đổi, tag thay thế và giá trị xung đột để kiểm tra quy tắc lọc.
