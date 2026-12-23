# DM26-09 · Từ một báo cáo tài chính đến hai cụm doanh nghiệp

**Câu hỏi mở đầu** — Nếu chỉ nhìn vào tiền, nợ, lãi lỗ và cách dùng tài sản, ta có xếp doanh nghiệp giống như khi nhìn vào ngành kinh doanh không?

Hãy thử đoán trước khi đọc tiếp. Hai công ty cùng ngành có thể ở hai giai đoạn rất khác nhau. Một công ty đang chi nhiều tiền cho nghiên cứu, doanh thu còn thấp. Công ty kia đã bán hàng đều và tạo ra tiền từ hoạt động kinh doanh. Khi gom nhóm theo sổ sách, hai công ty có thể ở hai cụm khác nhau. Bài này đo xem điều đó xảy ra đến mức nào.

| Bạn đang cần gì? | Nên học theo thứ tự nào? |
|---|---|
| Mới học từ đầu | [1. Dòng và cột](#1-một-dòng-dữ-liệu-có-nghĩa-gì) → [2. Tính 10 tỷ số](#2-học-kế-toán-vừa-đủ-để-đọc-10-tỷ-số) → [3. Hồ sơ Apple](#3-từ-hồ-sơ-năm-đến-bảng-doanh-nghiệp) → [4. Lọc mẫu](#4-bao-nhiêu-công-ty-vì-sao-còn-từng-ấy) |
| Chưa hiểu máy “học” cái gì | [5. Làm sạch](#5-máy-học-từ-phần-nào-và-ta-làm-sạch-ra-sao) → [6. PCA, K-means, GMM](#6-nhìn-dữ-liệu-trước-rồi-mới-gom-nhóm) → [7. Chọn k và đọc điểm](#7-chọn-số-cụm-và-đọc-điểm-đánh-giá) |
| Muốn giải thích kết quả | [8. Hai cụm và ngành](#8-cụm-tài-chính-có-trùng-ngành-kinh-doanh-không) → [9. Độ nhạy](#9-đổi-cách-xử-lý-thì-kết-quả-có-đổi-không) → [10. Ngoại lai](#10-ngoại-lai-có-phải-lỗi-dữ-liệu-không) → [11. Nhánh tài chính](#11-vì-sao-tách-doanh-nghiệp-tài-chính) |
| Sắp bảo vệ | [12. Tìm bằng chứng](#12-khi-cần-mở-đúng-bằng-chứng-trong-vài-giây) → [13. Tập trả lời](#13-tập-trả-lời-thành-tiếng) → [14. Chạy thử](#14-hai-bài-thực-hành-trước-khi-đi-bảo-vệ) → [Nói trong một phút](#tự-trình-bày-trong-một-phút) |

**Quy ước** — Trong lời giải, 1.642 là một nghìn sáu trăm bốn mươi hai, 0,25 là một phần tư. Trong CSV và Python, số thập phân dùng dấu chấm. Giá trị `0.25` có thể đọc là 25% nếu là một tỷ lệ, hoặc 0,25 lần nếu là vòng quay. Các bảng ghi “ví dụ giả định” dùng số nhỏ để tính tay. Các kết quả của đồ án đều có đường dẫn đối chiếu.

## 1. Một dòng dữ liệu có nghĩa gì?

Một **quan sát** là một doanh nghiệp với một hồ sơ năm được chọn. Một **đặc trưng** là một con số dùng để so sánh doanh nghiệp đó với doanh nghiệp khác. Mỗi doanh nghiệp trong bài chính có 10 vị trí dành cho 10 tỷ số. Cả dãy số được gọi là **vector đặc trưng**. Cứ tưởng tượng mỗi doanh nghiệp có một phiếu ghi 10 câu trả lời bằng số.

- **Phân loại có giám sát** sẽ cần đáp án mẫu. Ví dụ, nếu giao việc đoán ngành, ta cho máy xem các hồ sơ có đáp án ngành để học.
- **Phân cụm** thuộc học không giám sát. Ta đưa 10 tỷ số vào để tìm các nhóm có hồ sơ gần nhau. Không có cột đáp án “đúng ra công ty này phải ở C1”.
- **SIC** là mã phân ngành. Đồ án dùng mã này để tách phạm vi tài chính và phi tài chính trước tiên. Trong từng phạm vi, mã ngành không tham gia tính khoảng cách hay chọn số cụm. Sau khi phân cụm, ta đem mã ngành ra so sánh.

Ở đây “máy học” nghĩa là máy ước lượng những đại lượng như tâm cụm từ các con số đã cho. Máy không tự đọc thuyết minh để hiểu tại sao doanh nghiệp lỗ. Muốn trả lời phần “tại sao”, người phân tích phải quay lại hồ sơ.

## 2. Học kế toán vừa đủ để đọc 10 tỷ số

### Ba câu hỏi về cùng một công ty

| Loại báo cáo | Câu hỏi | Ví dụ |
|---|---|---|
| Bảng cân đối kế toán, `BS` | Đến cuối kỳ, công ty có gì và nguồn nào tài trợ? | Tiền, hàng tồn kho, nợ phải trả, vốn chủ sở hữu |
| Báo cáo kết quả kinh doanh, `IS` | Trong kỳ bán được bao nhiêu và lãi hay lỗ? | Doanh thu, chi phí, lợi nhuận ròng |
| Báo cáo lưu chuyển tiền tệ, `CF` | Trong kỳ tiền thực thu, thực chi ra sao? | Dòng tiền thuần từ hoạt động kinh doanh, viết tắt là CFO |

**Ví dụ giả định.** Một cửa hàng có tài sản trị giá 100 triệu đồng. Nợ phải trả là 60 triệu, phần còn lại thuộc chủ sở hữu là 40 triệu. Trong ví dụ đơn giản này, **tài sản = nợ phải trả + vốn chủ sở hữu**. Nợ phải trả bao gồm cả khoản còn nợ nhà cung cấp. Khi nói “nợ” trong chỉ tiêu của bài, dùng tổng nợ phải trả.

Nếu cửa hàng bán chịu 10 triệu đồng tiền hàng đã giao, doanh thu có thể đã được ghi nhận dù khách chưa trả tiền. Vì vậy lợi nhuận ròng và CFO có thể khác nhau. Tiền đang có cuối kỳ còn phụ thuộc tiền đầu kỳ, đầu tư và huy động vốn. Một công ty nhiều tiền mặt vẫn có thể có CFO âm.

### Tự tính một hồ sơ hoàn chỉnh

Tiếp tục ví dụ cửa hàng. Đơn vị là triệu đồng. Cuối kỳ có 100 tài sản, 60 nợ, 40 vốn chủ, 30 tài sản ngắn hạn, 15 nợ ngắn hạn, 8 tiền, 25 nhà xưởng và thiết bị sau khấu hao, 12 tồn kho. Trong năm có 80 doanh thu, 4 lãi ròng và 6 CFO. Tiền và hàng tồn kho đã nằm trong tài sản, không cộng thêm lần nữa.

| Tên cột | Phép tính tay | Cách đọc |
|---|---|---|
| `roa` | Lãi ròng / tài sản = 4 / 100 = **4%** | So với mỗi 100 đồng tài sản cuối kỳ, năm đó lãi 4 đồng. |
| `roe` | Lãi ròng / vốn chủ = 4 / 40 = **10%** | Lãi ròng bằng 10% vốn chủ cuối kỳ. |
| `margin` | Lãi ròng / doanh thu = 4 / 80 = **5%** | Bán được 100 đồng thì còn lãi ròng 5 đồng. |
| `current` | Tài sản ngắn hạn / nợ ngắn hạn = 30 / 15 = **2 lần** | Cứ 1 đồng nợ ngắn hạn có 2 đồng tài sản ngắn hạn. Có thể phải chờ thu tiền hoặc bán tồn kho. |
| `leverage` | Nợ phải trả / tài sản = 60 / 100 = **60%** | Nợ phải trả bằng 60% tổng tài sản. |
| `turnover` | Doanh thu / tài sản = 80 / 100 = **0,8 lần** | So với 1 đồng tài sản cuối kỳ, doanh thu năm là 0,8 đồng. |
| `cash_share` | Tiền và tương đương tiền / tài sản = 8 / 100 = **8%** | Phần tài sản nằm ở tiền và tương đương tiền. |
| `ppe_share` | Tài sản cố định hữu hình ròng / tài sản = 25 / 100 = **25%** | Tỷ trọng nhà xưởng, máy móc, thiết bị… theo giá trị còn lại. |
| `cfo_share` | CFO / tài sản = 6 / 100 = **6%** | Hoạt động kinh doanh tạo ra tiền thuần bằng 6% tài sản cuối kỳ. |
| `inventory_share` | Hàng tồn kho / tài sản = 12 / 100 = **12%** | Phần tài sản đang nằm trong tồn kho. |

**Mẹo tự kiểm tra.** Khi doanh thu và tài sản đều dương, trên số gốc, `margin × turnover = roa`. Doanh thu ở mẫu của phân số thứ nhất triệt tiêu với doanh thu ở tử của phân số thứ hai. Trong ví dụ, 5% × 0,8 = 4%. Sau khi chặn riêng từng cột hoặc lấy trung vị từng cột, đẳng thức này có thể không còn đúng.

**Vì sao dùng tỷ số?** Nếu một cửa hàng lớn gấp 10 lần ở mọi khoản, tỷ số hai cửa hàng vẫn như nhau. So sánh trực tiếp số tiền dễ khiến quy mô lấn át cấu trúc. Đổi lại, dùng tỷ số làm mất thông tin về quy mô tuyệt đối.

**Giới hạn của công thức.** Đồ án lấy số dư cuối kỳ để có cùng cách tính từ hồ sơ đã chọn. Một số cách phân tích dùng bình quân đầu và cuối kỳ cho ROA, ROE, vòng quay. Nếu công ty vừa bán bớt nhiều tài sản, mẫu số cuối kỳ nhỏ có thể đẩy độ lớn của các tỷ số lên. Khi đối chiếu với nơi khác phải so công thức trước.

## 3. Từ hồ sơ năm đến bảng doanh nghiệp

**SEC** là cơ quan quản lý chứng khoán Hoa Kỳ. **EDGAR** là nơi tra hồ sơ công bố. **10-K** là báo cáo năm dùng trong bài. **XBRL** gắn nhãn cho các con số trong báo cáo để máy có thể nhận ra một giá trị là doanh thu, tài sản hay khoản mục khác.

### Đừng nhầm công ty với hồ sơ

- `cik` nhận diện đơn vị nộp hồ sơ. Apple có CIK 320193.
- `adsh` nhận diện một lần nộp. Hồ sơ Apple đang dùng có mã `0000320193-25-000079`. Một CIK qua nhiều năm có thể có nhiều ADSH.
- `filed` là ngày nộp. `period` chỉ kỳ báo cáo trong dữ liệu. `ddate` là ngày gắn với một giá trị. Một lần nộp có thể ghi cả số năm trước để người đọc so sánh.

| Bảng | Mỗi bảng giúp xác định gì? | Nối thế nào? |
|---|---|---|
| `SUB` | Ai nộp, mẫu nào, kỳ nào, mã SIC nào? | Lấy thông tin hồ sơ theo `adsh`. |
| `NUM` | Giá trị bao nhiêu, đơn vị nào, ngày nào, kéo dài mấy quý? | Nhiều dòng số của cùng một `adsh`. |
| `TAG` | Nhãn này có nghĩa gì, thuộc phiên bản nào, là số thời điểm hay số trong kỳ? | Dùng cặp `tag + version`. |
| `PRE` | Trong hồ sơ này, nhãn được trình bày trên báo cáo nào? | Nối với TAG theo cặp trên, sau đó đối chiếu NUM qua `adsh + tag + version`. |

**Vì sao không nối mọi thứ chỉ bằng `adsh`?** Giả sử một hồ sơ có 2 dòng NUM và 3 dòng PRE. Nối riêng theo mã hồ sơ cho 2 × 3 = 6 tổ hợp dù có dòng tài sản bị ghép với nhãn doanh thu. Phải kiểm tra cả nhãn và phiên bản, rồi xử lý các dòng lặp trước khi xoay bảng.

### Đi theo một số liệu của Apple

Trong [bảng số đã chọn](data/facts.csv.gz), lọc `adsh` của Apple. Bảng **dài** có nhiều dòng cho cùng một hồ sơ. Ba dòng sau được rút gọn, số tiền hiển thị theo triệu USD.

| Chỉ tiêu | Nhãn XBRL thực tế | Báo cáo | ddate | qtrs | Giá trị |
|---|---|---|---|---:|---:|
| Tài sản | `Assets` | BS | 20250930 | 0 | 359.241 |
| Doanh thu | `RevenueFromContractWithCustomerExcludingAssessedTax` | IS | 20250930 | 4 | 416.161 |
| Lãi ròng | `NetIncomeLoss` | IS | 20250930 | 4 | 112.010 |

**Pivot** nghĩa là xoay bảng. Đưa tên chỉ tiêu lên làm tên cột. Cùng ba giá trị ấy trở thành một dòng trong [bảng doanh nghiệp](data/companies.csv).

| CIK | assets | revenue | net_income |
|---:|---:|---:|---:|
| 320193 | 359.241 | 416.161 | 112.010 |

Trong CSV thực tế đơn vị là USD. Để so với [10-K của Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm), xem trang 31 và 29, đọc đơn vị triệu USD. Chẳng hạn, 359.241 × 1.000.000 = 359.241.000.000 USD. Năm tài chính ghi trên báo cáo kết thúc **27/09/2025**. Hai trường dữ liệu `period` và `ddate` cùng ghi **30/09/2025**. Điều kiện khớp ngày kiểm tra hai trường trong bộ dữ liệu. Khi dẫn ngày kết thúc năm thực tế, đọc trang báo cáo gốc.

**Thử lại bằng máy tính cầm tay.** Từ ba số cùng đơn vị, ROA = 112.010 / 359.241 ≈ 31,18%, biên ròng = 112.010 / 416.161 ≈ 26,92%, vòng quay = 416.161 / 359.241 ≈ 1,1584 lần. Tra [dòng Apple](results/assignments.csv) bằng CIK 320193. Cột `roa` phải gần 0,3118. [Bảng đối chiếu](data/checks.csv) ghi cả Apple, Microsoft, NVIDIA. Ba khoản mục mỗi công ty cho 9 phép so, đều khớp sau quy đổi.

### Nếu giảng viên hỏi chính xác điều kiện lọc

1. Chọn `form = 10-K`, `fp = FY` và kỳ có định dạng tám chữ số. Tách khỏi bản sửa đổi `10-K/A`. Do đó, không khẳng định đã cập nhật mọi điều chỉnh về sau.
2. Dùng nhãn tiền tệ chuẩn US GAAP, bỏ nhãn riêng và dòng tiêu đề. Kiểm tra nhãn thời điểm hoặc theo kỳ, cùng loại báo cáo trình bày. Một số khoản kết quả kinh doanh có thể nằm ở báo cáo thu nhập toàn diện `CI`.
3. Chọn `uom = USD`, `coreg` và `segments` trống để giảm nguy cơ lấy số của đơn vị đồng đăng ký hoặc một phân đoạn. Giữ `ddate = period` để loại số của kỳ so sánh.
4. Tài sản là số dư **tại một thời điểm**, nên `qtrs = 0`. Doanh thu là số tích lũy **trong cả năm**, nên `qtrs = 4`. Một dòng doanh thu `qtrs = 1` vẫn bị loại dù ngày cuối quý trùng ngày cuối năm.
5. Với cùng hồ sơ, nhãn và phiên bản, bỏ trường hợp có nhiều giá trị xung đột. Với các nhãn thay thế hợp lệ, chọn một nhãn theo [thứ tự ưu tiên](data/mapping.csv). Chẳng hạn `Revenues` có ưu tiên 1, nhãn doanh thu của Apple ở trên có ưu tiên 2. Cộng hai nhãn có thể đếm doanh thu hai lần.
6. Sắp theo CIK, kỳ, ngày nộp và ADSH, giữ dòng cuối mỗi CIK. Xoay bảng rồi ghép vào hồ sơ. Kiểm tra tính duy nhất của cả CIK và ADSH. Xem hàm `extract` và `build` trong [mã dựng bảng](src/build.py).

## 4. Bao nhiêu công ty, vì sao còn từng ấy?

Bốn quý **nộp hồ sơ** là 2025Q4 đến 2026Q3. Các doanh nghiệp có thể kết thúc năm tài chính vào những tháng khác nhau. Cộng [bảng theo quý](data/flow.csv) được 5.529 hồ sơ 10-K, trong đó 5.528 thỏa điều kiện năm và kỳ. Giữ một hồ sơ mỗi CIK còn 5.478 doanh nghiệp.

| Bước lọc mẫu chính | Còn lại | Giảm ở bước này |
|---|---:|---:|
| Một hồ sơ cho mỗi CIK | 5.478 | — |
| SIC trong khoảng 0100–9999 | 5.304 | 174 |
| Tách SIC 6000–6799 sang nhánh tài chính | 3.842 | 1.462 |
| Tổng tài sản từ 10 triệu USD | 3.225 | 617 |
| Tính được ít nhất 8 trong 10 tỷ số | **2.738** | 487 |

**Ba mẫu số dễ bị hỏi lẫn**

- [Độ phủ chỉ tiêu](data/coverage.csv) xét 5.478 doanh nghiệp. Chỉ 78 doanh nghiệp, tức 1,42%, có đủ cả 18 khoản mục. Riêng tồn kho có dữ liệu ở 37,62%. Một ô trống có thể do cách trình bày hoặc thiếu nhãn phù hợp. Chưa đủ căn cứ ghi tồn kho bằng 0.
- [Luồng lọc](results/flow.csv) dùng điều kiện **80% tỷ số**. Một số khoản mục trong 18 chỉ tiêu không tham gia vào công thức. Apple thiếu `interest_expense` nhưng vẫn tính được cả 10 tỷ số.
- [Độ đủ tỷ số](results/completeness.csv) xét 2.738 doanh nghiệp chính. Có 540 dòng đủ 8 tỷ số, 1.188 đủ 9 và 1.010 đủ 10. Cộng cả ba nhóm phải ra 2.738.

**Quy tắc chia.** Tử số âm vẫn có ý nghĩa, chẳng hạn lỗ ròng. Mẫu số thiếu, bằng 0 hoặc âm được đánh dấu thiếu cho tỷ số tương ứng. [Bảng mẫu số](results/denominators.csv) có 224 doanh nghiệp vốn chủ âm và 24 doanh nghiệp doanh thu bằng 0. Lỗ 5 chia cho vốn chủ âm 1 cho ra +5, rất dễ bị đọc thành sinh lời cao. Vì thế đồ án bỏ trống ROE trong trường hợp này. Doanh thu bằng 0 khiến biên ròng không xác định nhưng vòng quay vẫn bằng 0 khi tài sản dương.

**Phạm vi kết luận.** Lọc tài sản và độ đủ dữ liệu có thể làm mất nhiều công ty nhỏ hoặc trình bày báo cáo khác chuẩn. Mẫu được xác định từ hồ sơ 10-K và các điều kiện trên. Không suy rộng sang mọi doanh nghiệp Hoa Kỳ, thị trường Việt Nam hay các năm khác.

## 5. Máy học từ phần nào và ta làm sạch ra sao?

### Chia dữ liệu trước khi học các mốc thống kê

| Tập | Số công ty | Dùng để làm gì? |
|---|---:|---|
| `train`, huấn luyện | 1.642 | Học trung vị, ngưỡng chặn, thang đo, tâm cụm và các tham số mô hình. |
| `dev`, phát triển | 548 | So sánh số cụm, thử độ nhạy, kiểm tra độ ổn định. |
| `test`, kiểm tra | 548 | Đánh giá các cấu hình đã chốt. Không quay lại chọn tham số theo kết quả này. |

Tổng là 2.738. Dữ liệu đã có một dòng mỗi CIK. Chia ngẫu nhiên xấp xỉ 60/20/20 với `seed = 42`. Seed cố định giúp tái hiện phép chia khi đầu vào và môi trường giống nhau. Không có nhãn đúng vẫn cần tập giữ lại nếu muốn biết mô hình gán các công ty chưa dùng để học ra sao. Đây là phép chia theo doanh nghiệp, chưa đo khả năng áp dụng sang năm sau.

**Rò rỉ dữ liệu** xảy ra khi thông tin từ tập cần giữ kín ảnh hưởng đến bước học. Ví dụ giả định, train có ba số 1, 2, 3. Trung vị là 2. Nếu trộn thêm 100 và 200 của test rồi tính, trung vị thành 3. Ngay cả bước điền thiếu cũng đã dùng thông tin của test. Trong mã, `fit` học các mốc trên train. `apply` dùng lại những mốc ấy cho tập khác.

### Ba thao tác cần tự làm được

1. **Điền thiếu.** Sắp 1, 2, 100 từ nhỏ đến lớn. Số ở giữa là 2, còn trung bình là 34,33. Một số rất lớn có thể kéo trung bình xa phần còn lại. Bài dùng trung vị từng cột train để điền. Đổi lại, điền nhiều khiến nhiều dòng giống nhau giả tạo. Riêng tỷ trọng tồn kho thiếu 569 trong 1.642 dòng train.
2. **Chặn đuôi, hay winsorize.** Học hai mốc phân vị 1% và 99% trên các giá trị quan sát của train. Số nào ngoài khoảng thì thay bằng mốc gần nhất. Với ROA, khoảng thực tế xấp xỉ [−1,6503, 0,3830]. ROA −7,7498 thành −1,6503 ở đầu vào phân cụm. Cả dòng vẫn còn, số gốc vẫn dùng được khi kiểm tra hồ sơ. Có 34 giá trị ROA train bị chặn.
3. **Chuẩn hóa.** Khoảng cách chịu ảnh hưởng lớn của cột có thang số rộng. StandardScaler lấy giá trị trừ trung bình rồi chia độ lệch chuẩn. Nếu trung bình 10, độ lệch chuẩn 2 thì 14 thành 2. RobustScaler lấy giá trị trừ trung vị rồi chia khoảng tứ phân vị, tức Q3 − Q1. Với trung vị 9, Q1 = 7, Q3 = 11 thì 14 thành 1,25. Hai thang đo có thể làm thay đổi hàng xóm gần nhất của một điểm.

Phương án chính điền thiếu, chặn đuôi rồi dùng **StandardScaler**. RobustScaler được thử riêng ở mục 9. “Robust” nói về khả năng chống ảnh hưởng của số cực đoan khi ước lượng tâm và thang đo. Một điểm ở rất xa vẫn có thể mang giá trị chuẩn hóa rất lớn.

Xem [bảng chia mẫu](results/split.csv), [thống kê trên train](results/ratio_quality_train.csv) và các hàm `ratios`, `select`, `split`, lớp `Transform` trong [mã chuẩn bị dữ liệu](src/analysis/prepare.py).

## 6. Nhìn dữ liệu trước rồi mới gom nhóm

### EDA là bước khám phá dữ liệu

Mục đích là phát hiện điều cần xử lý và hiểu giới hạn của dữ liệu. Hãy tập đọc mỗi hình thành một câu có số liệu.

| Mở hình | Nhìn vào đâu? | Có thể nói gì? |
|---|---|---|
| [Phần đuôi phân phối](results/figures/03_tails.png) | So số ở giữa với các giá trị xa nhất. | Trung vị biên ròng train khoảng 1,38% nhưng giá trị nhỏ nhất gần −13.490,28 **lần**. Phải xem mẫu số trước khi phán đoán. |
| [Hộp ROA theo ngành](results/figures/04_sector.png) | Đường giữa hộp là trung vị, hai mép chứa 50% số ở giữa. Hình ẩn điểm ngoài râu cho dễ đọc. | Trong train, trung vị ROA của SIC 28 khoảng −13,73%, còn SIC 35 khoảng +4,42%. Các công ty cùng ngành vẫn có độ phân tán. |
| [Tương quan](results/figures/05_correlation.png) | Đọc giao điểm giữa hai tên tỷ số. Bỏ qua đường chéo vì mỗi cột tương quan hoàn toàn với chính nó. | [Hệ số Spearman](results/correlation_train.csv) của ROA với ROE khoảng 0,954, với biên ròng khoảng 0,951. Ba tỷ số cùng chứa lãi ròng nên thông tin có phần lặp. |

**Spearman** xem thứ hạng có đi cùng nhau không. Ví dụ giả định, ba doanh nghiệp có ROA tăng theo thứ tự A, B, C. ROE cũng tăng theo A, B, C thì hệ số là +1. Nếu ROE tăng theo C, B, A thì bằng −1. Tương quan cao không chứng minh ROA gây ra ROE. Khi đưa nhiều tỷ số gần nhau vào mô hình, khía cạnh sinh lời có thể được tính lặp trong khoảng cách.

### PCA giúp vẽ một hình có hai trục

Mỗi doanh nghiệp có 10 tọa độ nên khó vẽ lên giấy. PCA tìm trục mới thứ nhất để khi chiếu các điểm lên trục đó, độ phân tán lớn nhất. Trục thứ hai vuông góc với trục thứ nhất và giữ nhiều biến thiên còn lại nhất có thể. Mỗi trục là một tổng có trọng số của các cột đã xử lý.

**Thử hình dung bằng hai cột.** Ba điểm (1, 1), (2, 2), (3, 3) nằm thẳng trên đường chéo. Nếu chỉ biết vị trí dọc theo đường chéo, ta vẫn phân biệt được cả ba. Nếu các điểm lệch ra hai bên đường, nhìn riêng đường chéo sẽ mất phần chênh lệch ấy.

Trong [kết quả PCA](results/pca_train.csv), PC1 giữ 28,78% phương sai và PC2 giữ 18,09%, tổng khoảng **46,87%**. [Hình các cụm](results/figures/07_clusters.png) phẳng nên thiếu khoảng 53,13% phương sai. Hai chấm gần nhau trên hình vẫn có thể xa nhau ở các chiều khác. Mô hình học bằng **cả 10 tỷ số**. Không đọc 46,87% thành độ chính xác.

### K-means tính bằng tay

Giả sử chỉ có một đặc trưng với bốn giá trị **1, 2, 8, 9**. Muốn hai cụm, đặt hai tâm ban đầu tại 1 và 9.

1. Gán mỗi số về tâm gần hơn. Số 2 cách tâm 1 một đơn vị và cách tâm 9 bảy đơn vị. Ta có nhóm {1, 2} và {8, 9}.
2. Tính lại tâm bằng trung bình. Tâm mới là (1 + 2) / 2 = 1,5 và (8 + 9) / 2 = 8,5.
3. Gán lại. Không số nào chuyển nhóm nên ví dụ dừng ở đây. Tổng bình phương khoảng cách tới tâm là 4 × 0,5² = 1.

Với nhiều cột, khoảng cách Euclid giữa (1, 2) và (4, 6) là √[(4 − 1)² + (6 − 2)²] = 5. K-means cố gắng làm nhỏ tổng bình phương khoảng cách tới tâm của từng điểm. Bình phương khiến điểm xa có sức kéo lớn. Mỗi điểm nhận một nhãn. Trong bài, `k-means++` giúp chọn các tâm khởi đầu trải ra, `n_init = 30` thử 30 lần khởi tạo và `max_iter = 500` giới hạn số vòng mỗi lần.

### GMM cho phép một điểm phù hợp với nhiều nhóm

Gaussian Mixture Model giả sử dữ liệu phát sinh từ nhiều phân bố dạng chuông. Mỗi nhóm có tỷ trọng, tâm và độ phân tán riêng. GMM lặp hai bước, thường gọi là EM.

1. **E** ước tính mức phù hợp của từng điểm với từng nhóm theo các tham số hiện tại.
2. **M** dùng các mức phù hợp ấy làm trọng số để tính lại tỷ trọng, tâm và độ phân tán. Một điểm hợp với nhóm 1 nhiều hơn sẽ đóng góp nhiều hơn vào việc cập nhật nhóm 1.

Ví dụ giả định, sau khi nhân tỷ trọng nhóm với mật độ tại một điểm, hai giá trị là 0,12 và 0,08. Chia cả hai cho tổng 0,20 được 0,60 và 0,40. Khi cần một nhãn để lập bảng, chọn nhóm có xác suất lớn hơn. Con số 60% biểu thị mức thuộc nhóm theo mô hình, không phải xác suất có lãi.

GMM trong bài dùng `diag`, tức cho từng cột có độ phân tán riêng trong mỗi nhóm nhưng bỏ qua hiệp phương sai giữa các cột trong nhóm. Cách này giảm số tham số và hạn chế khả năng mô tả những cụm nghiêng theo nhiều chiều. `reg_covar = 1e-5` thêm một lượng nhỏ vào phương sai để tính toán ổn định hơn. Có 10 lần khởi tạo, mỗi lần tối đa 500 vòng.

**Vì sao hai mô hình có thể gán khác nhau?** K-means so khoảng cách đến tâm. GMM còn xét nhóm rộng hay hẹp và tỷ trọng nhóm. [Apple](results/assignments.csv) có ROA dương 31,18% nhưng được K-means gán C2 và GMM gán C1. C1 có ROA trung vị thấp, song quy tắc gán dùng toàn bộ hồ sơ. Muốn giải thích chính xác điểm Apple dưới GMM cần kiểm tra xác suất của nó theo từng thành phần.

## 7. Chọn số cụm và đọc điểm đánh giá

### Hai thước đo bên trong

**Silhouette** hỏi một công ty có gần nhóm mình hơn nhóm bên cạnh không.

- `a` là khoảng cách trung bình từ công ty đó tới các công ty khác cùng cụm.
- `b` là khoảng cách trung bình tới cụm khác gần nhất. Nếu có nhiều cụm khác thì tính trung bình riêng cho từng cụm, rồi lấy số nhỏ nhất.
- Công thức là `(b − a) / max(a, b)`. Ở ví dụ bốn số, với điểm 2, ta có a = 1, b = (6 + 7) / 2 = 6,5. Điểm Silhouette là (6,5 − 1) / 6,5 ≈ 0,846. Điểm báo cáo là trung bình trên các công ty.

Giá trị gần +1 là tách rõ, gần 0 là sát ranh giới, âm cho biết một nhóm khác gần hơn theo cách đo trên. **Davies–Bouldin (DB)** so độ tản trong cụm với khoảng cách giữa các tâm. Với mỗi cụm, ta xét nhóm khó phân biệt nhất rồi lấy trung bình. Trong ví dụ hai cụm, độ tản trung bình quanh mỗi tâm là 0,5. Hai tâm cách nhau 7, nên DB = (0,5 + 0,5) / 7 ≈ 0,143. Thông thường muốn Silhouette cao và DB thấp trên cùng cách biểu diễn dữ liệu.

### Vì sao chọn k = 2?

Mỗi thuật toán thử `k` từ 2 đến 7. Cụm nhỏ nhất cần chiếm ít nhất 5% ở **cả train và dev** để tránh chọn cách tách một nhóm quá nhỏ. Trong số phương án đạt điều kiện, ưu tiên Silhouette dev cao hơn, nếu bằng nhau xét DB thấp hơn rồi k nhỏ hơn. Đây là quy tắc của thí nghiệm, không có định luật mọi cụm phải lớn hơn 5%.

| Trích [bảng chọn k trên dev](results/selection_dev.csv) | Tỷ trọng nhỏ nhất xét cả hai tập | Silhouette | DB | Kết luận |
|---|---:|---:|---:|---|
| K-means, k = 2 | 17,34% | 0,3951 | 1,6240 | Chọn |
| K-means, k = 3 | 7,30% | 0,3484 | 1,5362 | DB thấp hơn nhưng Silhouette thấp hơn |
| K-means, k = 6 | 1,28% | 0,2745 | 1,2657 | Cụm nhỏ dưới ngưỡng |
| GMM, k = 2 | 27,92% | 0,2944 | 2,1655 | Chọn |
| GMM, k = 4 | 8,03% | 0,1582 | 2,4182 | Silhouette thấp hơn |

Sau khi khóa k và phương án xử lý, mới đọc [kết quả test](results/test.csv) trên 548 công ty. Hai dòng `fitted` là kết quả mô hình.

| Mô hình | Silhouette ↑ | DB ↓ | ARI với SIC | NMI với SIC |
|---|---:|---:|---:|---:|
| K-means | 0,4357 | 1,5304 | 0,00205 | 0,06958 |
| GMM | 0,3498 | 1,8613 | 0,00160 | 0,05865 |

Hai dòng `permuted` đảo ngẫu nhiên nhãn cụm giữa các công ty, giữ nguyên số công ty mỗi cụm. Silhouette sau đảo là −0,00055 với K-means và 0,00468 với GMM. Đây là mốc so sánh giúp thấy việc gán theo hồ sơ tạo ra cấu trúc rõ hơn lần xáo trộn này. Một lần đảo chưa đủ để kết luận ý nghĩa thống kê.

**Câu trả lời gọn.** “Trên cùng 548 công ty test, K-means có Silhouette cao hơn và DB thấp hơn GMM. Em dùng K-means để trình bày hai hồ sơ chính. Điểm này đo hình dạng cụm theo khoảng cách, không đánh giá hiệu quả đầu tư.”

## 8. Cụm tài chính có trùng ngành kinh doanh không?

### Đọc hồ sơ cụm trước khi gọi tên

[Bảng hồ sơ](results/profiles.csv) mô tả **toàn bộ 2.738 công ty** sau khi gán bằng mô hình đã học. Trong mỗi thuật toán, cụm được đánh số theo ROA trung vị trên train từ thấp tới cao. Từng con số mô tả bên dưới là trung vị của tỷ số gốc quan sát được trong cụm, bỏ qua ô thiếu. Tâm K-means lại là trung bình trong không gian đã chuẩn hóa.

| Cụm K-means | Số công ty | ROA | CFO / tài sản | Tiền / tài sản | Vòng quay tài sản |
|---|---:|---:|---:|---:|---:|
| C1 · Lỗ sâu, nhiều tiền mặt | 535 (19,54%) | −44,60% | −29,77% | 28,09% | 0,157 lần |
| C2 · Dòng tiền dương, vòng quay cao hơn | 2.203 (80,46%) | +2,78% | +7,98% | 7,87% | 0,734 lần |

“Nhiều tiền” ở đây là **tỷ trọng tiền trên tài sản**. C1 có thể vừa giữ nhiều tiền ở cuối kỳ vừa chi ròng trong năm. Muốn biết tiền đến từ vay, phát hành vốn hay số dư ban đầu phải kiểm tra thêm từng báo cáo. [Hai ví dụ gần tâm](results/examples.csv) là Rani Therapeutics Holdings và Aptiv. Chúng giúp hình dung cụm, không đại diện hoàn hảo cho mọi thành viên.

GMM chia 802 và 1.936 công ty, với ROA trung vị lần lượt −33,09% và +3,07%. Cùng chọn hai cụm vẫn có thể khác ranh giới. Đếm từ [bảng gán nhãn](results/assignments.csv) có 267 công ty được K-means gán C2 nhưng GMM gán C1.

### ARI và NMI đo điều gì?

So sánh từng số nhãn sẽ sai. Nếu đổi tên C1 thành C2 và ngược lại, các công ty thuộc cùng nhóm vẫn ở cạnh nhau.

- **ARI**, chỉ số Rand hiệu chỉnh, xét từng cặp doanh nghiệp. Hai cách chia có cùng xếp cặp đó chung nhóm hoặc khác nhóm không? ARI hiệu chỉnh phần đồng thuận kỳ vọng do ngẫu nhiên với kích thước nhóm đã cho. Giá trị 1 là trùng phân hoạch, gần 0 là gần mức ngẫu nhiên theo chuẩn này, âm là thấp hơn mức kỳ vọng.
- **NMI**, thông tin tương hỗ chuẩn hóa, hỏi biết một cách chia giúp giảm bớt bao nhiêu sự không chắc chắn về cách chia kia. Thang từ 0 đến 1. NMI không hiệu chỉnh ngẫu nhiên như ARI và không phải tỷ lệ dự đoán đúng ngành.

**Thử với bốn công ty.** Ngành chia {A, B} và {C, D}. Nếu cụm chia {C, D} và {A, B}, chỉ tên nhóm đổi. ARI và NMI cùng bằng 1. Nếu cụm chia {A, C} và {B, D}, mỗi cụm có một công ty mỗi ngành. Biết cụm không giúp đoán ngành tốt hơn, NMI bằng 0. Trong 6 cặp có thể ghép, không có cặp nào cùng ngành lại cùng cụm. ARI của trường hợp nhỏ này bằng −0,5.

**Vậy tại sao Silhouette khá mà ARI gần 0?** Silhouette hỏi các điểm cùng cụm có gần nhau về 10 tỷ số không. ARI ở bảng test hỏi các cặp cùng cụm có trùng với các cặp cùng ngành hay không. Cụm có cấu trúc tài chính riêng vẫn có thể cắt ngang ngành. Trên test, ARI của cả hai gần 0 và NMI thấp. Dữ liệu cho thấy mức trùng toàn cục yếu. Không thể suy ra ngành hoàn toàn không liên quan đến tài chính.

### Đọc bảng chéo để tìm ngành phân tán nhất

SIC 3571 của Apple thuộc nhóm hai chữ số 35. Mỗi hàng bảng chéo là một nhóm ngành, mỗi cột là một cụm. Xếp hạng trong các ngành có **ít nhất 30 công ty** để giảm ảnh hưởng của hàng quá ít quan sát.

- [K-means](results/sic_KMeans.csv) có SIC 28 phân tán nhất. Trong 431 công ty, 212 ở C1 và 219 ở C2. Hai tỷ lệ khoảng 49,19% và 50,81%.
- [GMM](results/sic_GMM.csv) có SIC 38 phân tán nhất. Trong 233 công ty, 104 ở C1 và 129 ở C2.

Độ phân tán dùng **entropy chuẩn hóa**. Với hai cụm có tỷ lệ p và q, công thức là `−(p log₂ p + q log₂ q)`, quy ước phần đóng góp của tỷ lệ 0 bằng 0. Chia đôi đều cho 1, dồn vào một cụm cho 0. SIC 28 bên K-means có entropy 0,99981. Con số này mô tả riêng một hàng. ARI và NMI lại xét toàn bộ các hàng.

**Đừng nhầm hai bảng.** [Điểm trên toàn bộ mẫu](results/all_scores.csv) của K-means có ARI −0,00758 và NMI 0,04063. [Điểm trên test](results/test.csv) có ARI 0,00205 và NMI 0,06958. Trước khi đọc số, hãy nói rõ đang xét 2.738 hay 548 công ty.

## 9. Đổi cách xử lý thì kết quả có đổi không?

**Độ nhạy** hỏi điều gì xảy ra khi giữ cùng công ty, cùng k, cùng seed nhưng đổi cách xử lý. Trong [bảng thử nghiệm trên dev](results/sensitivity_dev.csv), `ari_ref` so nhãn mới với nhãn của **phương án chính cùng thuật toán**. Cột `ari` bên cạnh mới là so với SIC. Hai cột dùng cùng công thức nhưng hỏi hai câu khác nhau.

| Thuật toán | Chặn 1%–99% | Thang đo | Tỷ lệ cụm nhỏ nhất trên dev | Silhouette | ARI so với phương án chính |
|---|---|---|---:|---:|---:|
| K-means | Có | Standard | 17,34% | 0,3951 | 1,0000 |
| K-means | Có | Robust | 1,46% | 0,9664 | 0,1062 |
| K-means | Không | Standard | 16,24% | 0,4107 | 0,8252 |
| K-means | Không | Robust | 0% | Không xác định | 0,0000 |
| GMM | Có | Standard | 27,92% | 0,2944 | 1,0000 |
| GMM | Có | Robust | 31,20% | 0,4168 | 0,8692 |
| GMM | Không | Standard | 18,80% | 0,3832 | 0,6151 |
| GMM | Không | Robust | 17,15% | 0,6761 | 0,5552 |

**Bẫy 0,9664.** K-means có chặn và dùng RobustScaler tách 8 trên 548 công ty vào một cụm, 540 công ty còn lại vào cụm kia. Hai nhóm có thể rất xa nên Silhouette cao, nhưng 8 / 548 chỉ bằng 1,46%, dưới ngưỡng đã đặt. Khi bỏ chặn và dùng RobustScaler, mô hình học hai tâm trên train nhưng mọi điểm dev rơi vào cùng một cụm. Không còn cụm thứ hai trên dev để tính khoảng cách `b`. Ô Silhouette trống khác với điểm bằng 0.

**Bẫy “cứ chặn là tốt hơn”.** K-means dùng StandardScaler không chặn có Silhouette 0,4107, cao hơn 0,3951 của phương án chính. GMM không chặn dùng RobustScaler cũng có điểm cao hơn phương án chính. Bài giữ cấu hình chính cố định để đánh giá tác động từng lựa chọn. Thay thang đo làm thay đổi chính khoảng cách dùng để chấm điểm. Không nên tuyên bố đã tìm được cách xử lý tốt nhất cho mọi tiêu chí.

**Độ ổn định khi đổi mẫu** lại là câu hỏi khác. Mỗi lần rút 80% train không hoàn lại, học lại các bước với cấu hình chính, rồi so nhãn trên cùng dev với nhãn từ cả train. Sau [20 lần](results/stability_dev.csv), ARI trung bình là 0,99335 với K-means và 0,92831 với GMM. K-means khá ổn định với thay đổi mẫu trong phép thử này nhưng rất nhạy với thay đổi thang đo. Hai kết quả có thể cùng đúng.

## 10. Ngoại lai có phải lỗi dữ liệu không?

**Ngoại lai** là hồ sơ khác phần đông theo những biến đang xét. Hãy thử với các điểm 1, 2, 3 và 100. Một nhát cắt ngẫu nhiên ở 50 đã tách riêng 100. Các điểm 1, 2, 3 thường cần thêm nhát cắt mới tách riêng từng điểm. **Isolation Forest** lặp việc chọn ngẫu nhiên một cột và một mốc cắt trên nhiều cây. Điểm thường bị cô lập sau ít bước đáng được xem xét sớm.

Nhánh này chỉ dùng 1.642 công ty train, điền trung vị nhưng giữ đuôi gốc để còn nhìn thấy trường hợp cực đoan. Mô hình có 400 cây, mỗi cây lấy tối đa 256 quan sát. Mã đổi dấu `score_samples` để cột `anomaly` càng lớn càng đáng kiểm tra. Lấy 10 hồ sơ đầu danh sách để rà soát. Đây là số ca chọn đọc, không phải kết luận chỉ có đúng 10 ngoại lai. Cột `inspect` gợi ý ba tỷ số xa giữa phân phối theo thứ hạng, không giải thích chính xác từng nhát cắt của cây.

### Cách kiểm tra một hồ sơ trên EDGAR

1. Mở [10 hồ sơ đứng đầu](results/outliers_top10.csv). Ghi `adsh`, kỳ, tên tỷ số lạ, tử số và mẫu số.
2. Theo `filing_url` trong [bảng kiểm tra](results/outlier_checks.csv). Tìm số trang ở cột `pages`. Đối chiếu năm và đơn vị tiền trước khi đọc số. Dấu ngoặc quanh số tiền thường thể hiện số âm.
3. Nhân số trên báo cáo với `usd_per_unit`. Đối chiếu tài sản, doanh thu, lãi lỗ và CFO. Nếu tỷ số có mẫu khác như vốn chủ, kiểm tra thêm đúng dòng mẫu số đó. Phân biệt lỗ hợp nhất với lỗ thuộc về một nhóm cổ đông.
4. Tính lại tỷ số, đọc thuyết minh khi cần. Nếu có chênh lệch, quay lại nhãn, phiên bản, quý, đơn vị, phạm vi và dòng trùng. Nếu chưa giải thích được, nêu rõ cần kiểm tra thêm.

**Tự kiểm tra ca số 5.** [10-K của Genelux](https://www.sec.gov/Archives/edgar/data/1231457/000149315226011616/form10-k.htm) dùng đơn vị nghìn USD. Doanh thu ghi 8 tức 8.000 USD. Lỗ ròng 32.145 nghìn tức −32.145.000 USD. Biên ròng = −32.145.000 / 8.000 = **−4.018,125 lần**. Mẫu số quá nhỏ giải thích vì sao độ lớn của tỷ số vượt xa mức thường thấy.

| Hạng | Doanh nghiệp | Điều cần giải thích khi được hỏi |
|---:|---|---|
| 1 | NEXTNRG | Doanh thu 81,84 triệu USD trên tài sản 11,06 triệu cho vòng quay khoảng 7,40 lần. Kiểm tra phần lỗ thuộc cổ đông không kiểm soát. |
| 2 | ADiTx | Doanh thu chỉ 3.195 USD. Lỗ dùng trong bảng là 43,10 triệu USD, cần phân biệt với lỗ hợp nhất 42,79 triệu USD. |
| 3 | CID Holdco | −36.718.071 / 239.466 ≈ −153,33 lần. Vốn chủ cuối kỳ rất nhỏ, có chi phí do đánh giá lại công cụ tài trợ. |
| 4 | SunHydrogen | Doanh thu 1.250 USD trong khi chi nghiên cứu và phát triển 4,33 triệu USD. |
| 5 | Genelux | Đọc đúng đơn vị nghìn USD như ví dụ vừa tính. |
| 6 | BioXcel Therapeutics | Nợ 140,38 triệu USD trên tài sản 44,92 triệu. Vốn chủ âm giúp giải thích nợ / tài sản trên 1. |
| 7 | Surrozen | Tiền chiếm 90,40% tài sản. Khoản lỗ đánh giá lại được cộng trở lại khi tính CFO, nên lỗ ròng và dòng tiền khác xa. |
| 8 | Inhibrx Biosciences | Vốn chủ còn khoảng 7,99 triệu USD, ROE xấp xỉ −17,52 lần. |
| 9 | Allurion Technologies | Nợ 92,96 triệu USD trên tài sản 15,77 triệu, tỷ lệ khoảng 5,89 lần. |
| 10 | INmune Bio | Doanh thu 50 nghìn USD, lỗ ròng 45,933 triệu USD cho biên ròng −918,66 lần. |

**Cách kết luận có căn cứ.** “Trong 10 ca ưu tiên rà soát, 40 trên 40 giá trị kiểm tra khớp sau quy đổi. Tỷ lệ ca xác nhận lỗi dữ liệu là 0/10. Dấu hiệu bất thường có thể giải thích từ hồ sơ. Mẫu này được chọn vì có điểm bất thường cao, nên không dùng 0/10 để ước lượng tỷ lệ lỗi của toàn bộ dữ liệu hoặc kết luận về gian lận.”

## 11. Vì sao tách doanh nghiệp tài chính?

Với cửa hàng, hàng tồn kho bán đi và tiền thu từ khách giúp trả nợ ngắn hạn. Với ngân hàng, nhận tiền gửi và cho vay là hoạt động chính. Muốn hiểu rủi ro thanh khoản phải xem cả kỳ hạn và khả năng đáp ứng dòng tiền rút ra. So trực tiếp tỷ số thanh toán hiện hành của hai loại hình dễ gây hiểu nhầm. Nhóm SIC 6000–6799 rộng hơn riêng ngân hàng.

[Nhánh tài chính](results/fin_flow.csv) giữ 1.116 doanh nghiệp, sử dụng 5 tỷ số gồm ROA, ROE, nợ / tài sản, tiền / tài sản và CFO / tài sản. Ngưỡng 80% ở đây là đủ ít nhất 4 trong 5. Chia 669 train, 223 dev và 224 test.

**Điểm phải nói thẳng khi bảo vệ.** [Không k nào từ 2 đến 7](results/fin_selection_dev.csv) đạt điều kiện 5% trên cả train và dev. Quy tắc dự phòng chọn phương án có tỷ trọng cụm nhỏ nhất cao nhất. K-means k = 2 được chọn, nhưng cụm nhỏ trên dev vẫn chỉ có 10/223 ≈ 4,48%. [Toàn bộ nhánh](results/fin_profiles.csv) chia thành 62 và 1.054 doanh nghiệp. [Silhouette test](results/fin_test.csv) khoảng 0,6459. Kết quả này chỉ mang tính khám phá vì cụm lệch mạnh và đặc trưng khác bài chính.

## 12. Khi cần mở đúng bằng chứng trong vài giây

Mở [notebook của đồ án](notebooks/DM26-09.ipynb). Dùng chức năng tìm theo tên cột, tên tệp hoặc tiêu đề. Nếu cần giải thích thuật toán, chuyển từ bảng sang hàm tương ứng.

| Câu hỏi | Xem ở đâu? | Cần chỉ được gì? |
|---|---|---|
| Vì sao tài sản Apple khác doanh thu ở `qtrs`? | Notebook mục 1, [mã dựng bảng](src/build.py) | `extract`, rồi `expected` trong [mapping.csv](data/mapping.csv) |
| Tại sao còn 2.738 công ty? | Notebook mục 2, [mã chuẩn bị](src/analysis/prepare.py) | Hàm `select` và hai cột `kept`, `removed` |
| Có dùng test khi tính trung vị không? | [Mã chạy thí nghiệm](src/analysis/pipeline.py) và [mã mô hình](src/analysis/models.py) | `run_group` tách các tập, `fit` chỉ học trên train, `evaluate` nhận cấu hình đã chốt |
| Chọn k, thử bỏ chặn ở đâu? | Notebook mục 4, [mã mô hình](src/analysis/models.py) | `tune`, `sensitivity`, `stability`. Phân biệt `chosen` với `eligible`. |
| Số nào là test, số nào mô tả cả mẫu? | Notebook mục 5–7 | Dòng `fitted` trong [test.csv](results/test.csv), rồi `n` trong [profiles.csv](results/profiles.csv) |
| Xác minh ngoại lai ra sao? | Notebook mục 8, [bảng đối chiếu](results/outlier_checks.csv) | `filing_url`, `pages`, `usd_per_unit`, `n_correct`, `explanation` |
| Vì sao có `chosen=True` dù `eligible=False`? | Notebook mục 9, [bảng chọn k tài chính](results/fin_selection_dev.csv) | Cả sáu phương án đều không đạt 5%, nên áp dụng quy tắc dự phòng. |

## 13. Tập trả lời thành tiếng

Che cột bên phải. Với mỗi câu, thử nói trong 20 giây theo ba bước **trả lời trực tiếp → đưa một phép tính hoặc một số liệu → nêu điều số liệu chưa chứng minh**.

| Giảng viên hỏi | Gợi ý trả lời |
|---|---|
| `qtrs = 0` có nghĩa báo cáo thiếu quý không? | Dạ, số 0 ở đây dùng cho số dư tại một thời điểm như tài sản. Doanh thu cả năm mới có `qtrs = 4`. Em còn kiểm tra `ddate = period` để tránh chọn nhầm năm. |
| Một doanh nghiệp có ROE 5.000%, em xử lý thế nào? | 5.000% là 50 lần. Ví dụ giả định, lãi 5 triệu chia vốn chủ 100 nghìn ra đúng 50. Em kiểm tra kỳ, đơn vị, dấu, phạm vi lợi nhuận và vốn chủ cuối kỳ. Nếu số gốc khớp, em giữ để giải thích và chỉ chặn trên đầu vào phân cụm. |
| Thiếu tồn kho sao không điền 0? | Ô trống chưa cho biết doanh nghiệp có thật sự không giữ hàng. Em dùng trung vị train cho đầu vào mô hình và báo cáo mức thiếu. Cách điền này có thể làm giảm khác biệt giữa doanh nghiệp. |
| Có thể dùng SIC làm một trong 10 cột không? | Nếu đưa ngành vào rồi lại đo mức trùng với ngành, kết quả bị ảnh hưởng bởi chính thông tin cần đối chiếu. Em chỉ dùng SIC để tách phạm vi, mô tả và đánh giá ngoài. |
| Vì sao không chọn k = 3 khi DB tốt hơn? | K-means k = 3 có DB dev 1,5362 nhưng Silhouette chỉ 0,3484, thấp hơn 0,3951 của k = 2. Quy tắc đã ưu tiên Silhouette sau khi xét cỡ cụm. |
| ARI gần 0 mà vẫn báo cáo hai cụm? | Có hai câu hỏi khác nhau. Theo 10 tỷ số, Silhouette K-means trên test là 0,4357. Khi so với mã ngành, ARI chỉ 0,00205. Các nhóm tài chính cắt ngang ngành trong mẫu này. |
| C1 có phải toàn doanh nghiệp thua lỗ? | Tên cụm dựa trên trung vị. Chẳng hạn Apple có lãi nhưng thuộc C1 theo GMM. Muốn phát biểu về mọi thành viên phải kiểm tra từng dòng. |
| Vì sao vừa chặn số cực đoan vừa đi tìm ngoại lai? | Phân cụm cần tránh vài số lớn chi phối khoảng cách. Nhánh ngoại lai giữ đuôi gốc để tìm đúng những hồ sơ cần kiểm tra. Hai nhánh có mục tiêu khác nhau. |
| Nếu được làm tiếp, em sẽ kiểm tra gì? | Em sẽ thử thêm một năm, theo dõi cùng CIK và giữ nhất quán cách tính tỷ số. Như vậy mới có cơ sở xem doanh nghiệp có giữ kiểu hồ sơ qua thời gian không. |

Nếu quên một con số, có thể nói “Em nhớ chiều hướng, xin phép mở bảng để đọc đúng trị số.” Sau đó chỉ rõ tên bảng và dòng. Khi được hỏi về phần việc cá nhân, trình bày đúng phần mình đã làm, cách tự kiểm tra và phần được công cụ AI hỗ trợ.

## 14. Hai bài thực hành trước khi đi bảo vệ

Chạy từng đoạn trong một ô Python sau ô thiết lập đầu tiên của notebook. Các đoạn này chỉ đọc dữ liệu và in kết quả, không ghi đè bảng đã nộp.

### Bài A · Tự lần từ công ty đến cụm

```python
import pandas as pd

companies = pd.read_csv("data/companies.csv")
assigned = pd.read_csv("results/assignments.csv")
cik = 320193
row = companies.loc[companies["cik"] == cik].iloc[0]
print(row["name"], round(row["net_income"] / row["assets"], 4))
print(assigned.loc[assigned["cik"] == cik, ["split", "roa", "KMeans", "GMM"]])
print(pd.crosstab(assigned["KMeans"], assigned["GMM"]))
```

`loc` lọc dòng theo điều kiện. `iloc[0]` lấy dòng đầu trong kết quả lọc. `crosstab` đếm mỗi cặp nhãn xuất hiện bao nhiêu lần. Với Apple, bạn cần thấy ROA khoảng 0,3118, tập dev, K-means 2, GMM 1. Ô hàng 2 cột 1 trong bảng đếm có 267 công ty. Đổi CIK thành `789019` để kiểm tra Microsoft. Hai mô hình đều gán C2.

### Bài B · Sửa một tham số và giải thích kết quả

```python
from src.analysis.prepare import MAIN, read_companies, select
from src.analysis.models import fit
from threadpoolctl import threadpool_limits

sample, _ = select(read_companies())
train = sample.loc[sample["split"] == "train", MAIN]
dev = sample.loc[sample["split"] == "dev", MAIN]
with threadpool_limits(limits=1):
    for k in (2, 3):
        _, _, labels, scores = fit(train, dev, "KMeans", k)
        print(k, round(scores["silhouette"], 4), round(scores["db"], 4))
```

`MAIN` là danh sách 10 tỷ số. Dấu `_` nhận giá trị trả về chưa cần dùng. Biến `labels` là nhãn trên dev, `scores` chứa kết quả. Bạn cần thấy hai dòng `2 0.3951 1.624` và `3 0.3484 1.5362`. Thêm 4 vào vòng lặp và tự dự đoán lựa chọn có thay đổi không. Đáp án nằm ở [bảng dev](results/selection_dev.csv). Đừng thay dev bằng test để chọn k.

## Tự trình bày trong một phút

> Em muốn biết các công ty có cấu trúc tài chính giống nhau có thường cùng ngành không. Từ bốn quý hồ sơ 10-K, sau khi lọc, em có 2.738 doanh nghiệp phi tài chính. Em dùng 10 tỷ số, giữ mã ngành riêng để đối chiếu. Cả K-means và GMM đều chọn hai cụm trên tập phát triển.
>
> Theo K-means, cụm 535 công ty có ROA trung vị khoảng âm 44,6% và tỷ trọng tiền cao. Cụm còn lại có dòng tiền kinh doanh trung vị dương và vòng quay tài sản cao hơn. Trên 548 công ty kiểm tra, Silhouette của K-means khoảng 0,436 nhưng ARI với ngành chỉ khoảng 0,002. Riêng SIC 28 có 212 công ty ở cụm một và 219 ở cụm hai.
>
> Khi đổi cách chuẩn hóa, kết quả có thể thay đổi nhiều. Trong 10 hồ sơ ngoại lai đã đối chiếu, chưa có ca nào xác nhận lỗi dữ liệu. Em xem phân cụm là một cách tìm các công ty để so sánh thêm. Kết quả này chưa cho biết công ty nào sẽ hoạt động tốt trong tương lai.
