# DM26-09 — Học từ dữ liệu đến kết quả

## 0. Đề tài làm gì và kết quả dùng để làm gì?

**Mục tiêu:** từ báo cáo tài chính của hàng nghìn doanh nghiệp, tìm những doanh nghiệp có đặc điểm tài chính giống nhau để nhà phân tích có thể so sánh và chọn nhóm cần xem xét kỹ hơn.

Ví dụ hai công ty cùng sản xuất thuốc: một công ty lỗ, chi tiền nhiều hơn thu từ kinh doanh, công ty còn lại có lãi và tạo được tiền. Nếu chỉ nhìn mã ngành, cả hai giống nhau. Nếu nhìn tài chính, chúng rất khác. Thuật toán phân cụm (clustering) tự tìm những nhóm dựa trên mười tỷ số, không cần người dạy trước nhóm nào là tốt hay xấu.

### Gom cụm xong thu được gì?

Đây là kết quả thật của thuật toán phân cụm theo tâm trung bình (K-means) trên 2.738 doanh nghiệp phi tài chính. Các tỷ số là trung vị (giá trị giữa khi sắp xếp) của dữ liệu quan sát được trong mỗi cụm.

| Đặc điểm | Cụm 1: lỗ sâu, nhiều tiền mặt | Cụm 2: dòng tiền dương, vòng quay cao hơn |
|---|---:|---:|
| Số doanh nghiệp | 535 | 2.203 |
| Lợi nhuận trên tài sản | -44,60% | +2,78% |
| Lợi nhuận trên vốn chủ | -74,58% | +7,61% |
| Biên lợi nhuận ròng | -275,29% | +3,43% |
| Tỷ số thanh toán hiện hành | 4,726 lần | 1,662 lần |
| Nợ phải trả trên tài sản | 34,68% | 55,99% |
| Vòng quay tài sản | 0,157 lần | 0,734 lần |
| Tỷ trọng tiền | 28,09% | 7,87% |
| Tỷ trọng tài sản cố định hữu hình | 2,45% | 10,48% |
| Dòng tiền kinh doanh trên tài sản | -29,77% | +7,98% |
| Tỷ trọng hàng tồn kho | 4,38% | 9,95% |

Nguồn: [bảng hồ sơ cụm thật](results/profiles.csv).

Cụm 1 có đặc điểm điển hình là lỗ và dòng tiền kinh doanh âm, dù giữ tỷ trọng tiền cao. Cụm 2 điển hình có lãi và dòng tiền dương hơn, nhưng tỷ lệ nợ trên tài sản cũng cao hơn. Không phải mọi công ty trong một cụm đều có các đặc điểm này. Tiền mặt có thể đến từ vốn góp hoặc vay, không nhất thiết từ kinh doanh.

### Vậy có phải phân nhóm phá sản và không phá sản?

**Không.** Dữ liệu chỉ gồm báo cáo tài chính một kỳ và mã ngành, không có nhãn phá sản hoặc kết quả tương lai. Phân cụm tìm nhóm tương đồng, không dự đoán phá sản. Muốn dự đoán phá sản cần dữ liệu lịch sử, nhãn phá sản trong một khoảng thời gian xác định và một quy trình đánh giá dự báo riêng.

### Ai dùng và dùng như thế nào?

- Nhà phân tích: tìm công ty có hồ sơ tài chính tương đồng để so sánh, kể cả khác ngành.
- Kiểm toán viên hoặc người giám sát: ưu tiên đọc hồ sơ của nhóm có dấu hiệu lỗ sâu, dòng tiền âm; không coi nhãn cụm là kết luận sai phạm.
- Nhà nghiên cứu: kiểm tra mức trùng giữa nhóm tài chính và ngành nghề, xem ngành nào có nhiều kiểu hồ sơ tài chính.

Ví dụ thật: trong 431 doanh nghiệp ngành hóa chất và sản phẩm liên quan (mã ngành 28), 212 thuộc cụm 1 và 219 thuộc cụm 2. Lợi nhuận trên tài sản trung vị của hai nhóm trong cùng ngành này lần lượt là -43,85% và +1,45%. Vì vậy, chọn công ty đối chiếu chỉ dựa vào ngành có thể bỏ qua khác biệt tài chính lớn.

**Bài toán gồm ba việc:** (1) tạo dữ liệu tài chính đủ để so sánh, (2) tìm nhóm doanh nghiệp tương đồng, (3) đọc đặc điểm từng nhóm và kiểm tra chúng có trùng ngành hay không. Không phải hệ thống chấm điểm tốt/xấu, không dự báo giá cổ phiếu hay phá sản.

## 1. Dữ liệu của chúng ta

| Câu hỏi | Trả lời |
|---|---|
| Lấy từ đâu? | [SEC Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) của cơ quan quản lý chứng khoán Hoa Kỳ. EDGAR là hệ thống công bố hồ sơ. |
| Dữ liệu gì? | 10-K (báo cáo năm của doanh nghiệp), có XBRL (nhãn máy đọc được gắn với các khoản mục báo cáo). |
| Thời gian? | Bốn quý **nộp hồ sơ**: Q4/2025, Q1–Q3/2026; ngày nộp thực tế 01/10/2025–30/09/2026. |
| Kỳ tài chính? | Trong 5.478 dòng: 31/03/2023–31/07/2026 theo trường period. Mẫu chính: 31/12/2024–31/07/2026. Không phải bốn quý doanh thu liên tiếp. |
| Ngày tải? | 23/12/2026. SEC trả HTTP 403 (từ chối truy cập trực tiếp); dùng [bản sao cố định](https://huggingface.co/datasets/syncster-data/economic-data/tree/10990903244941e14a354db9882057f32968a2a7/sec/financial_statements). |
| Bao nhiêu dữ liệu? | 5.478 doanh nghiệp, mỗi doanh nghiệp một báo cáo được chọn; 18 khoản mục tiền tệ, 8 cột nhận diện/nguồn. |
| Dùng được không? | SEC công khai dữ liệu, có tuyên bố miễn trừ, không nêu giấy phép riêng; bản sao ghi license: other. Chưa đối chiếu toàn bộ ZIP gốc hoặc xác minh từng công ty còn niêm yết. |

**Một hàng là một doanh nghiệp**, không phải một giao dịch hay một ngày. Cột là thông tin về doanh nghiệp. Mọi khoản tiền trong CSV (tệp bảng phân tách bằng dấu phẩy) dùng USD.

Mở [companies.csv](data/companies.csv). Đây là ba khoản mục thật của Apple, hiển thị theo triệu USD cho dễ đọc:

| Tên | Mã doanh nghiệp | Mã ngành | Tài sản | Doanh thu | Lãi ròng |
|---|---:|---:|---:|---:|---:|
| Apple | 320193 | 3571 | 359.241 | 416.161 | 112.010 |

Mã doanh nghiệp (CIK) giống mã sinh viên. Mã ngành (SIC) giống ngành học; nhiều công ty có thể cùng ngành. Mã hồ sơ (ADSH) phân biệt từng lần nộp báo cáo. Các cột còn lại: kỳ báo cáo (period), ngày nộp (filed), quý nộp (quarter), tên (name), đường dẫn báo cáo gốc (filing_url).

### 1.1. 18 khoản mục gốc: đọc hiểu từng cột

Ví dụ một quán có 100 triệu tài sản, 60 triệu nợ, 40 triệu vốn chủ. Bán được 80 triệu, cuối cùng lãi 4 triệu. Tài sản là nguồn lực quán có; nợ là nghĩa vụ phải trả; vốn chủ là phần còn lại. **Tài sản = nợ + vốn chủ** trong ví dụ đơn giản.

| Khoản mục tiếng Việt | Cột trong dữ liệu | Giải thích |
|---|---|
| Tổng tài sản | `assets` | tiền, hàng, máy móc, tiền khách còn nợ… |
| Tổng nợ phải trả | `liabilities` | vay, nợ nhà cung cấp và các nghĩa vụ khác. |
| Vốn chủ sở hữu | `equity` | phần còn lại sau khi trừ nợ. |
| Tài sản ngắn hạn | `assets_current` | dự kiến sử dụng/thu hồi trong chu kỳ hoạt động hoặc khoảng một năm. |
| Nợ ngắn hạn | `liabilities_current` | nghĩa vụ đến hạn trong chu kỳ hoạt động hoặc khoảng một năm. |
| Tiền và tương đương tiền | `cash` | nguồn tiền có tính thanh khoản cao. |
| Hàng tồn kho | `inventory` | hàng/nguyên liệu chưa bán hoặc chưa dùng. |
| Tài sản cố định hữu hình ròng | `ppe` | máy móc, nhà xưởng sau khấu hao và điều chỉnh. |
| Khoản phải thu | `receivables` | tiền khách/bên khác còn nợ. |
| Lợi nhuận giữ lại | `retained_earnings` | Lợi nhuận giữ lại hoặc lỗ lũy kế; không phải tiền mặt riêng. |
| Doanh thu | `revenue` | giá trị hàng/dịch vụ đã bán, chưa trừ chi phí. |
| Lợi nhuận ròng | `net_income` | phần còn lại sau chi phí và thuế. |
| Lợi nhuận hoạt động | `operating_income` | lãi từ hoạt động kinh doanh trước các khoản ngoài hoạt động phù hợp. |
| Dòng tiền kinh doanh | `operating_cf` | tiền thực vào trừ tiền thực ra từ hoạt động kinh doanh. |
| Lợi nhuận gộp | `gross_profit` | doanh thu trừ giá vốn. |
| Giá vốn | `cost_revenue` | chi phí gắn trực tiếp với hàng/dịch vụ bán ra. |
| Chi đầu tư | `capex` | Chi đầu tư tài sản dài hạn, ví dụ mua máy móc. |
| Chi phí lãi vay | `interest_expense` | Chi phí lãi vay. |

10 khoản đầu trong bảng trên là số dư tại cuối kỳ (qtrs=0); 8 khoản cuối là số trong năm (qtrs=4). Ví dụ bán chịu 10 triệu, trả 6 triệu chi phí bằng tiền: lãi 4 triệu nhưng dòng tiền kinh doanh âm 6 triệu nếu chưa thu được tiền khách. Vì vậy lãi và dòng tiền kinh doanh không giống nhau.

### 1.2. Bốn bảng dữ liệu ban đầu (M1, M2)

| Bảng | Chứa gì? |
|---|---|
| Bảng hồ sơ nộp (SUB) | Ai nộp? Hồ sơ nào? Ngành gì? Kỳ nào? |
| Bảng giá trị số (NUM) | Khoản mục nào có bao nhiêu tiền, đơn vị và kỳ nào? |
| Bảng nhãn khoản mục (TAG) | Tên và ý nghĩa của chỉ tiêu, phiên bản định nghĩa. |
| Bảng vị trí trình bày (PRE) | Khoản mục nằm ở báo cáo nào? |

```mermaid
flowchart LR
 S["Hồ sơ nộp (SUB)"] -->|mã hồ sơ| N["Giá trị số (NUM)"]
 T["Nhãn khoản mục (TAG)"] -->|nhãn và phiên bản| R["Vị trí trình bày (PRE)"]
 R -->|mã hồ sơ, nhãn, phiên bản| N
 N --> P["Xoay bảng"]
 P --> C["Một dòng / doanh nghiệp"]
```

Lấy 10-K cả năm; bỏ bản sửa đổi 10-K/A; giữ USD, coreg (đơn vị đồng đăng ký) và segments (phân đoạn) rỗng để tránh nhầm phạm vi; ddate (ngày của giá trị) khớp period; qtrs=0 cho số dư, qtrs=4 cho dòng cả năm. Nối đúng tag và version để không nhân dòng; ưu tiên nhãn thay thế (ví dụ Revenues và RevenueFromContractWithCustomerExcludingAssessedTax), không cộng hai nhãn cùng nghĩa. Nếu một CIK nhiều hồ sơ, giữ kỳ mới nhất, hòa thì xét ngày nộp và ADSH.

**Xoay bảng (pivot)**: ban đầu Apple có nhiều dòng: tài sản 359.241, doanh thu 416.161, lợi nhuận ròng 112.010. Xoay chúng thành ba cột trên một dòng Apple. [Code dựng bảng](src/build.py), [bảng ánh xạ tag](data/mapping.csv), [đối chiếu Apple, Microsoft, NVIDIA: 9/9 giá trị](data/checks.csv).

### 1.3. Mười đặc trưng tài chính của mô hình

**Tại sao không dùng số tiền trực tiếp?** Quán A lãi 4 trên 100 tài sản, quán B lãi 20 trên 1.000 tài sản. B lãi nhiều tiền hơn nhưng A sinh lời trên tài sản cao hơn: 4% so với 2%. Chia để so tương đối, giảm ảnh hưởng quy mô.

Dùng một quán giả định: tài sản 100, nợ 60, vốn chủ 40, doanh thu 80, lãi 4, tài sản ngắn hạn 30, nợ ngắn hạn 15, tiền 8, tài sản cố định hữu hình 25, dòng tiền kinh doanh 6, tồn kho 12. Đơn vị triệu đồng.

| Đặc trưng (tên trong code) | Công thức và tính tay | Đọc kết quả |
|---|---|---|
| Lợi nhuận trên tài sản (ROA) | 4/100 = 4% | Mỗi 100 tài sản tương ứng 4 lãi; âm là lỗ. |
| Lợi nhuận trên vốn chủ (ROE) | 4/40 = 10% | Mỗi 100 vốn chủ tương ứng 10 lãi; vốn chủ nhỏ làm tỷ số dễ rất lớn. |
| Biên lợi nhuận ròng (margin) | 4/80 = 5% | Bán 100 đồng, còn 5 đồng lãi. |
| Tỷ số thanh toán hiện hành (current) | 30/15 = 2 lần | Mỗi 1 đồng nợ ngắn hạn có 2 đồng tài sản ngắn hạn; chưa chắc trả ngay bằng tiền. |
| Nợ phải trả trên tài sản (leverage) | 60/100 = 60% | Nợ bằng 60% tài sản; trên 100% có thể do vốn chủ âm. |
| Vòng quay tài sản (turnover) | 80/100 = 0,8 lần | Mỗi 1 đồng tài sản tương ứng 0,8 đồng doanh thu năm. |
| Tỷ trọng tiền (cash_share) | 8/100 = 8% | 8% tài sản ở dạng tiền; không đồng nghĩa có lãi. |
| Tỷ trọng tài sản cố định hữu hình (ppe_share) | 25/100 = 25% | 25% tài sản là máy móc, thiết bị… theo giá trị còn lại. |
| Dòng tiền kinh doanh trên tài sản (cfo_share) | 6/100 = 6% | Hoạt động kinh doanh tạo tiền thuần bằng 6% tài sản; âm là chi nhiều hơn thu. |
| Tỷ trọng tồn kho (inventory_share) | 12/100 = 12% | 12% tài sản nằm trong tồn kho; thiếu dữ liệu không có nghĩa là 0. |

Mẫu số không dương hoặc thiếu → để trống tỷ số (trong code là NaN). Ví dụ lợi nhuận trên vốn chủ với vốn chủ âm có thể đổi dấu gây hiểu nhầm. Lợi nhuận trên tài sản, lợi nhuận trên vốn chủ và vòng quay tài sản ở bài dùng số dư cuối kỳ, không dùng bình quân đầu/cuối kỳ. Giá trị 0,04 trong máy đọc là 4%.

Apple thực tế: lợi nhuận trên tài sản = 112.010 / 359.241 = 31,18%. Mười số của Apple nằm trong [assignments.csv](results/assignments.csv), không phải dữ liệu giả. Tên, CIK, SIC không đưa vào thuật toán; SIC dùng lọc phạm vi và đối chiếu sau.

## 2. Lọc và chia dữ liệu

| Bước | Còn bao nhiêu? | Vì sao? |
|---|---:|---|
| Một báo cáo mỗi doanh nghiệp | 5.478 | Không lặp doanh nghiệp |
| Mã ngành hợp lệ | 5.304 | Có mã ngành để đối chiếu |
| Tách doanh nghiệp tài chính | 3.842 | Ngân hàng có cấu trúc tài sản/nợ khác nhà sản xuất |
| Tài sản ≥ 10 triệu USD | 3.225 | Thu gọn phạm vi, theo gợi ý đề |
| Có ít nhất 8/10 tỷ số | 2.738 | Không điền quá nhiều đặc trưng thiếu |

Trong 5.478 công ty, 78 đủ cả 18 khoản mục; 2.065 có ít nhất 15/18. Mẫu chính dùng ngưỡng đủ **tỷ số**, không phải ngưỡng 15/18 khoản mục. Trong 2.738 dòng, 1.813 cũng đạt 15/18; khác biệt cần nêu với cô vì đề cương gợi ý đủ ≥80% chỉ tiêu gốc. Chưa chạy lại mô hình với ngưỡng này. [Luồng lọc](results/flow.csv).

Chia 1.642 doanh nghiệp vào tập huấn luyện (train), 548 vào tập chọn cấu hình (dev), 548 vào tập kiểm tra cuối (test). Mã khởi tạo ngẫu nhiên 42 giúp chia lại giống nhau. Không dùng tập kiểm tra để học cách chuẩn hóa hay chọn số cụm. Một doanh nghiệp chỉ nằm một tập.

## 3. Khám phá dữ liệu — dữ liệu đang có vấn đề gì?

Khám phá dữ liệu (EDA) là xem dữ liệu thật trước khi mô hình học. Không chỉ vẽ biểu đồ: mỗi hình phải dẫn tới nhận định hoặc quyết định.

| Hình thật | Phát hiện | Quyết định |
|---|---|---|
| [01 — Độ phủ 18 khoản mục](results/figures/01_coverage.png) | Tồn kho có dữ liệu ở 37,62% trong 5.478 công ty; đủ 18 chỉ tiêu chỉ 1,42%. | Không yêu cầu đủ cả 18; báo cáo rõ quy tắc lọc. |
| [02 — Thiếu 10 tỷ số](results/figures/02_missing.png) | Tồn kho thiếu 569/1.642 trên tập huấn luyện. | Điền trung vị tập huấn luyện, không tự coi thiếu là 0. |
| [03 — Đuôi phân phối](results/figures/03_tails.png) | Biên lợi nhuận ròng thấp nhất -13.490,28 lần, do có trường hợp doanh thu cực nhỏ. | Chặn đuôi khi phân cụm; giữ giá trị gốc để rà ngoại lai. |
| [04 — Lợi nhuận trên tài sản theo ngành](results/figures/04_sector.png) | Ngành hóa chất và sản phẩm liên quan (mã 28) có lợi nhuận trên tài sản trung vị -13,73%, ngành máy móc và thiết bị (mã 35) +4,42%; trong ngành vẫn phân tán. | Không dùng ngành làm đặc trưng, kiểm tra mức trùng sau phân cụm. |
| [05 — Tương quan Spearman](results/figures/05_correlation.png) | Lợi nhuận trên tài sản tương quan với lợi nhuận trên vốn chủ 0,954, với biên lãi ròng 0,951. | Lưu ý thông tin sinh lời có thể bị tính lặp; không khẳng định các cột độc lập. |
| [06 — Phân tích thành phần chính (PCA)](results/figures/06_pca.png) | Hai trục đầu giữ 46,87% phương sai. | Dùng hai trục để vẽ; vẫn phân cụm bằng đủ 10 cột. |

Trung vị (median) là số giữa khi sắp xếp. Phương sai đo mức phân tán. Spearman đo việc thứ hạng hai cột tăng/giảm cùng nhau, không chứng minh nhân quả. Phân tích thành phần chính tìm các trục mới giữ nhiều độ biến thiên nhất để vẽ dữ liệu nhiều chiều.

Mở [Sổ tay khám phá dữ liệu (EDA) có bảng và hình](notebooks/KHAM_PHA_DU_LIEU_2.ipynb) hoặc [thống kê đủ 10 features](results/ratio_quality_train.csv).

## 4. Tiền xử lý: biến dữ liệu gốc thành số máy dùng

| Vấn đề | Cách xử lý | Ví dụ dễ hiểu |
|---|---|---|
| Giá trị thiếu | Điền giá trị thiếu (imputation) bằng median train | 1,2,100, trống → điền 2, không phải 0. |
| Số cực đoan | Chặn giá trị cực đoan (winsorization) tại P1/P99 train | Lợi nhuận trên tài sản -7,7498 → -1,6503 theo ngưỡng thực. Giữ dòng, không xóa công ty. |
| Thang đo khác nhau | Chuẩn hóa theo trung bình và độ lệch chuẩn (StandardScaler) | Trung bình 10, độ lệch chuẩn 2: (14-10)/2=2. |
| Thử cách khác | Chuẩn hóa theo trung vị và khoảng tứ phân vị (RobustScaler) | Median 9, Q1=7, Q3=11: (14-9)/(11-7)=1,25. |

P1/P99 là mốc phân vị 1%/99% của dữ liệu đã sắp xếp, không phải 1%/99% giá trị lớn nhất. Độ lệch chuẩn cho biết mức trải quanh trung bình. Q1/Q3 là mốc 25%/75%; hiệu Q3-Q1 là IQR (khoảng tứ phân vị).

**Vì sao chuẩn hóa?** Nếu lợi nhuận trên tài sản chênh 0,1 và tỷ số thanh toán hiện hành chênh 20, khoảng cách sẽ gần như do current quyết định. Chuẩn hóa đưa chúng về thang tương đối. Bài chọn StandardScaler làm cấu hình chính, vẫn chạy RobustScaler theo yêu cầu đề. Kết quả thử nghiệm ở mục 6 cho thấy sự khác biệt. Mọi mốc học từ tập huấn luyện, rồi áp dụng nguyên xi lên tập chọn cấu hình và tập kiểm tra.

Ví dụ thật Apple: Lợi nhuận trên tài sản gốc 0,3118, sau chặn không đổi; trung bình tập huấn luyện đã xử lý -0,1020; độ lệch chuẩn 0,3212 → z = 1,2882. z không phải lợi nhuận trên tài sản 128,82% mà là vị trí so với trung bình train. Lợi nhuận trên vốn chủ gốc 1,5191 bị chặn xuống 1,5054. Mô hình nhận vector (dãy 10 số) đã xử lý. [Code](src/analysis/prepare.py).

## 5. Thuật toán và cách đánh giá

**Phân cụm theo tâm trung bình (K-means):** ví dụ có 1,2,8,9, chọn k=2 (hai cụm). Tâm ban đầu 1 và 9. Gán mỗi số về tâm gần nhất: {1,2}, {8,9}. Tính tâm mới 1,5 và 8,5. Lặp đến khi ổn định. Với hai tọa độ, khoảng cách Euclid là căn tổng bình phương độ chênh; máy làm tương tự với 10 chiều. Mục tiêu giảm tổng bình phương khoảng cách tới tâm. Thử 30 lần khởi tạo k-means++, tối đa 500 vòng.

**Phân cụm theo mô hình hỗn hợp Gaussian (GMM):** thay vì chỉ nhìn tâm gần, mô hình xét cả độ rộng, tỷ trọng của nhóm. Bước kỳ vọng (E-step) tính mức thuộc nhóm; bước tối đa hóa (M-step) cập nhật tâm, độ rộng và tỷ trọng dựa trên mức thuộc đó. Ví dụ mức phù hợp hai nhóm 0,12 và 0,08 → chia tổng 0,20 ra 60% và 40%, gán nhóm 60%. Lặp để tăng mức mô hình giải thích dữ liệu (likelihood). Bài dùng hiệp phương sai đường chéo, 10 khởi tạo, tối đa 500 vòng, reg_covar=0,00001 giúp tránh phương sai suy biến.

Cả hai thử k từ 2 đến 7 trên dev; cụm nhỏ nhất cần ≥5% trên tập huấn luyện và dev. Ưu tiên Silhouette cao rồi DB thấp, sau đó k nhỏ. Không chọn theo SIC hoặc test.

| Chỉ số | Đo gì? |
|---|---|
| Độ tách cụm (Silhouette) | a = khoảng cách trung bình tới nhóm mình, b = khoảng cách trung bình tới nhóm khác gần nhất. (b-a)/max(a,b). Gần 1 tốt hơn; không phải accuracy (độ chính xác). |
| Chỉ số độ tản so khoảng cách tâm (Davies–Bouldin, DB) | Cụm càng rộng, tâm càng gần, điểm càng lớn. Muốn thấp. |
| Chỉ số Rand hiệu chỉnh (ARI) | So hai cách chia theo cặp doanh nghiệp, trừ đồng thuận kỳ vọng ngẫu nhiên. 1 là trùng, gần 0 là gần ngẫu nhiên, có thể âm. |
| Thông tin tương hỗ chuẩn hóa (NMI) | Biết cụm giúp biết ngành đến mức nào, 0–1; không phải tỷ lệ dự đoán đúng ngành. |

## 6. Kết quả thực nghiệm — trả lời bốn câu hỏi

### Q1. Có các nhóm tài chính nào?

K-means và GMM đều chọn k=2 trên dev. Test 548 công ty:

| Mô hình | Silhouette ↑ | DB ↓ | ARI với SIC | NMI với SIC |
|---|---:|---:|---:|---:|
| K-means | 0,4357 | 1,5304 | 0,00205 | 0,06958 |
| GMM | 0,3498 | 1,8613 | 0,00160 | 0,05865 |

Mốc so sánh (baseline) là xáo nhãn ngẫu nhiên nhưng giữ cỡ cụm: Silhouette K-means gần 0 (-0,00055). Không phải kiểm định thống kê từ một lần xáo.

| Hồ sơ K-means (toàn mẫu) | C1 | C2 |
|---|---:|---:|
| Số doanh nghiệp | 535 | 2.203 |
| Lợi nhuận trên tài sản trung vị | -44,60% | +2,78% |
| Dòng tiền kinh doanh trên tài sản | -29,77% | +7,98% |
| Tiền/tài sản | 28,09% | 7,87% |
| Vòng quay tài sản | 0,157 | 0,734 |

C1: lỗ sâu, nhiều tiền mặt. C2: dòng tiền dương, vòng quay cao hơn. Tên dựa vào trung vị, không phải tất cả công ty cùng đặc điểm. GMM chia 802 và 1.936, lợi nhuận trên tài sản trung vị -33,09% và +3,07%. [Hồ sơ cụm](results/profiles.csv).

### Q2. Cụm có giống ngành không?

ARI gần 0 và NMI thấp: mức trùng toàn cục yếu, dù cụm có cấu trúc theo tỷ số tài chính. K-means: SIC 28 (ngành hóa chất và sản phẩm liên quan) có 212/219 công ty ở C1/C2; lợi nhuận trên tài sản trung vị -43,85% so với +1,45%. GMM: SIC 38 có 104/129. Đây là ngành phân tán nhất trong các ngành ≥30 công ty của từng mô hình.

Độ bất định (entropy) đo mức chia đều: hai cụm 50/50 cho 1, dồn một cụm cho 0. [Bảng chéo K-means](results/sic_KMeans.csv), [GMM](results/sic_GMM.csv). Kết luận: chọn công ty so sánh bằng ngành thôi chưa đủ.

### Q3. Ngoại lai có phải lỗi dữ liệu?

Rừng cô lập (Isolation Forest) chia ngẫu nhiên dữ liệu nhiều lần; số 100 trong {1,2,3,100} dễ bị tách riêng hơn. Dùng 400 cây, tối đa 256 mẫu/cây, chỉ train, điền thiếu nhưng không chặn đuôi. Xếp 10 hồ sơ cần kiểm tra, đối chiếu bốn khoản mục trên mỗi báo cáo EDGAR (tài sản, doanh thu, lãi, dòng tiền kinh doanh).

ADiTx có doanh thu 3.195 USD và lỗ 43,10 triệu USD: biên ròng rất âm do mẫu số nhỏ. Kết quả đã lưu: 40/40 giá trị khớp, 0/10 ca xác nhận lỗi dữ liệu. Không suy ra mọi dữ liệu đúng hoặc có/không gian lận. [Đủ 10 ca và link báo cáo](results/outlier_checks.csv).

### Q4. Xử lý dữ liệu ảnh hưởng cụm thế nào?

| K-means trên dev | Silhouette | Cụm nhỏ nhất |
|---|---:|---:|
| Chặn + StandardScaler | 0,3951 | 17,34% |
| Chặn + RobustScaler | 0,9664 | 1,46% (8 công ty) |
| Không chặn + StandardScaler | 0,4107 | 16,24% |
| Không chặn + RobustScaler | Không xác định | 0% (chỉ một nhãn) |

RobustScaler có điểm rất cao nhưng nhóm quá nhỏ, không thỏa ngưỡng 5%. Không kết luận chỉ nhìn điểm cao nhất. [Đủ 8 cấu hình K-means/GMM](results/sensitivity_dev.csv). Độ ổn định (stability): lấy lại 80% train, 20 lần, so nhãn trên cùng dev; ARI trung bình K-means 0,99335, GMM 0,92831. Không chứng minh ổn định qua các năm.

**Mở rộng:** 1.116 doanh nghiệp tài chính phân riêng bằng 5 tỷ số: lợi nhuận trên tài sản, lợi nhuận trên vốn chủ, nợ trên tài sản, tỷ trọng tiền, dòng tiền kinh doanh trên tài sản. K-means chia 62 và 1.054; không k nào đạt ngưỡng 5% cả train/dev, nên kết quả thăm dò. [Bảng kết quả](results/fin_profiles.csv).

## 7. Kết luận và cách bảo vệ

Câu trả lời ngắn: dùng 10 tỷ số từ báo cáo năm để tìm nhóm doanh nghiệp có cấu trúc tài chính tương tự; hai cụm có mức trùng ngành thấp. Nên dùng ngành kết hợp đặc điểm tài chính khi tìm công ty đối chiếu. Không suy ra nhân quả, phá sản hoặc chất lượng đầu tư tương lai; mẫu bị ảnh hưởng bởi ngưỡng lọc, dữ liệu thiếu, cách chuẩn hóa và chỉ xét một kỳ mỗi công ty.

| Cô hỏi | Trả lời bằng bản chất |
|---|---|
| Dữ liệu từ khi nào? | Hồ sơ nộp 01/10/2025–30/09/2026, không phải báo cáo bốn quý; mỗi công ty một kỳ tài chính. |
| qtrs=0/4? | 0 là số dư tại một thời điểm, 4 là giá trị của cả năm. |
| Vì sao dùng 10 đặc trưng? | Đo khả năng sinh lời, tài trợ, thanh khoản, hiệu suất và cấu trúc tài sản thay vì chỉ nhìn quy mô. |
| Vì sao dùng tỷ số thay số tiền? | So tương đối giữa doanh nghiệp lớn và nhỏ. |
| Lợi nhuận trên vốn chủ 5.000%? | Có thể thật nếu vốn chủ rất nhỏ; kiểm tra tử số, mẫu số, đơn vị, kỳ, báo cáo gốc. |
| Vì sao tách ngân hàng? | Tiền gửi là nợ trong hoạt động kinh doanh ngân hàng; cấu trúc khác quán/nhà máy. |
| Vì sao không điền 0? | Thiếu thông tin không đồng nghĩa giá trị bằng 0. |
| Vì sao ARI gần 0 mà vẫn có cụm? | Chất lượng tách theo tài chính khác mức trùng ngành. |
| Phân tích thành phần chính có phải đầu vào mô hình? | Không, chỉ dùng để minh họa 2 chiều. |
| Vì sao không chọn Silhouette 0,966? | Cụm nhỏ chỉ 8/548, không đạt 5%; thay thang đo cũng đổi khoảng cách. |

Mở [đối chiếu đề cương](docs/DOI_CHIEU_DE_CUONG_4.md) để biết phần nào đã có minh chứng và phần nào còn cần xác nhận. Tài liệu kỹ thuật đầy đủ của phiên bản trước vẫn ở nhánh main, không bị xóa.
