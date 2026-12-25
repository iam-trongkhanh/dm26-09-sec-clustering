# DM26-09 — Học từ dữ liệu đến kết quả

## 0. Đề tài làm gì?

Hai quán cùng bán cà phê nhưng quán A đang lỗ, quán B có lãi. Vậy cùng ngành có đồng nghĩa tài chính giống nhau không?

Đồ án dùng báo cáo tài chính để gom doanh nghiệp có đặc điểm giống nhau (**clustering — phân cụm**), rồi so nhóm tìm được với ngành. Không dự đoán giá cổ phiếu hay phá sản. Người sử dụng kết quả: nhà phân tích đầu tư, kiểm toán viên, cơ quan giám sát.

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

| Tên | CIK | SIC | Tài sản | Doanh thu | Lãi ròng |
|---|---:|---:|---:|---:|---:|
| Apple | 320193 | 3571 | 359.241 | 416.161 | 112.010 |

CIK (mã định danh đơn vị nộp hồ sơ) giống mã sinh viên. SIC (mã ngành kinh tế) giống ngành học; nhiều công ty có thể cùng SIC. ADSH (mã lần nộp hồ sơ) phân biệt từng báo cáo. period = kỳ báo cáo; filed = ngày nộp; quarter = quý nộp; name = tên; filing_url = link báo cáo gốc.

### 1.1. 18 khoản mục gốc: đọc hiểu từng cột

Ví dụ một quán có 100 triệu tài sản, 60 triệu nợ, 40 triệu vốn chủ. Bán được 80 triệu, cuối cùng lãi 4 triệu. Tài sản là nguồn lực quán có; nợ là nghĩa vụ phải trả; vốn chủ là phần còn lại. **Tài sản = nợ + vốn chủ** trong ví dụ đơn giản.

| Cột tiếng Anh | Nghĩa tiếng Việt |
|---|---|
| assets | Tổng tài sản: tiền, hàng, máy móc, tiền khách còn nợ… |
| liabilities | Tổng nợ phải trả: vay, nợ nhà cung cấp và các nghĩa vụ khác. |
| equity | Vốn chủ sở hữu: phần còn lại sau khi trừ nợ. |
| assets_current | Tài sản ngắn hạn: dự kiến sử dụng/thu hồi trong chu kỳ hoạt động hoặc khoảng một năm. |
| liabilities_current | Nợ ngắn hạn: nghĩa vụ đến hạn trong chu kỳ hoạt động hoặc khoảng một năm. |
| cash | Tiền và tương đương tiền: nguồn tiền có tính thanh khoản cao. |
| inventory | Hàng tồn kho: hàng/nguyên liệu chưa bán hoặc chưa dùng. |
| ppe | Tài sản cố định hữu hình ròng: máy móc, nhà xưởng sau khấu hao và điều chỉnh. |
| receivables | Khoản phải thu ngắn hạn: tiền khách/bên khác còn nợ. |
| retained_earnings | Lợi nhuận giữ lại hoặc lỗ lũy kế; không phải tiền mặt riêng. |
| revenue | Doanh thu: giá trị hàng/dịch vụ đã bán, chưa trừ chi phí. |
| net_income | Lợi nhuận ròng: phần còn lại sau chi phí và thuế. |
| operating_income | Lợi nhuận hoạt động: lãi từ hoạt động kinh doanh trước các khoản ngoài hoạt động phù hợp. |
| operating_cf | CFO (dòng tiền thuần từ kinh doanh): tiền thực vào trừ tiền thực ra từ hoạt động kinh doanh. |
| gross_profit | Lợi nhuận gộp: doanh thu trừ giá vốn. |
| cost_revenue | Giá vốn: chi phí gắn trực tiếp với hàng/dịch vụ bán ra. |
| capex | Chi đầu tư tài sản dài hạn, ví dụ mua máy móc. |
| interest_expense | Chi phí lãi vay. |

10 dòng đầu là số dư tại cuối kỳ (qtrs=0); 8 dòng cuối là số trong năm (qtrs=4). Ví dụ bán chịu 10 triệu, trả 6 triệu chi phí bằng tiền: lãi 4 triệu nhưng dòng tiền kinh doanh âm 6 triệu nếu chưa thu được tiền khách. Vì vậy lãi và CFO không giống nhau.

### 1.2. Bốn bảng dữ liệu ban đầu (M1, M2)

| Bảng | Chứa gì? |
|---|---|
| SUB (submission — hồ sơ nộp) | Ai nộp? Hồ sơ nào? Ngành gì? Kỳ nào? |
| NUM (number — giá trị số) | Khoản mục nào có bao nhiêu tiền, đơn vị và kỳ nào? |
| TAG (nhãn khoản mục) | Tên và ý nghĩa của chỉ tiêu, phiên bản định nghĩa. |
| PRE (presentation — cách trình bày) | Khoản mục nằm ở báo cáo nào? |

```mermaid
flowchart LR
 SUB -->|adsh| NUM
 TAG -->|tag và version| PRE
 PRE -->|adsh, tag, version| NUM
 NUM --> P["Pivot (xoay bảng)"]
 P --> C["Một dòng / doanh nghiệp"]
```

Lấy 10-K cả năm; bỏ bản sửa đổi 10-K/A; giữ USD, coreg (đơn vị đồng đăng ký) và segments (phân đoạn) rỗng để tránh nhầm phạm vi; ddate (ngày của giá trị) khớp period; qtrs=0 cho số dư, qtrs=4 cho dòng cả năm. Nối đúng tag và version để không nhân dòng; ưu tiên nhãn thay thế (ví dụ Revenues và RevenueFromContractWithCustomerExcludingAssessedTax), không cộng hai nhãn cùng nghĩa. Nếu một CIK nhiều hồ sơ, giữ kỳ mới nhất, hòa thì xét ngày nộp và ADSH.

**Pivot (xoay bảng)**: ban đầu Apple có nhiều dòng: assets 359.241, revenue 416.161, net_income 112.010. Xoay chúng thành ba cột trên một dòng Apple. [Code dựng bảng](src/build.py), [bảng ánh xạ tag](data/mapping.csv), [đối chiếu Apple, Microsoft, NVIDIA: 9/9 giá trị](data/checks.csv).

### 1.3. 10 features (đặc trưng) của mô hình

**Tại sao không dùng số tiền trực tiếp?** Quán A lãi 4 trên 100 tài sản, quán B lãi 20 trên 1.000 tài sản. B lãi nhiều tiền hơn nhưng A sinh lời trên tài sản cao hơn: 4% so với 2%. Chia để so tương đối, giảm ảnh hưởng quy mô.

Dùng một quán giả định: tài sản 100, nợ 60, vốn chủ 40, doanh thu 80, lãi 4, tài sản ngắn hạn 30, nợ ngắn hạn 15, tiền 8, PPE 25, CFO 6, tồn kho 12. Đơn vị triệu đồng.

| Feature (đặc trưng) | Công thức và tính tay | Đọc kết quả |
|---|---|---|
| ROA (Return on Assets — sinh lời trên tài sản) | 4/100 = 4% | Mỗi 100 tài sản tương ứng 4 lãi; âm là lỗ. |
| ROE (Return on Equity — sinh lời trên vốn chủ) | 4/40 = 10% | Mỗi 100 vốn chủ tương ứng 10 lãi; vốn chủ nhỏ làm tỷ số dễ rất lớn. |
| margin (biên lợi nhuận ròng) | 4/80 = 5% | Bán 100 đồng, còn 5 đồng lãi. |
| current (tỷ số thanh toán hiện hành) | 30/15 = 2 lần | Mỗi 1 đồng nợ ngắn hạn có 2 đồng tài sản ngắn hạn; chưa chắc trả ngay bằng tiền. |
| leverage (nợ phải trả/tài sản) | 60/100 = 60% | Nợ bằng 60% tài sản; trên 100% có thể do vốn chủ âm. |
| turnover (vòng quay tài sản) | 80/100 = 0,8 lần | Mỗi 1 đồng tài sản tương ứng 0,8 đồng doanh thu năm. |
| cash_share (tỷ trọng tiền) | 8/100 = 8% | 8% tài sản ở dạng tiền; không đồng nghĩa có lãi. |
| ppe_share (tỷ trọng tài sản cố định hữu hình) | 25/100 = 25% | 25% tài sản là máy móc, thiết bị… theo giá trị còn lại. |
| cfo_share (dòng tiền kinh doanh/tài sản) | 6/100 = 6% | Hoạt động kinh doanh tạo tiền thuần bằng 6% tài sản; âm là chi nhiều hơn thu. |
| inventory_share (tỷ trọng tồn kho) | 12/100 = 12% | 12% tài sản nằm trong tồn kho; thiếu dữ liệu không có nghĩa là 0. |

Mẫu số không dương hoặc thiếu → tỷ số để trống (NaN — giá trị thiếu). Ví dụ ROE với vốn chủ âm có thể đổi dấu gây hiểu nhầm. ROA, ROE, vòng quay ở bài dùng số dư cuối kỳ, không dùng bình quân đầu/cuối kỳ. Giá trị 0,04 trong máy đọc là 4%.

Apple thực tế: ROA = 112.010 / 359.241 = 31,18%. Mười số của Apple nằm trong [assignments.csv](results/assignments.csv), không phải dữ liệu giả. Tên, CIK, SIC không đưa vào thuật toán; SIC dùng lọc phạm vi và đối chiếu sau.

## 2. Lọc và chia dữ liệu

| Bước | Còn bao nhiêu? | Vì sao? |
|---|---:|---|
| Một báo cáo mỗi CIK | 5.478 | Không lặp doanh nghiệp |
| SIC hợp lệ | 5.304 | Có mã ngành để đối chiếu |
| Tách doanh nghiệp tài chính | 3.842 | Ngân hàng có cấu trúc tài sản/nợ khác nhà sản xuất |
| Tài sản ≥ 10 triệu USD | 3.225 | Thu gọn phạm vi, theo gợi ý đề |
| Có ít nhất 8/10 tỷ số | 2.738 | Không điền quá nhiều đặc trưng thiếu |

Trong 5.478 công ty, 78 đủ cả 18 khoản mục; 2.065 có ít nhất 15/18. Mẫu chính dùng ngưỡng đủ **tỷ số**, không phải ngưỡng 15/18 khoản mục. Trong 2.738 dòng, 1.813 cũng đạt 15/18; khác biệt cần nêu với cô vì đề cương gợi ý đủ ≥80% chỉ tiêu gốc. Chưa chạy lại mô hình với ngưỡng này. [Luồng lọc](results/flow.csv).

Chia 1.642 train (tập huấn luyện), 548 dev (tập phát triển để chọn cấu hình), 548 test (tập kiểm tra cuối), seed=42 (giá trị khởi tạo ngẫu nhiên giúp tái lập phép chia). Không dùng test để học cách chuẩn hóa hay chọn k. Một CIK chỉ nằm một tập.

## 3. EDA — dữ liệu đang có vấn đề gì?

EDA (Exploratory Data Analysis — khám phá dữ liệu) là xem dữ liệu thật trước khi mô hình học. Không chỉ vẽ biểu đồ: mỗi hình phải dẫn tới nhận định hoặc quyết định.

| Hình thật | Phát hiện | Quyết định |
|---|---|---|
| [01 — Độ phủ 18 khoản mục](results/figures/01_coverage.png) | Tồn kho có dữ liệu ở 37,62% trong 5.478 công ty; đủ 18 chỉ tiêu chỉ 1,42%. | Không yêu cầu đủ cả 18; báo cáo rõ quy tắc lọc. |
| [02 — Thiếu 10 tỷ số](results/figures/02_missing.png) | Tồn kho thiếu 569/1.642 trên train. | Điền trung vị train, không tự coi thiếu là 0. |
| [03 — Đuôi phân phối](results/figures/03_tails.png) | Margin thấp nhất -13.490,28 lần, do có trường hợp doanh thu cực nhỏ. | Chặn đuôi khi phân cụm; giữ giá trị gốc để rà ngoại lai. |
| [04 — ROA theo ngành](results/figures/04_sector.png) | SIC 28 có ROA trung vị -13,73%, SIC 35 +4,42%; trong ngành vẫn phân tán. | Không dùng ngành làm đặc trưng, kiểm tra mức trùng sau phân cụm. |
| [05 — Tương quan Spearman](results/figures/05_correlation.png) | ROA–ROE khoảng 0,954, ROA–margin 0,951. | Lưu ý thông tin sinh lời có thể bị tính lặp; không khẳng định các cột độc lập. |
| [06 — PCA (phân tích thành phần chính)](results/figures/06_pca.png) | Hai trục đầu giữ 46,87% phương sai. | Dùng hai trục để vẽ; vẫn phân cụm bằng đủ 10 cột. |

Median (trung vị) là số giữa khi sắp xếp. Phương sai đo mức phân tán. Spearman đo việc thứ hạng hai cột tăng/giảm cùng nhau, không chứng minh nhân quả. PCA tìm các trục mới giữ nhiều độ biến thiên nhất để vẽ dữ liệu nhiều chiều.

Mở [Notebook EDA có bảng và hình](notebooks/01_EDA.ipynb) hoặc [thống kê đủ 10 features](results/ratio_quality_train.csv).

## 4. Tiền xử lý: biến dữ liệu gốc thành số máy dùng

| Vấn đề | Cách xử lý | Ví dụ dễ hiểu |
|---|---|---|
| Giá trị thiếu | Imputation (điền thiếu) bằng median train | 1,2,100, trống → điền 2, không phải 0. |
| Số cực đoan | Winsorization (chặn đuôi) tại P1/P99 train | ROA -7,7498 → -1,6503 theo ngưỡng thực. Giữ dòng, không xóa công ty. |
| Thang đo khác nhau | StandardScaler (chuẩn hóa theo trung bình và độ lệch chuẩn) | Trung bình 10, độ lệch chuẩn 2: (14-10)/2=2. |
| Thử cách khác | RobustScaler (chuẩn hóa theo trung vị và khoảng tứ phân vị) | Median 9, Q1=7, Q3=11: (14-9)/(11-7)=1,25. |

P1/P99 là mốc phân vị 1%/99% của dữ liệu đã sắp xếp, không phải 1%/99% giá trị lớn nhất. Độ lệch chuẩn cho biết mức trải quanh trung bình. Q1/Q3 là mốc 25%/75%; hiệu Q3-Q1 là IQR (khoảng tứ phân vị).

**Vì sao chuẩn hóa?** Nếu ROA chênh 0,1 và current chênh 20, khoảng cách sẽ gần như do current quyết định. Chuẩn hóa đưa chúng về thang tương đối. Bài chọn StandardScaler làm cấu hình chính, vẫn chạy RobustScaler theo yêu cầu đề. Kết quả thử nghiệm ở mục 6 cho thấy sự khác biệt. Mọi mốc học từ train, rồi áp dụng nguyên xi lên dev/test.

Ví dụ thật Apple: ROA gốc 0,3118, sau chặn không đổi; mean (trung bình) train đã xử lý -0,1020; std (độ lệch chuẩn) 0,3212 → z = 1,2882. z không phải ROA 128,82% mà là vị trí so với trung bình train. ROE gốc 1,5191 bị chặn xuống 1,5054. Mô hình nhận vector (dãy 10 số) đã xử lý. [Code](src/analysis/prepare.py).

## 5. Thuật toán và cách đánh giá

**K-means (phân cụm theo tâm trung bình):** ví dụ có 1,2,8,9, chọn k=2 (hai cụm). Tâm ban đầu 1 và 9. Gán mỗi số về tâm gần nhất: {1,2}, {8,9}. Tính tâm mới 1,5 và 8,5. Lặp đến khi ổn định. Với hai tọa độ, khoảng cách Euclid là căn tổng bình phương độ chênh; máy làm tương tự với 10 chiều. Mục tiêu giảm tổng bình phương khoảng cách tới tâm. Thử 30 lần khởi tạo k-means++, tối đa 500 vòng.

**GMM (Gaussian Mixture Model — mô hình hỗn hợp Gaussian):** thay vì chỉ nhìn tâm gần, mô hình xét cả độ rộng, tỷ trọng của nhóm. E-step (bước kỳ vọng) tính mức thuộc nhóm; M-step (bước tối đa hóa) cập nhật tâm, độ rộng và tỷ trọng dựa trên mức thuộc đó. Ví dụ mức phù hợp hai nhóm 0,12 và 0,08 → chia tổng 0,20 ra 60% và 40%, gán nhóm 60%. Lặp để tăng likelihood (mức mô hình giải thích dữ liệu). Bài dùng hiệp phương sai đường chéo, 10 khởi tạo, tối đa 500 vòng, reg_covar=0,00001 giúp tránh phương sai suy biến.

Cả hai thử k từ 2 đến 7 trên dev; cụm nhỏ nhất cần ≥5% trên train và dev. Ưu tiên Silhouette cao rồi DB thấp, sau đó k nhỏ. Không chọn theo SIC hoặc test.

| Chỉ số | Đo gì? |
|---|---|
| Silhouette (độ tách cụm) | a = khoảng cách trung bình tới nhóm mình, b = khoảng cách trung bình tới nhóm khác gần nhất. (b-a)/max(a,b). Gần 1 tốt hơn; không phải accuracy (độ chính xác). |
| Davies–Bouldin, DB (chỉ số độ tản so khoảng cách tâm) | Cụm càng rộng, tâm càng gần, điểm càng lớn. Muốn thấp. |
| ARI (Adjusted Rand Index — chỉ số Rand hiệu chỉnh) | So hai cách chia theo cặp doanh nghiệp, trừ đồng thuận kỳ vọng ngẫu nhiên. 1 là trùng, gần 0 là gần ngẫu nhiên, có thể âm. |
| NMI (Normalized Mutual Information — thông tin tương hỗ chuẩn hóa) | Biết cụm giúp biết ngành đến mức nào, 0–1; không phải tỷ lệ dự đoán đúng ngành. |

## 6. Kết quả thực nghiệm — trả lời bốn câu hỏi

### Q1. Có các nhóm tài chính nào?

K-means và GMM đều chọn k=2 trên dev. Test 548 công ty:

| Mô hình | Silhouette ↑ | DB ↓ | ARI với SIC | NMI với SIC |
|---|---:|---:|---:|---:|
| K-means | 0,4357 | 1,5304 | 0,00205 | 0,06958 |
| GMM | 0,3498 | 1,8613 | 0,00160 | 0,05865 |

Baseline (mốc so sánh) là xáo nhãn ngẫu nhiên nhưng giữ cỡ cụm: Silhouette K-means gần 0 (-0,00055). Không phải kiểm định thống kê từ một lần xáo.

| Hồ sơ K-means (toàn mẫu) | C1 | C2 |
|---|---:|---:|
| Số doanh nghiệp | 535 | 2.203 |
| ROA trung vị | -44,60% | +2,78% |
| CFO/tài sản | -29,77% | +7,98% |
| Tiền/tài sản | 28,09% | 7,87% |
| Vòng quay tài sản | 0,157 | 0,734 |

C1: lỗ sâu, nhiều tiền mặt. C2: dòng tiền dương, vòng quay cao hơn. Tên dựa vào trung vị, không phải tất cả công ty cùng đặc điểm. GMM chia 802 và 1.936, ROA trung vị -33,09% và +3,07%. [Hồ sơ cụm](results/profiles.csv).

### Q2. Cụm có giống ngành không?

ARI gần 0 và NMI thấp: mức trùng toàn cục yếu, dù cụm có cấu trúc theo tỷ số tài chính. K-means: SIC 28 (ngành hóa chất và sản phẩm liên quan) có 212/219 công ty ở C1/C2; ROA trung vị -43,85% so với +1,45%. GMM: SIC 38 có 104/129. Đây là ngành phân tán nhất trong các ngành ≥30 công ty của từng mô hình.

Entropy (độ bất định) đo mức chia đều: hai cụm 50/50 cho 1, dồn một cụm cho 0. [Bảng chéo K-means](results/sic_KMeans.csv), [GMM](results/sic_GMM.csv). Kết luận: chọn công ty so sánh bằng ngành thôi chưa đủ.

### Q3. Ngoại lai có phải lỗi dữ liệu?

Isolation Forest (rừng cô lập) chia ngẫu nhiên dữ liệu nhiều lần; số 100 trong {1,2,3,100} dễ bị tách riêng hơn. Dùng 400 cây, tối đa 256 mẫu/cây, chỉ train, điền thiếu nhưng không chặn đuôi. Xếp 10 hồ sơ cần kiểm tra, đối chiếu bốn khoản mục trên mỗi báo cáo EDGAR (tài sản, doanh thu, lãi, CFO).

ADiTx có doanh thu 3.195 USD và lỗ 43,10 triệu USD: biên ròng rất âm do mẫu số nhỏ. Kết quả đã lưu: 40/40 giá trị khớp, 0/10 ca xác nhận lỗi dữ liệu. Không suy ra mọi dữ liệu đúng hoặc có/không gian lận. [Đủ 10 ca và link báo cáo](results/outlier_checks.csv).

### Q4. Xử lý dữ liệu ảnh hưởng cụm thế nào?

| K-means trên dev | Silhouette | Cụm nhỏ nhất |
|---|---:|---:|
| Chặn + StandardScaler | 0,3951 | 17,34% |
| Chặn + RobustScaler | 0,9664 | 1,46% (8 công ty) |
| Không chặn + StandardScaler | 0,4107 | 16,24% |
| Không chặn + RobustScaler | Không xác định | 0% (chỉ một nhãn) |

RobustScaler có điểm rất cao nhưng nhóm quá nhỏ, không thỏa ngưỡng 5%. Không kết luận chỉ nhìn điểm cao nhất. [Đủ 8 cấu hình K-means/GMM](results/sensitivity_dev.csv). Stability (độ ổn định): lấy lại 80% train, 20 lần, so nhãn trên cùng dev; ARI trung bình K-means 0,99335, GMM 0,92831. Không chứng minh ổn định qua các năm.

**Mở rộng:** 1.116 doanh nghiệp tài chính phân riêng bằng 5 tỷ số ROA, ROE, leverage, cash_share, cfo_share. K-means chia 62 và 1.054; không k nào đạt ngưỡng 5% cả train/dev, nên kết quả thăm dò. [Bảng kết quả](results/fin_profiles.csv).

## 7. Kết luận và cách bảo vệ

Câu trả lời ngắn: dùng 10 tỷ số từ báo cáo năm để tìm nhóm doanh nghiệp có cấu trúc tài chính tương tự; hai cụm có mức trùng ngành thấp. Nên dùng ngành kết hợp đặc điểm tài chính khi tìm công ty đối chiếu. Không suy ra nhân quả, phá sản hoặc chất lượng đầu tư tương lai; mẫu bị ảnh hưởng bởi ngưỡng lọc, dữ liệu thiếu, cách chuẩn hóa và chỉ xét một kỳ mỗi công ty.

| Cô hỏi | Trả lời bằng bản chất |
|---|---|
| Dữ liệu từ khi nào? | Hồ sơ nộp 01/10/2025–30/09/2026, không phải báo cáo bốn quý; mỗi công ty một kỳ tài chính. |
| qtrs=0/4? | 0 là số dư tại một thời điểm, 4 là giá trị của cả năm. |
| Vì sao 10 features? | Đo khả năng sinh lời, tài trợ, thanh khoản, hiệu suất và cấu trúc tài sản thay vì chỉ nhìn quy mô. |
| Vì sao dùng tỷ số thay số tiền? | So tương đối giữa doanh nghiệp lớn và nhỏ. |
| ROE 5.000%? | Có thể thật nếu vốn chủ rất nhỏ; kiểm tra tử số, mẫu số, đơn vị, kỳ, báo cáo gốc. |
| Vì sao tách ngân hàng? | Tiền gửi là nợ trong hoạt động kinh doanh ngân hàng; cấu trúc khác quán/nhà máy. |
| Vì sao không điền 0? | Thiếu thông tin không đồng nghĩa giá trị bằng 0. |
| Vì sao ARI gần 0 mà vẫn có cụm? | Chất lượng tách theo tài chính khác mức trùng ngành. |
| PCA có phải đầu vào mô hình? | Không, chỉ dùng để minh họa 2 chiều. |
| Vì sao không chọn Silhouette 0,966? | Cụm nhỏ chỉ 8/548, không đạt 5%; thay thang đo cũng đổi khoảng cách. |

Mở [đối chiếu đề cương](docs/DOI_CHIEU_DE_CUONG.md) để biết phần nào đã có minh chứng và phần nào còn cần xác nhận. Tài liệu kỹ thuật đầy đủ của phiên bản trước vẫn ở nhánh main, không bị xóa.
