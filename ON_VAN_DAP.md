# DM26-09 · Từ một báo cáo tài chính đến hai cụm doanh nghiệp

**Câu hỏi mở đầu** — Nếu chỉ nhìn vào tiền, nợ, lãi lỗ và cách dùng tài sản, ta có xếp doanh nghiệp giống như khi nhìn vào ngành kinh doanh không?

Hãy thử đoán trước khi đọc tiếp. Hai công ty cùng ngành có thể ở hai giai đoạn rất khác nhau. Một công ty đang chi nhiều tiền cho nghiên cứu, doanh thu còn thấp. Công ty kia đã bán hàng đều và tạo ra tiền từ hoạt động kinh doanh. Khi gom nhóm theo sổ sách, hai công ty có thể ở hai cụm khác nhau. Bài này đo xem điều đó xảy ra đến mức nào.

| Bạn đang cần gì? | Nên học theo thứ tự nào? |
|---|---|
| Mới học từ đầu | [1. Dòng và cột](#1-một-dòng-dữ-liệu-có-nghĩa-gì) → [2. Tính 10 tỷ số](#2-học-kế-toán-vừa-đủ-để-đọc-10-tỷ-số) → [3. Hồ sơ Apple](#3-từ-hồ-sơ-năm-đến-bảng-doanh-nghiệp) → [4. Lọc mẫu](#4-bao-nhiêu-công-ty-vì-sao-còn-từng-ấy) |
| Chưa hiểu máy “học” cái gì | [5. Làm sạch](#5-máy-học-từ-phần-nào-và-ta-làm-sạch-ra-sao) → [6. PCA, K-means, GMM](#6-nhìn-dữ-liệu-trước-rồi-mới-gom-nhóm) → [7. Chọn k và đọc điểm](#7-chọn-số-cụm-và-đọc-điểm-đánh-giá) |
| Muốn giải thích kết quả | [8. Hai cụm và ngành](#8-cụm-tài-chính-có-trùng-ngành-kinh-doanh-không) → [9. Độ nhạy](#9-đổi-cách-xử-lý-thì-kết-quả-có-đổi-không) → [10. Ngoại lai](#10-ngoại-lai-có-phải-lỗi-dữ-liệu-không) → [11. Nhánh tài chính](#11-vì-sao-tách-doanh-nghiệp-tài-chính) |
| Sắp bảo vệ | [12. Tìm bằng chứng](#12-khi-cần-mở-đúng-bằng-chứng-trong-vài-giây) → [13. Tập trả lời](#13-tập-trả-lời-thành-tiếng) → [14. Chạy thử](#14-hai-bài-thực-hành-trước-khi-đi-bảo-vệ) → [Nói trong một phút](#tự-trình-bày-trong-một-phút) |

**Nếu bạn chưa biết AI hoặc tài chính:** đọc [Bắt đầu từ số 0](#bắt-đầu-từ-số-0-chúng-ta-đang-làm-gì), rồi đi lần lượt từ chương 1. Khi đến chương 5, tự tính ví dụ quán trước rồi mở bảng Apple thực tế.

**Quy ước** — Trong lời giải, 1.642 là một nghìn sáu trăm bốn mươi hai, 0,25 là một phần tư. Trong CSV và Python, số thập phân dùng dấu chấm. Giá trị `0.25` có thể đọc là 25% nếu là một tỷ lệ, hoặc 0,25 lần nếu là vòng quay. Các bảng ghi “ví dụ giả định” dùng số nhỏ để tính tay. Các kết quả của đồ án đều có đường dẫn đối chiếu.

## Bắt đầu từ số 0: chúng ta đang làm gì?

Hãy tưởng tượng hai quán cà phê cùng bán đồ uống. Quán A mới mở, đã mua máy móc nhưng chưa có nhiều khách nên đang lỗ. Quán B bán hàng đều và có tiền dư sau khi trả chi phí. Nếu chia theo **ngành nghề**, hai quán ở cùng nhóm. Nếu chia theo **tình trạng và cách sử dụng nguồn lực tài chính**, chúng có thể ở hai nhóm khác nhau.

Đồ án đặt đúng câu hỏi đó cho hàng nghìn doanh nghiệp: nếu chỉ đưa những con số nói về lãi, nợ, tiền và tài sản, máy sẽ tìm được những nhóm nào? Các nhóm ấy có giống ngành nghề đã được ghi trong hồ sơ không?

**Khai phá dữ liệu (Data Mining)** là quá trình tìm thông tin hoặc cấu trúc có ích từ dữ liệu. Dữ liệu là nguyên liệu; thông tin là điều ta rút ra sau khi xử lý. **Học máy (Machine Learning)** cung cấp các phương pháp để máy ước lượng quy luật từ dữ liệu thay vì người lập trình viết sẵn mọi quy tắc gán nhãn. Bài này dùng học không giám sát, không phải dự đoán giá cổ phiếu hay huấn luyện mạng nơ-ron.

```mermaid
flowchart TD
 A[Hồ sơ tài chính 10-K] --> B[Chọn đúng công ty, kỳ, khoản mục]
 B --> C[Bảng một dòng mỗi doanh nghiệp]
 C --> D[Tính tỷ số tài chính]
 D --> E[Lọc mẫu và chia train, dev, test]
 E --> F[Học cách điền thiếu, chặn đuôi và chuẩn hóa trên train]
 F --> G[K-means và GMM dùng 10 tỷ số]
 G --> H[Dev chọn k, test kiểm tra]
 H --> I[Đọc hồ sơ cụm và đối chiếu SIC]
 F --> J[PCA để minh họa bằng hình]
 E --> K[Isolation Forest trên train: rà soát ngoại lai]
```

PCA học trục minh họa từ train đã xử lý. Nhánh ngoại lai điền thiếu nhưng giữ nguyên phần đuôi của train. Hai nhánh không thay thế bước gom nhóm.

**Cách học:** đọc ví dụ quán cà phê, tự tính, sau đó liên hệ số liệu thực của đồ án. Sau mỗi phần, thử giải thích cho người chưa học môn này bằng lời của mình. Các đoạn ghi ví dụ giả định không phải kết quả thí nghiệm.

## 1. Một dòng dữ liệu có nghĩa gì?

Một **quan sát** là một doanh nghiệp với một hồ sơ năm được chọn. Một **đặc trưng** là một con số dùng để so sánh doanh nghiệp đó với doanh nghiệp khác. Mỗi doanh nghiệp trong bài chính có 10 vị trí dành cho 10 tỷ số. Cả dãy số được gọi là **vector đặc trưng**. Cứ tưởng tượng mỗi doanh nghiệp có một phiếu ghi 10 câu trả lời bằng số.

- **Phân loại có giám sát** sẽ cần đáp án mẫu. Ví dụ, nếu giao việc đoán ngành, ta cho máy xem các hồ sơ có đáp án ngành để học.
- **Phân cụm** thuộc học không giám sát. Ta đưa 10 tỷ số vào để tìm các nhóm có hồ sơ gần nhau. Không có cột đáp án “đúng ra công ty này phải ở C1”.
- **SIC** là mã phân ngành. Đồ án dùng mã này để tách phạm vi tài chính và phi tài chính trước tiên. Trong từng phạm vi, mã ngành không tham gia tính khoảng cách hay chọn số cụm. Sau khi phân cụm, ta đem mã ngành ra so sánh.

Ở đây “máy học” nghĩa là máy ước lượng những đại lượng như tâm cụm từ các con số đã cho. Máy không tự đọc thuyết minh để hiểu tại sao doanh nghiệp lỗ. Muốn trả lời phần “tại sao”, người phân tích phải quay lại hồ sơ.

### Từ một phiếu thông tin đến một điểm trong không gian

Ví dụ giả định: ba quán có hai đặc trưng.

| Quán | ROA | Tỷ trọng tiền |
|---|---:|---:|
| A | -0,20 | 0,40 |
| B | -0,18 | 0,38 |
| C | 0,10 | 0,05 |

Mỗi hàng là một đối tượng; mỗi cột số là một đặc trưng (feature). Vector chỉ là một dãy số có thứ tự. A được biểu diễn bằng (-0,20; 0,40). Nếu vẽ ROA trên trục ngang, tỷ trọng tiền trên trục dọc, A và B nằm gần nhau, C xa hơn. Đây là trực giác trước khi chuẩn hóa. Khi có 10 cột, máy vẫn tính được khoảng cách dù ta không thể vẽ 10 trục trên giấy.

Tên công ty và CIK giúp tìm lại hồ sơ, SIC giúp biết ngành. Chúng không phải tọa độ đầu vào của K-means hay GMM. Mã ngành 28 và 29 gần nhau về mặt số học chưa chắc gần nhau về tài chính.

**Tự kiểm tra:** Nếu đưa SIC vào phép gom nhóm rồi lại dùng SIC để chứng minh cụm giống ngành, vấn đề là gì? Mô hình đã nhìn thấy chính thông tin đem ra đối chiếu. Bài vẫn dùng SIC để lọc phạm vi tài chính/phi tài chính; cần nói rõ giới hạn đó.

## 2. Học kế toán vừa đủ để đọc 10 tỷ số

### Ba câu hỏi về cùng một công ty

| Loại báo cáo | Câu hỏi | Ví dụ |
|---|---|---|
| Bảng cân đối kế toán, `BS` | Đến cuối kỳ, công ty có gì và nguồn nào tài trợ? | Tiền, hàng tồn kho, nợ phải trả, vốn chủ sở hữu |
| Báo cáo kết quả kinh doanh, `IS` | Trong kỳ bán được bao nhiêu và lãi hay lỗ? | Doanh thu, chi phí, lợi nhuận ròng |
| Báo cáo lưu chuyển tiền tệ, `CF` | Trong kỳ tiền thực thu, thực chi ra sao? | Dòng tiền thuần từ hoạt động kinh doanh, viết tắt là CFO |

**Ví dụ giả định.** Một cửa hàng có tài sản trị giá 100 triệu đồng. Nợ phải trả là 60 triệu, phần còn lại thuộc chủ sở hữu là 40 triệu. Trong ví dụ đơn giản này, **tài sản = nợ phải trả + vốn chủ sở hữu**. Nợ phải trả bao gồm cả khoản còn nợ nhà cung cấp. Khi nói “nợ” trong chỉ tiêu của bài, dùng tổng nợ phải trả.

Nếu cửa hàng bán chịu 10 triệu đồng tiền hàng đã giao, doanh thu có thể đã được ghi nhận dù khách chưa trả tiền. Vì vậy lợi nhuận ròng và CFO có thể khác nhau. Tiền đang có cuối kỳ còn phụ thuộc tiền đầu kỳ, đầu tư và huy động vốn. Một công ty nhiều tiền mặt vẫn có thể có CFO âm.

### Học các từ tài chính trước khi nhìn công thức

Chủ quán bỏ 40 triệu và vay thêm 60 triệu. Quán có 100 triệu tiền lúc đầu. Dùng 25 triệu mua máy, tiền giảm nhưng quán có thêm thiết bị. Không thể cộng 100 triệu ban đầu với 25 triệu máy để nói quán có 125 triệu tài sản: tài sản chỉ đổi hình thức.

- **Tài sản (assets):** nguồn lực có giá trị kinh tế quán kiểm soát, như tiền, hàng, khoản khách còn nợ, thiết bị. Không đồng nghĩa với tiền trong két.
- **Nợ phải trả (liabilities):** nghĩa vụ đối với người khác, gồm tiền vay, tiền hàng chưa trả và các khoản phải trả khác.
- **Vốn chủ sở hữu (equity):** phần còn lại sau khi lấy tài sản trừ nợ. Tài sản 100, nợ 60 thì vốn chủ 40. Tài sản 100 nhưng nợ 120 thì vốn chủ âm 20. Đây là thông tin kế toán, chưa đủ để kết luận khả năng thanh toán ngay.
- **Ngắn hạn (current):** nói về tài sản dự kiến thu hồi/sử dụng và nghĩa vụ dự kiến thanh toán trong chu kỳ hoạt động thông thường hoặc khoảng một năm theo quy tắc kế toán. Ví dụ hàng bán sớm, tiền khách còn nợ ngắn hạn, tiền hàng sắp phải trả.
- **Tồn kho (inventory):** nguyên liệu và hàng hóa còn giữ để sản xuất/bán. Mua 10 triệu nguyên liệu chưa dùng hết không có nghĩa tất cả đã trở thành chi phí trong kỳ.
- **Phải thu (receivables):** tiền khách hoặc bên khác còn nợ quán. Nó là tài sản nhưng chưa phải tiền mặt.
- **Tài sản cố định hữu hình (PPE, property, plant and equipment):** máy móc, nhà xưởng, thiết bị dùng nhiều kỳ. Ví dụ máy mua 30 triệu, khấu hao lũy kế 5 triệu thì giá trị còn lại là 25 triệu nếu không có điều chỉnh khác. Khấu hao phân bổ giá trị tài sản vào chi phí theo thời gian sử dụng, không nhất thiết chi tiền lại mỗi năm.
- **Tiền và tương đương tiền (cash and cash equivalents):** tiền sẵn có và các khoản đầu tư ngắn hạn có tính thanh khoản rất cao đáp ứng tiêu chí kế toán.
- **Doanh thu (revenue):** giá trị bán hàng/dịch vụ được ghi nhận trong kỳ, không đồng nghĩa với lợi nhuận hay tiền đã thu.
- **Giá vốn (cost of revenue):** chi phí trực tiếp gắn với hàng/dịch vụ đã bán. Doanh thu 80, giá vốn 40 thì lợi nhuận gộp (gross profit) 40.
- **Lợi nhuận hoạt động (operating income):** kết quả từ hoạt động kinh doanh sau các chi phí hoạt động phù hợp. Nếu lợi nhuận gộp 40 và chi phí hoạt động 30 thì còn 10.
- **Chi phí lãi (interest expense):** chi phí sử dụng vốn vay. Ví dụ trả lãi 2 triệu. **Lợi nhuận ròng (net income)** là kết quả cuối cùng sau khi tính các khoản thu nhập, chi phí và thuế liên quan. Trong ví dụ đơn giản, 10 - 2 - 4 thuế = 4 triệu.
- **CFO (cash flow from operations):** dòng tiền thuần từ hoạt động kinh doanh, tức tiền vào trừ tiền ra thuộc hoạt động đó. **Capex (capital expenditure)** là khoản chi đầu tư tài sản dài hạn, ví dụ mua máy. **Retained earnings** là lợi nhuận giữ lại/lỗ lũy kế, không phải một két tiền riêng.

Một ví dụ phân biệt **lãi, dòng tiền và số dư tiền**: tháng này bán chịu 10 triệu, chi tiền mua nguyên liệu đã dùng 6 triệu, chưa thu tiền khách. Nếu bỏ qua mọi khoản khác, lãi kế toán là 4 triệu, dòng tiền kinh doanh là âm 6 triệu. Vay thêm 20 triệu có thể làm tiền cuối kỳ tăng nhưng khoản vay không phải doanh thu hay CFO. Vì thế cần nhiều chỉ số thay vì nhìn duy nhất số tiền cuối kỳ.

Bảng cân đối là một bức ảnh tại một ngày; báo cáo kết quả và lưu chuyển tiền tệ giống nhật ký của cả một khoảng thời gian. Đó là lý do tài sản và doanh thu không thể chọn tùy ý từ những kỳ khác nhau.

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

### Tại sao lại chia? Đọc từng tỷ số bằng lời của mình

Quán A lãi 4 triệu với 100 triệu tài sản, quán B lãi 20 triệu với 1.000 triệu tài sản. B lãi tuyệt đối nhiều hơn nhưng dùng tài sản gấp 10 lần. Nếu muốn so hiệu quả tương đối, ta hỏi mỗi đồng tài sản đi kèm bao nhiêu đồng lãi. Phép chia trả lời câu hỏi “bao nhiêu trên một đơn vị”. Phép trừ chỉ cho biết chênh lệch tuyệt đối.

0,04 là bốn phần trăm: nhân 100 để diễn đạt trên 100 đơn vị. Máy nhận số 0,04, không phải 4. Vòng quay, thanh toán hiện hành thường đọc theo số lần. Các ví dụ sau dùng số của quán trong bảng trên.

**1. ROA — Return on Assets (lợi nhuận trên tài sản).** Tử số là khoản lãi còn lại; mẫu số là quy mô nguồn lực dùng để đối chiếu. A: 4/100 = 4%, B: 20/1.000 = 2%. A sinh lời tương đối cao hơn xét theo chỉ tiêu này. ROA âm là lỗ khi tài sản dương. ROA cao có thể do lãi bất thường hoặc tài sản cuối kỳ thấp. Bài dùng ROA để mô tả khả năng sinh lời tương đối trên toàn tài sản.

**2. ROE — Return on Equity (lợi nhuận trên vốn chủ).** Cùng khoản lãi 4 triệu, nhưng chủ chỉ có 40 triệu phần vốn còn lại: 4/40 = 10%. ROA hỏi lãi trên tài sản, ROE hỏi lãi so với vốn chủ. Vốn chủ nhỏ có thể khiến ROE rất lớn dù ROA thấp. ROE âm với vốn chủ dương là lỗ. Vốn chủ bằng 0 hoặc âm không được dùng làm mẫu số trong bài vì diễn giải dễ sai.

**3. Margin — Net Profit Margin (biên lợi nhuận ròng).** Bán 80 triệu và còn lãi 4 triệu, 4/80 = 5%. Cứ 100 đồng doanh thu ghi nhận thì có 5 đồng lãi ròng. Chia doanh thu chứ không chia tài sản vì đang hỏi phần lãi còn lại từ hoạt động bán hàng. Nếu doanh thu chỉ 1 triệu mà lỗ 10 triệu, biên là -1.000%; không có gì bắt buộc biên lỗ phải dừng ở -100%. Doanh thu không dương làm tỷ số thiếu trong bài. Biên ròng khác biên gộp vì đã xét nhiều khoản chi phí hơn.

**4. Current — Current Ratio (tỷ số thanh toán hiện hành).** Có 30 triệu tài sản ngắn hạn để đối chiếu với 15 triệu nợ ngắn hạn: 30/15 = 2 lần. Nếu bằng 1, tổng hai khoản bằng nhau; nhỏ hơn 1, tài sản ngắn hạn thấp hơn nợ ngắn hạn. Nhưng tồn kho khó bán và phải thu khó thu hồi có thể khiến tỷ số 2 vẫn không đủ tiền trả ngày mai. Tỷ số rất cao cũng có thể phản ánh nguồn lực chưa được sử dụng tốt. Nợ ngắn hạn bằng 0 không được gán tỷ số vô hạn.

**5. Leverage — Liabilities to Assets (nợ phải trả trên tài sản).** 60/100 = 60%. Tài sản được đối chiếu với nghĩa vụ nợ bằng 60% quy mô tài sản. Nếu nợ 120 và tài sản 100, tỷ số 120%, tương ứng vốn chủ âm trong ví dụ kế toán đơn giản. Không nhầm với debt-to-equity (nợ chia vốn chủ). Đặc trưng này cung cấp thông tin về cấu trúc tài trợ, không phải trực tiếp lợi nhuận.

**6. Turnover — Asset Turnover (vòng quay tài sản).** Doanh thu 80 / tài sản 100 = 0,8 lần trong năm. Hỏi mỗi đồng tài sản tương ứng bao nhiêu đồng doanh thu, không hỏi lãi bao nhiêu. Quán bán rất nhiều nhưng giá vốn cao có thể có vòng quay cao và biên thấp. Doanh thu 0 với tài sản dương cho vòng quay 0, dù biên ròng không xác định. So sánh ngành thâm dụng máy móc và ngành dịch vụ phải cẩn trọng.

**7. Cash share — Tỷ trọng tiền.** 8/100 = 8%. Hỏi 8 đồng trong mỗi 100 đồng tài sản đang ở dạng tiền/tương đương tiền theo khoản mục đã chọn. Không phải tiền/doanh thu và không phải dòng tiền. Quán có thể mới vay tiền, giữ lượng tiền lớn dù hoạt động kinh doanh đang lỗ. Giá trị 0 khác với ô trống; ô trống chưa cho phép kết luận không có tiền.

**8. PPE share — Tỷ trọng tài sản cố định hữu hình ròng.** 25/100 = 25%. Cho biết phần tài sản nằm ở máy móc, nhà xưởng, thiết bị sau điều chỉnh kế toán, không phải số tiền đã chi mua máy trong năm. Nhà máy và công ty phần mềm có thể khác nhau mạnh. PPE cao không tự động tốt hay xấu. Chỉ số bổ sung góc nhìn cấu trúc tài sản.

**9. CFO share — Dòng tiền kinh doanh trên tài sản.** 6/100 = 6%. Hỏi hoạt động kinh doanh tạo ra lượng tiền thuần bao nhiêu so với quy mô tài sản. Âm nghĩa là dòng tiền hoạt động ra nhiều hơn vào trong kỳ. Quán bán chịu có thể lãi dương nhưng CFO âm. Đây là lý do cần cả ROA và CFO share. Không nhầm CFO với tiền cuối kỳ hoặc dòng tiền tự do (thường còn xét chi đầu tư).

**10. Inventory share — Tỷ trọng tồn kho.** 12/100 = 12%. Hỏi bao nhiêu tài sản nằm trong hàng hóa, nguyên liệu chưa bán/dùng. Tồn kho cao có thể do dự trữ theo mùa hoặc hàng chậm bán; cần xem thêm ngữ cảnh. Công ty dịch vụ có thể không có nhiều hàng tồn kho. Dữ liệu thiếu tồn kho không có nghĩa tồn kho bằng 0.

Mỗi tỷ số là một tọa độ giúp máy nhìn một khía cạnh của doanh nghiệp; không có tọa độ nào tự quyết định cụm tốt/xấu. Các tỷ số cũng có thể trùng thông tin (chẳng hạn ba tỷ số cùng có lãi ròng), nên chuẩn hóa không bảo đảm mỗi khía cạnh kinh tế có trọng lượng giống nhau.

**Tự kiểm tra:** nếu hai quán có cùng lợi nhuận 4 triệu nhưng một quán có 100 tài sản và một quán có 200 tài sản, ROA lần lượt 4% và 2%; không thể kết luận quán thứ nhất tốt hơn ở mọi mặt. Nếu tài sản giữ nguyên nhưng doanh thu tăng và lãi không đổi, vòng quay tăng, biên giảm, ROA không đổi.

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

### Hình dung cách máy ghép và xoay dữ liệu

Ví dụ giả định: SUB có mã hồ sơ X, CIK 123, kỳ cuối năm. NUM có hai dòng X–Assets–100 và X–Revenue–80. TAG cho biết Assets là số dư tại thời điểm, Revenue là số trong kỳ. PRE giúp kiểm tra các khoản này nằm đúng loại báo cáo. Sau lọc và nối theo khóa, bảng dài còn hai dòng. Pivot đổi chúng thành một hàng: CIK 123, assets 100, revenue 80. Không cộng hai khoản thành 180: chúng đo hai thứ khác nhau.

Khóa nối giống mã đơn hàng khi nối bảng đơn hàng với chi tiết đơn hàng. Nếu khóa thiếu tag hoặc version, các dòng có thể bị nhân lên hoặc gán nhầm khoản mục. Bỏ số liệu phân đoạn giúp tránh lấy doanh thu một chi nhánh thay doanh thu toàn công ty. Giữ cùng kỳ giúp tránh lấy tài sản năm nay chia với lãi năm trước. Chọn ưu tiên tag thay vì cộng tag tránh đếm hai lần cùng một chỉ tiêu. Giữ một hồ sơ mỗi CIK tránh một công ty xuất hiện nhiều lần trong mẫu.

**Tự kiểm tra:** qtrs = 0 có nghĩa không có quý nào hay số dư tại một thời điểm? Tài sản là số dư; qtrs = 4 trong bài dùng cho dòng cả năm như doanh thu. Xem [src/build.py](src/build.py) và [từ điển dữ liệu](docs/data.md).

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

### Đi từ 18 khoản mục đến 10 tỷ số: vì sao không cần đủ hết?

Tưởng tượng một phiếu quán thiếu chi phí lãi nhưng vẫn có lợi nhuận ròng và các khoản cần cho 10 tỷ số. Máy vẫn tính được đủ 10 tỷ số, vì chi phí lãi không phải tử số hay mẫu số của chúng. Ngược lại, thiếu tài sản có thể khiến nhiều tỷ số cùng thiếu.

Một ví dụ giả định: thiếu tồn kho và PPE, nhưng tám tỷ số khác đều tính được. 8/10 = 80%, dòng vượt qua điều kiện độ đủ; hai ô còn thiếu sẽ được xử lý bằng thống kê train ở bước sau. Nếu chỉ tính được bảy tỷ số thì không đủ điều kiện. Không được điền trước rồi tuyên bố đủ 80%, vì như vậy mọi dòng có thể trông đầy đủ giả tạo.

Trong dữ liệu thực, 78 công ty có đủ 18 khoản mục gốc, còn 2.738 công ty vượt điều kiện của mẫu chính. Hai số trả lời hai câu hỏi khác nhau, không mâu thuẫn. 10 triệu USD và 80% là quy tắc phạm vi của nghiên cứu, không phải định nghĩa doanh nghiệp đủ tốt để đầu tư.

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

### Tại sao phải chia dữ liệu dù không có đáp án đúng?

Hãy tưởng tượng quán muốn xây cách chia khách hàng thành nhóm dựa trên thói quen mua đồ. Nếu dùng tất cả khách để nghĩ ra nhóm rồi cũng dùng chính họ để chứng minh nhóm hoạt động tốt, ta chưa biết cách chia có hữu ích với khách chưa từng gặp không.

Train là phần dùng để học; dev giống bài làm thử để chọn cấu hình; test giống bài kiểm tra cuối sau khi chốt phương pháp. Vì không có đáp án cụm đúng, test ở đây đo mức tách nhóm và đối chiếu ngành, không phải chấm phần trăm dự đoán đúng. Khi gọi `predict` trên dev/test, máy dùng tâm hoặc tham số đã học, không học lại chúng từ khách mới.

**Hyperparameter (siêu tham số)** là lựa chọn do người thiết kế đặt hoặc thử, như k. **Parameter (tham số mô hình)** là đại lượng được ước lượng từ train, như tọa độ tâm cụm. Seed 42 giúp tái lập phép lấy mẫu/khởi tạo; 42 không có ý nghĩa thống kê đặc biệt.

### Tự làm sạch và chuẩn hóa một cột từ đầu đến cuối

Ví dụ giả định gồm năm quán train, có cùng một tỷ số: 1, 2, 3, 4, trống. Thêm một quán dev có giá trị 9. Mục tiêu là học cách xử lý trên train rồi áp dụng đúng cách đó cho dev.

**Bước 1 — Điền thiếu (imputation).** Sắp bốn giá trị đã biết: 1, 2, 3, 4. Có hai số ở giữa nên trung vị là (2+3)/2 = 2,5. Điền ô trống bằng 2,5. Không biết giá trị thật là 2,5; đây chỉ là giá trị thay thế để mô hình tính được. Giữ dữ liệu gốc để phân biệt giá trị đo được và giá trị điền.

**Bước 2 — Hiểu phân vị (percentile) và chặn đuôi.** Phân vị p% là mốc vị trí trong dãy đã sắp xếp, không phải p% của giá trị lớn nhất. Với bốn giá trị trên, nội suy tuyến tính cho phân vị 25% là 1,75 và 75% là 3,25. Để dễ tính, giả sử chọn hai mốc này làm giới hạn trong ví dụ (đồ án thực tế dùng 1% và 99%). Khi đó 1 được nâng lên 1,75; 4 được hạ xuống 3,25; 2, 3 và 2,5 giữ nguyên. Dev có 9 cũng bị chặn ở 3,25, vì không được tính lại giới hạn bằng dev. Winsorize thay giá trị cực đoan, không xóa dòng.

**Bước 3 — StandardScaler.** Dãy train sau chặn là 1,75; 2; 3; 3,25; 2,5. Trung bình là 2,5. Để đo độ phân tán, lấy từng số trừ trung bình rồi bình phương, cộng lại và chia số lượng: (0,5625 + 0,25 + 0,25 + 0,5625 + 0)/5 = 0,325. Đó là phương sai. Lấy căn bậc hai cho độ lệch chuẩn khoảng 0,5701, đưa đơn vị trở về thang ban đầu.

Công thức chuẩn hóa z = (x - mean) / std. Trừ trung bình để gốc tọa độ trở về 0; chia độ lệch chuẩn để đo một điểm cách tâm bao nhiêu đơn vị độ lệch chuẩn. Ví dụ 3,25 thành (3,25-2,5)/0,5701 ≈ 1,316. Giá trị 1,75 thành -1,316. Dấu âm của z không có nghĩa doanh nghiệp lỗ; chỉ nghĩa thấp hơn trung bình của cột sau xử lý. Giá trị dev 9 sau chặn cũng thành 1,316. StandardScaler dùng phương sai chia n (ddof=0); không nhầm với cột std trong bảng mô tả của pandas thường chia n-1.

**RobustScaler khác ở đâu?** Thay mean bằng median, thay std bằng IQR = Q3 - Q1 (khoảng giữa phân vị 25% và 75%). Trên dãy đã chặn, sắp thành 1,75; 2; 2,5; 3; 3,25. Q1 = 2, Q3 = 3, IQR = 1. Giá trị 3,25 trở thành (3,25-2,5)/1 = 0,75. Median và IQR ít bị số cực đoan kéo lệch, nhưng nếu IQR rất nhỏ thì một điểm ở xa vẫn có z rất lớn. Hai phép chuẩn hóa không bắt buộc cho kết quả phân cụm giống nhau.

**Tại sao chuẩn hóa quan trọng?** Nếu một quán chênh quán khác 0,1 ROA và 20 đơn vị current, bình phương hai độ chênh là 0,01 và 400. Cột current gần như quyết định toàn bộ khoảng cách. Sau khi đưa về các thang đo theo train, mức chênh được xét tương đối theo biến thiên từng cột. Không có bảo đảm mọi cột có ý nghĩa kinh tế ngang nhau hoặc hết tương quan.

Mã thật trong `Transform.fit` học median, phân vị trên giá trị quan sát train, rồi học scaler trên train đã điền và chặn; `Transform.apply` chỉ dùng lại các mốc. Các mốc ví dụ trên được chọn dễ tính, không phải mốc thực tế. [Đọc code](src/analysis/prepare.py).

**Tự kiểm tra:** Một cột có train trung bình 10, std 2. Test có 14. Không được tính trung bình mới từ test; z phải là 2. Nếu test z = -2, điều đó chỉ cho biết giá trị thấp hơn trung bình train hai đơn vị độ lệch chuẩn, không kết luận lỗ.

### Ví dụ thật: Apple đi từ 10 tỷ số đến 10 số máy nhận

Đây là số liệu của chính đồ án, không phải quán giả định. Từ [assignments.csv](results/assignments.csv), Apple (CIK 320193) thuộc dev. Tính lại các mốc từ đúng 1.642 dòng train bằng quy tắc trong [prepare.py](src/analysis/prepare.py): median, phân vị 1%/99%, điền, chặn, mean và std chia n. Vì bảng CSV lưu số đã làm tròn, kết quả dưới đây là xấp xỉ; các số làm tròn 4 chữ số thập phân để dễ đọc.

| Tỷ số | Gốc | Sau điền/chặn | Mean train đã xử lý | Std train đã xử lý | z đưa vào mô hình |
|---|---:|---:|---:|---:|---:|
| roa | 0,3118 | 0,3118 | -0,1020 | 0,3212 | 1,2882 |
| roe | 1,5191 | 1,5054 | -0,2538 | 1,0658 | 1,6505 |
| margin | 0,2692 | 0,2692 | -5,1650 | 29,3861 | 0,1849 |
| current | 0,8933 | 0,8933 | 2,9820 | 3,2229 | -0,6481 |
| leverage | 0,7948 | 0,7948 | 0,5585 | 0,3245 | 0,7280 |
| turnover | 1,1584 | 1,1584 | 0,7710 | 0,6046 | 0,6408 |
| cash_share | 0,1000 | 0,1000 | 0,1569 | 0,1778 | -0,3198 |
| ppe_share | 0,1387 | 0,1387 | 0,1572 | 0,1909 | -0,0968 |
| cfo_share | 0,3103 | 0,3103 | -0,0069 | 0,2230 | 1,4225 |
| inventory_share | 0,0159 | 0,0159 | 0,1123 | 0,0920 | -1,0474 |

Apple đủ cả 10 tỷ số, nên không cần điền thiếu. ROE gốc khoảng 151,91%, lớn hơn phân vị 99% train khoảng 150,54%, nên bị chặn; chín cột còn lại giữ nguyên. Với ROA, lấy (0,311796 - (-0,102020)) / 0,321246 ≈ 1,2882. Giá trị 1,2882 không phải ROA 128,82%, mà là vị trí chuẩn hóa so với train. Với current, z âm dù tỷ số gốc dương: current của Apple thấp hơn trung bình train.

Máy nhận vector xấp xỉ (1,2882; 1,6505; 0,1849; -0,6481; 0,7280; 0,6408; -0,3198; -0,0968; 1,4225; -1,0474). K-means đối chiếu vector đó với tâm; GMM đối chiếu mật độ và tỷ trọng của các thành phần. Nhãn lưu trong kết quả là K-means C2, GMM C1. Chưa thể kết luận chính xác chiều nào quyết định nhãn nếu chưa kiểm tra tâm, tham số và đóng góp từng chiều. Ví dụ cho thấy máy không chỉ nhìn ROA dương rồi gán nhóm có lãi.

Để tự kiểm tra lại trong môi trường đồ án, đoạn mã sau chỉ đọc và in dữ liệu, không ghi đè kết quả:

```python
import pandas as pd
from src.analysis.prepare import MAIN, read_companies, select, Transform

sample, _ = select(read_companies())
train = sample.loc[sample["split"] == "train", MAIN]
apple = sample.loc[sample["cik"] == 320193, MAIN]
prep = Transform(winsor=True, scale="Standard").fit(train)
display(pd.DataFrame({
    "raw": apple.iloc[0],
    "clean": prep.clean(apple).iloc[0],
    "mean_train": prep.scaler.mean_,
    "std_train": prep.scaler.scale_,
    "z": prep.apply(apple)[0],
}))
```

`display` dùng trong notebook; nếu chạy script thông thường, thay bằng `print`. Không sử dụng Apple để học các mốc vì nó thuộc dev. Đoạn mã minh họa dựa trên API hiện tại; bảng trên được kiểm tra lại từ CSV bằng các phép tính tương đương, không phải nhật ký một lần chạy Python mới.

## 6. Nhìn dữ liệu trước rồi mới gom nhóm

### EDA là bước khám phá dữ liệu

Mục đích là phát hiện điều cần xử lý và hiểu giới hạn của dữ liệu. Hãy tập đọc mỗi hình thành một câu có số liệu.

| Mở hình | Nhìn vào đâu? | Có thể nói gì? |
|---|---|---|
| [Phần đuôi phân phối](results/figures/03_tails.png) | So số ở giữa với các giá trị xa nhất. | Trung vị biên ròng train khoảng 1,38% nhưng giá trị nhỏ nhất gần −13.490,28 **lần**. Phải xem mẫu số trước khi phán đoán. |
| [Hộp ROA theo ngành](results/figures/04_sector.png) | Đường giữa hộp là trung vị, hai mép chứa 50% số ở giữa. Hình ẩn điểm ngoài râu cho dễ đọc. | Trong train, trung vị ROA của SIC 28 khoảng −13,73%, còn SIC 35 khoảng +4,42%. Các công ty cùng ngành vẫn có độ phân tán. |
| [Tương quan](results/figures/05_correlation.png) | Đọc giao điểm giữa hai tên tỷ số. Bỏ qua đường chéo vì mỗi cột tương quan hoàn toàn với chính nó. | [Hệ số Spearman](results/correlation_train.csv) của ROA với ROE khoảng 0,954, với biên ròng khoảng 0,951. Ba tỷ số cùng chứa lãi ròng nên thông tin có phần lặp. |

**Spearman** xem thứ hạng có đi cùng nhau không. Ví dụ giả định, ba doanh nghiệp có ROA tăng theo thứ tự A, B, C. ROE cũng tăng theo A, B, C thì hệ số là +1. Nếu ROE tăng theo C, B, A thì bằng −1. Tương quan cao không chứng minh ROA gây ra ROE. Khi đưa nhiều tỷ số gần nhau vào mô hình, khía cạnh sinh lời có thể được tính lặp trong khoảng cách.

### Học đọc thống kê trước khi nhìn biểu đồ

- **Phân phối (distribution):** giá trị tập trung ở đâu, trải rộng ra sao. Histogram chia trục giá trị thành khoảng rồi đếm số dòng rơi vào mỗi khoảng. Cột cao nghĩa nhiều quan sát trong khoảng đó, không nghĩa tỷ số cao.
- **Trung vị (median):** vị trí giữa dãy đã sắp xếp. Không phải trung bình cộng. Với 1, 2, 100, median = 2 nhưng mean = 34,33; một giá trị cực đoan tác động mạnh đến mean.
- **Boxplot:** hộp trải từ Q1 đến Q3, đường trong hộp là median. Râu thường vươn tới giá trị quan sát trong giới hạn 1,5 IQR; điểm ngoài râu không mặc nhiên là sai. Hình của bài ẩn các điểm ngoài râu để dễ đọc.
- **Spearman:** đo tương quan thứ hạng (thứ tự), không đòi hai cột tăng theo đường thẳng. Với A, B, C có ROA xếp hạng 1, 2, 3 và ROE xếp hạng 1, 3, 2, chênh hạng là 0, -1, 1. Không có đồng hạng, công thức 1 - 6×(0²+(-1)²+1²)/(3×(3²-1)) = 0,5. Khi đồng hạng, dùng tương quan Pearson của hạng trung bình. Điểm 0 không chứng minh hai biến độc lập, và tương quan không chỉ ra nguyên nhân.

**Tại sao EDA có trước mô hình?** Nếu chưa đọc đuôi, ta có thể tưởng giá trị biên ròng âm hàng nghìn lần chắc chắn lỗi. Nếu chưa đọc tương quan, ta có thể tưởng 10 cột là 10 thông tin hoàn toàn khác nhau. EDA không tạo nhãn cụm; nó giúp biết mình sắp đưa gì vào máy và kết quả phải được diễn giải thận trọng ở đâu.

### PCA giúp vẽ một hình có hai trục

Mỗi doanh nghiệp có 10 tọa độ nên khó vẽ lên giấy. PCA tìm trục mới thứ nhất để khi chiếu các điểm lên trục đó, độ phân tán lớn nhất. Trục thứ hai vuông góc với trục thứ nhất và giữ nhiều biến thiên còn lại nhất có thể. Mỗi trục là một tổng có trọng số của các cột đã xử lý.

**Thử hình dung bằng hai cột.** Ba điểm (1, 1), (2, 2), (3, 3) nằm thẳng trên đường chéo. Nếu chỉ biết vị trí dọc theo đường chéo, ta vẫn phân biệt được cả ba. Nếu các điểm lệch ra hai bên đường, nhìn riêng đường chéo sẽ mất phần chênh lệch ấy.

Trong [kết quả PCA](results/pca_train.csv), PC1 giữ 28,78% phương sai và PC2 giữ 18,09%, tổng khoảng **46,87%**. [Hình các cụm](results/figures/07_clusters.png) phẳng nên thiếu khoảng 53,13% phương sai. Hai chấm gần nhau trên hình vẫn có thể xa nhau ở các chiều khác. Mô hình học bằng **cả 10 tỷ số**. Không đọc 46,87% thành độ chính xác.

### PCA từ trực giác đến phép tính: vì sao cần xoay trục?

PCA viết tắt của Principal Component Analysis (phân tích thành phần chính). Hãy tưởng tượng chụp ảnh một đoàn người đứng thành hàng chéo: chụp theo hướng tốt thì phân biệt được nhiều người, chụp từ hướng xấu thì họ chồng lên nhau. PCA tìm hướng giữ độ trải của các điểm nhiều nhất, không dùng nhãn ngành hay nhãn cụm để tìm hướng.

Ví dụ giả định bốn điểm sau khi đưa về tâm: (-2,-2), (-1,-1), (1,1), (2,2). Nếu chọn trục ngang, tọa độ là -2,-1,1,2. Nếu chọn trục dọc theo đường chéo, vector đơn vị là (1/√2,1/√2). Tọa độ chiếu bằng tích vô hướng: lấy x nhân 1/√2 cộng y nhân 1/√2. Điểm (2,2) có tọa độ 4/√2 ≈ 2,828. Trục vuông góc (1/√2,-1/√2) cho tọa độ 0 với cả bốn điểm. Toàn bộ biến thiên nằm dọc đường chéo, nên chỉ giữ PC1 trong ví dụ vẫn phân biệt được bốn điểm.

Về toán học, PCA tìm các hướng trực giao có phương sai lớn dần theo thứ tự giảm. Ma trận hiệp phương sai ghi cách các chiều biến thiên cùng nhau; vector riêng cho hướng, giá trị riêng cho mức biến thiên theo hướng. Có thể tính tương đương qua SVD như code bài này. PC là tổ hợp tuyến tính, không phải một chỉ số tài chính mới có đơn vị USD. Khi đọc bảng loading, mỗi hệ số cho biết đóng góp theo hướng của cột đã xử lý; dấu của cả trục có thể đảo mà ý nghĩa hình học không đổi.

Tỷ lệ phương sai giải thích của PC1 = phương sai dọc PC1 / tổng phương sai các chiều. Hai PC trong bài giữ khoảng 46,87% tổng phương sai train, không phải “đúng 46,87% công ty”. PCA chỉ dùng để vẽ, không nén 10 cột thành 2 cột để phân cụm. Xem `pca_train` trong [pipeline.py](src/analysis/pipeline.py).

**Tự kiểm tra:** Hai doanh nghiệp chồng nhau trên biểu đồ PC1/PC2 có nhất thiết cùng cụm không? Không; chúng có thể khác nhau theo các chiều bị bỏ khỏi hình.

### K-means tính bằng tay

Giả sử chỉ có một đặc trưng với bốn giá trị **1, 2, 8, 9**. Muốn hai cụm, đặt hai tâm ban đầu tại 1 và 9.

1. Gán mỗi số về tâm gần hơn. Số 2 cách tâm 1 một đơn vị và cách tâm 9 bảy đơn vị. Ta có nhóm {1, 2} và {8, 9}.
2. Tính lại tâm bằng trung bình. Tâm mới là (1 + 2) / 2 = 1,5 và (8 + 9) / 2 = 8,5.
3. Gán lại. Không số nào chuyển nhóm nên ví dụ dừng ở đây. Tổng bình phương khoảng cách tới tâm là 4 × 0,5² = 1.

Với nhiều cột, khoảng cách Euclid giữa (1, 2) và (4, 6) là √[(4 − 1)² + (6 − 2)²] = 5. K-means cố gắng làm nhỏ tổng bình phương khoảng cách tới tâm của từng điểm. Bình phương khiến điểm xa có sức kéo lớn. Mỗi điểm nhận một nhãn. Trong bài, `k-means++` giúp chọn các tâm khởi đầu trải ra, `n_init = 30` thử 30 lần khởi tạo và `max_iter = 500` giới hạn số vòng mỗi lần.

### K-means sâu hơn: vì sao lại lấy khoảng cách, bình phương và trung bình?

K là số cụm muốn tìm, means là các giá trị trung bình dùng làm tâm. Tâm không nhất thiết là một doanh nghiệp có thật. Máy lưu mỗi tâm dưới dạng 10 số cùng thứ tự với vector đầu vào.

Ví dụ giả định có sáu điểm một chiều: 1, 2, 3, 8, 9, 10. Chọn k=2, tâm khởi đầu 1 và 3 (cố tình chưa tốt).

| Vòng | Tâm trước gán | Nhóm sau gán (điểm 2 hòa chọn nhóm đầu) | Tâm tính lại |
|---|---|---|---|
| 1 | 1 và 3 | {1,2}; {3,8,9,10} | 1,5 và 7,5 |
| 2 | 1,5 và 7,5 | {1,2,3}; {8,9,10} | 2 và 9 |
| 3 | 2 và 9 | {1,2,3}; {8,9,10} | 2 và 9 |

Ở vòng 2, điểm 3 cách 1,5 là 1,5, cách 7,5 là 4,5 nên chuyển nhóm. Máy lặp lại cho tới khi hội tụ (tâm thay đổi đủ nhỏ theo tiêu chí dừng) hoặc chạm giới hạn số vòng.

Hàm mục tiêu (objective) là tổng bình phương khoảng cách từ mỗi điểm đến tâm được gán, còn gọi là inertia/SSE (sum of squared errors). Ký hiệu: J = tổng theo mọi điểm i của ||xᵢ - μ_c(i)||². xᵢ là vector điểm i, c(i) là nhóm của điểm đó, μ là vector tâm. Hai dấu || || biểu thị độ dài vector chênh lệch; bình phương để không triệt tiêu dấu và phạt chênh lệch lớn. Tại tâm cuối 2 và 9, tổng là 1+0+1+1+0+1 = 4.

Tại sao chọn trung bình chứ không chọn điểm ở giữa theo thứ tự? Với cụm {1,2,3}, tâm 2 cho SSE=2; tâm 3 cho SSE=5. Với mất mát bình phương, trung bình là nghiệm tối thiểu hóa: nếu lấy đạo hàm của tổng (xᵢ-μ)² theo μ và cho bằng 0, ta được μ = tổng xᵢ / n. Nếu đổi mục tiêu sang tổng khoảng cách tuyệt đối một chiều, median mới là một nghiệm phù hợp. Vì vậy tên K-means gắn trực tiếp với cách tối ưu.

K-means++ ưu tiên chọn tâm mới xa các tâm đã có: xác suất tỷ lệ với bình phương khoảng cách đến tâm gần nhất (triển khai thư viện có thêm các lượt thử ứng viên). Khởi tạo tốt giúp giảm rủi ro mắc nghiệm xấu nhưng không bảo đảm tối ưu toàn cục. `n_init=30` thử nhiều lần và giữ nghiệm inertia thấp; `max_iter=500` giới hạn mỗi lần. Khi dự đoán điểm mới, tính khoảng cách đến các tâm cố định và lấy tâm gần nhất, không cập nhật lại tâm.

Điểm mạnh: cơ chế dễ giải thích, chạy hiệu quả. Giới hạn: cần k, nhạy với thang đo và ngoại lai, thường thuận lợi với cụm tương đối gọn theo khoảng cách Euclid. Hai cụm có kích thước/độ tản khác nhau hoặc hình dạng phức tạp có thể bị chia chưa hợp lý. Trong bài, số k được chọn trên dev chứ không phải tối thiểu inertia đơn thuần; nếu tăng k, SSE thường giảm, tới k bằng số điểm có thể bằng 0 nhưng không còn ý nghĩa gom nhóm.

### GMM cho phép một điểm phù hợp với nhiều nhóm

Gaussian Mixture Model giả sử dữ liệu phát sinh từ nhiều phân bố dạng chuông. Mỗi nhóm có tỷ trọng, tâm và độ phân tán riêng. GMM lặp hai bước, thường gọi là EM.

1. **E** ước tính mức phù hợp của từng điểm với từng nhóm theo các tham số hiện tại.
2. **M** dùng các mức phù hợp ấy làm trọng số để tính lại tỷ trọng, tâm và độ phân tán. Một điểm hợp với nhóm 1 nhiều hơn sẽ đóng góp nhiều hơn vào việc cập nhật nhóm 1.

Ví dụ giả định, sau khi nhân tỷ trọng nhóm với mật độ tại một điểm, hai giá trị là 0,12 và 0,08. Chia cả hai cho tổng 0,20 được 0,60 và 0,40. Khi cần một nhãn để lập bảng, chọn nhóm có xác suất lớn hơn. Con số 60% biểu thị mức thuộc nhóm theo mô hình, không phải xác suất có lãi.

GMM trong bài dùng `diag`, tức cho từng cột có độ phân tán riêng trong mỗi nhóm nhưng bỏ qua hiệp phương sai giữa các cột trong nhóm. Cách này giảm số tham số và hạn chế khả năng mô tả những cụm nghiêng theo nhiều chiều. `reg_covar = 1e-5` thêm một lượng nhỏ vào phương sai để tính toán ổn định hơn. Có 10 lần khởi tạo, mỗi lần tối đa 500 vòng.

**Vì sao hai mô hình có thể gán khác nhau?** K-means so khoảng cách đến tâm. GMM còn xét nhóm rộng hay hẹp và tỷ trọng nhóm. [Apple](results/assignments.csv) có ROA dương 31,18% nhưng được K-means gán C2 và GMM gán C1. C1 có ROA trung vị thấp, song quy tắc gán dùng toàn bộ hồ sơ. Muốn giải thích chính xác điểm Apple dưới GMM cần kiểm tra xác suất của nó theo từng thành phần.

### GMM sâu hơn: “xác suất thuộc nhóm” thực sự được tính từ đâu?

GMM viết tắt của Gaussian Mixture Model (mô hình hỗn hợp các phân bố Gaussian). Gaussian là phân bố có hình chuông trong một chiều: giá trị gần tâm thường có mật độ cao hơn, giá trị xa tâm có mật độ thấp hơn. Hai tham số cơ bản là trung bình μ (tâm) và phương sai σ² (độ rộng). Mật độ tại x là:

```math
f(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)
```

Mẫu số ngoài căn giúp tổng diện tích dưới đường cong bằng 1; phần mũ giảm khi x xa tâm. Phương sai lớn làm chuông rộng hơn và đỉnh thấp hơn. Mật độ tại một điểm không phải xác suất tuyệt đối tại điểm đó; xác suất trên một khoảng là diện tích dưới đường cong.

**Hỗn hợp** nghĩa là giả sử có nhiều chuông tạo ra dữ liệu; mỗi chuông có tỷ trọng πₖ, các tỷ trọng cộng thành 1. Tại một điểm x, mức phù hợp của nhóm k là πₖ nhân mật độ fₖ(x). Chia cho tổng mức phù hợp của mọi nhóm để nhận responsibility (xác suất hậu nghiệm thuộc thành phần theo mô hình):

```math
r_{ik}=\frac{\pi_k f_k(x_i)}{\sum_j \pi_j f_j(x_i)}
```

Tại sao nhân tỷ trọng? Một nhóm phổ biến hơn có xác suất tiên nghiệm lớn hơn; tại sao chia tổng? Để tất cả xác suất thuộc nhóm của một điểm cộng thành 1. K-means chỉ xét tâm gần; GMM còn xét độ rộng và tỷ trọng.

**Tự làm một vòng EM (Expectation–Maximization).** Đây là ví dụ một chiều giả định, không phải tham số của đồ án. Có 3 điểm 1, 4, 7; hai nhóm có tâm ban đầu 1 và 7, cùng σ=2 và tỷ trọng 0,5. Ở điểm 1, mật độ nhóm 1 khoảng 0,1995, nhóm 2 khoảng 0,00222; nhân cùng tỷ trọng rồi chia tổng cho responsibility nhóm 1 khoảng 0,989, nhóm 2 khoảng 0,011. Điểm 4 cách hai tâm như nhau nên mỗi nhóm 0,5. Điểm 7 đối xứng với điểm 1.

| Điểm | Trọng số thuộc nhóm 1 | Trọng số thuộc nhóm 2 |
|---|---:|---:|
| 1 | 0,989 | 0,011 |
| 4 | 0,500 | 0,500 |
| 7 | 0,011 | 0,989 |

E-step tính bảng trên. M-step tính lại tham số bằng chính các trọng số đó. Với nhóm 1: tổng trọng số 1,5, tỷ trọng mới 1,5/3 = 0,5. Tâm mới = (1×0,989 + 4×0,5 + 7×0,011)/1,5 ≈ 2,044. Phương sai mới = tổng trọng số nhân bình phương khoảng cách đến tâm mới / 1,5 ≈ 2,174 (trước khi cộng lượng ổn định). Nhóm 2 có tâm mới khoảng 5,956, phương sai tương tự. Tiếp tục E-step bằng các tham số mới, rồi M-step, tới khi log-likelihood cải thiện đủ nhỏ hoặc chạm giới hạn vòng.

**Likelihood** là mức mô hình giải thích dữ liệu quan sát theo mật độ hỗn hợp. Với các điểm, nhân mật độ hỗn hợp của từng điểm; do tích nhiều số nhỏ dễ gây vấn đề số học, dùng log rồi cộng. EM hướng tới làm tăng log-likelihood, không trực tiếp tối ưu Silhouette. Hội tụ không bảo đảm tìm nghiệm toàn cục.

Trong 10 chiều, covariance (hiệp phương sai) biểu thị cách các chiều biến thiên cùng nhau; `diag` chỉ giữ phương sai riêng theo mỗi chiều trong mỗi thành phần. Mô hình vẫn dùng đủ 10 cột, nhưng không biểu diễn trực tiếp tương quan giữa các chiều bên trong từng thành phần. `reg_covar=1e-5` cộng lượng nhỏ vào phương sai để tránh suy biến khi điểm gần như trùng nhau. `n_init=10`, `max_iter=500`. Code kiểm tra `converged_` và dừng báo lỗi nếu GMM chưa hội tụ.

Khi cần nhãn duy nhất, chọn thành phần có responsibility lớn nhất. Một doanh nghiệp có mức thuộc 0,51/0,49 nằm gần ranh giới theo mô hình hơn một doanh nghiệp 0,99/0,01; không diễn giải đó là xác suất phá sản, không phải độ tin cậy của báo cáo tài chính. Ví dụ EM trên để hiểu nguyên lý, không giả định biết xác suất thực của Apple; cần chạy `predict_proba` với cấu hình đã học mới biết.

**So sánh để vấn đáp:** K-means phân chia cứng theo tâm gần; GMM mô hình hóa phân bố, có xác suất thuộc thành phần và linh hoạt hơn về độ tản, nhưng nhiều tham số, phụ thuộc giả định Gaussian và có thể nhạy với khởi tạo. Trong bài, cả hai dùng cùng 10 tỷ số, cùng cách xử lý chính; điểm test cho thấy K-means tách nhóm tốt hơn theo hai thước đo nội bộ đã chọn, không chứng minh K-means luôn tốt hơn GMM.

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

### Hiểu sâu hơn hai thước đo và mốc so sánh

Với bốn điểm 1,2,8,9 chia {1,2} và {8,9}, điểm 2 có a=1 và b=6,5. Tử số b-a=5,5 đo khoảng cách đến nhóm khác lớn hơn nhóm mình bao nhiêu. Chia cho max(a,b) để chuẩn hóa về [-1,1]. Nếu a=b, điểm 0: ở gần hai nhóm ngang nhau. Nếu a=6,5 và b=1 thì điểm -0,846: theo khoảng cách, nó gần nhóm khác hơn. Silhouette không cần nhãn đúng; điểm trung bình cao vẫn có thể che các điểm gán không rõ. Với cụm một phần tử, quy ước điểm riêng bằng 0 trong thư viện; nếu cả tập chỉ có một cụm hoặc mỗi điểm một cụm thì không tính được điểm toàn tập theo điều kiện trong code.

DB (Davies–Bouldin) xét từng cụm thay vì từng điểm. Sᵢ là khoảng cách trung bình tới tâm trong cụm i; Mᵢⱼ là khoảng cách giữa hai tâm. (Sᵢ+Sⱼ)/Mᵢⱼ lớn khi nhóm rộng và/hoặc tâm gần. Chọn nhóm khác khó phân biệt nhất (tỷ số lớn nhất) rồi lấy trung bình qua mọi cụm. Đó là vì sao muốn DB nhỏ. Hai điểm số không phải độ chính xác phần trăm và có thể không đồng ý về thứ tự mô hình.

**Tại sao cần mốc xáo nhãn?** Nếu giữ 100 khách nhóm A, 20 khách nhóm B nhưng phát ngẫu nhiên 120 nhãn cho các khách, số lượng mỗi nhóm không đổi nhưng mất mối liên hệ với tọa độ. Trong bài, `permuted` làm tương tự trên test với seed cố định. Silhouette gần 0 sau xáo nhãn cho thấy cấu trúc của lần gán mô hình rõ hơn mốc này. Không được gọi một lần xáo là kiểm định ý nghĩa thống kê.

**Tự kiểm tra:** nếu tăng k, DB giảm nhưng Silhouette giảm và cụm nhỏ nhất dưới 5%, có tự động chọn cấu hình mới không? Không. Quy tắc của bài kiểm tra cỡ cụm trước, sau đó ưu tiên Silhouette dev, DB và k. Đây không phải tối ưu theo test hay theo SIC. [Xem tune và evaluate](src/analysis/models.py).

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

### ARI, NMI: tính một ví dụ từ đầu đến cuối

Ví dụ bốn công ty, ngành chia {A,B} và {C,D}, mô hình chia {A,C} và {B,D}. Có 6 cặp không thứ tự: AB, AC, AD, BC, BD, CD. Cùng ngành có AB, CD; cùng cụm có AC, BD; hai cặp AD, BC đều khác trong cả hai cách chia.

**Rand Index** đếm số cặp hai cách chia đồng ý (cùng/cùng hoặc khác/khác) chia tổng cặp. Ở ví dụ này 2/6. Tuy nhiên, hai cách chia ngẫu nhiên vẫn có thể đồng ý nhiều cặp, đặc biệt nếu có nhiều nhóm nhỏ. ARI điều chỉnh phần đồng thuận ngẫu nhiên.

Cách tính ARI qua bảng chéo nᵢⱼ: C(n,2)=n(n-1)/2 là số cặp có thể lấy từ n phần tử. Tổng C(nᵢⱼ,2) đếm các cặp cùng hàng và cùng cột. Tổng C(tổng hàng,2) đếm cặp cùng ngành, tổng C(tổng cột,2) đếm cặp cùng cụm. Trong ví dụ, bảng chéo là bốn ô đều bằng 1, nên số cặp cùng cả hai bằng 0; hai tổng theo hàng/cột đều bằng 2; tổng cặp là 6. Kỳ vọng ngẫu nhiên = 2×2/6 = 2/3. ARI = (0-2/3)/((2+2)/2-2/3) = -0,5. Chỉ số 1 nghĩa phân hoạch giống nhau bất kể tên nhãn, gần 0 nghĩa gần mức kỳ vọng ngẫu nhiên theo định nghĩa này.

**Entropy** đo mức không chắc chắn của một phân bố. Nếu trong túi có 5 thẻ đỏ và 5 thẻ xanh, chưa rút thẻ thì khó đoán màu hơn túi có 10 thẻ đỏ. Với hai màu cân bằng, H=-0,5 log₂(0,5)-0,5 log₂(0,5)=1 bit. Với tất cả đỏ, H=0. Với tỷ lệ 0,75/0,25, H≈0,811 bit. Log biến xác suất thành lượng thông tin: biến cố càng hiếm thì -log(p) càng lớn; nhân p để lấy mức thông tin trung bình.

**Mutual Information (MI)** hỏi biết nhóm tài chính làm giảm bất định về ngành bao nhiêu: I(SIC;Cụm)=H(SIC)-H(SIC|Cụm). Ví dụ trên, mỗi ngành có hai công ty nên H(SIC)=1 bit. Trong mỗi cụm vẫn có đúng một công ty mỗi ngành, nên H(SIC|Cụm)=1 bit và MI=0. Nếu cụm trùng ngành, biết cụm sẽ biết ngành, entropy có điều kiện bằng 0 và MI=1 bit. NMI chuẩn hóa MI theo entropy hai cách chia; sklearn mặc định lấy trung bình cộng hai entropy làm mẫu số. NMI từ 0 đến 1, không phải tỷ lệ đoán đúng ngành, không hiệu chỉnh kỳ vọng ngẫu nhiên như ARI.

**Phân biệt ba phép đo:** Silhouette dùng tọa độ 10 tỷ số và nhãn cụm; ARI/NMI dùng hai cách chia (SIC và nhãn cụm) mà không cần tọa độ; entropy theo ngành chỉ đọc tỷ trọng các cụm trong một hàng ngành. Một ngành chia đều không đủ để kết luận mọi ngành đều như vậy.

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

### Độ nhạy khác độ ổn định như thế nào?

Giả sử giữ nguyên 5 quán và k=2, lần một dùng ROA với thang gốc, lần hai chuẩn hóa bằng một quy tắc khác. Nếu các quán chuyển nhóm, đây là độ nhạy với lựa chọn xử lý. Ngược lại, nếu giữ nguyên quy tắc xử lý và k nhưng lấy bớt 20% quán train rồi học lại, việc nhóm thay đổi phản ánh độ ổn định với mẫu học.

Trong code, sensitivity chạy 2 lựa chọn chặn × 2 thang đo × 2 thuật toán = 8 dòng. Stability rút 80% train không hoàn lại, 20 lần, dùng cùng dev để so với nhãn tham chiếu của toàn train. Mỗi lần học lại median, mốc chặn, scaler và mô hình từ mẫu rút, không dùng mốc của toàn train. ARI so hai phân hoạch cùng các đối tượng dev nên không bị sai chỉ vì nhãn 0/1 đảo tên. Seed mô hình cố định để tập trung đo thay đổi mẫu. ARI trung bình gần 1 trong phép thử này không chứng minh mô hình ổn định qua các năm.

**Tự kiểm tra:** nếu đổi thang đo khiến Silhouette tăng từ 0,3951 lên 0,9664 nhưng nhóm nhỏ chỉ có 8 công ty, không kết luận chất lượng tăng gấp đôi. Khoảng cách đã thay đổi, và nhóm nhỏ không đạt ngưỡng nghiên cứu. Nếu chỉ còn một nhãn, ô điểm trống không phải điểm bằng 0.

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

### Isolation Forest: vì sao rừng cây tìm được điểm lạ?

Hãy tưởng tượng bốn điểm 1,2,3,100 trên một đường. Cắt tại 50, điểm 100 đứng riêng chỉ sau một lần; điểm 1 ở nhóm {1,2,3} cần thêm các lần cắt. Với nhiều cột, chọn ngẫu nhiên một cột và vị trí cắt giữa giá trị nhỏ nhất và lớn nhất của các điểm trong nút. Lặp đệ quy để tạo cây. Điểm dễ bị cô lập thường có đường đi ngắn (ít lần cắt). Một cây có thể cắt không may, nên dùng nhiều cây và lấy thông tin trung bình.

Bản chất điểm bất thường của Isolation Forest dựa trên độ dài đường đi kỳ vọng so với độ dài chuẩn theo kích thước mẫu. Dạng lý thuyết thường viết s(x,n)=2^(-E[h(x)]/c(n)). h(x) là chiều dài đường đi, c(n) là mốc chuẩn hóa theo cỡ mẫu; h ngắn thì s lớn. sklearn `score_samples` trả điểm theo quy ước ngược chiều điểm bất thường; code đổi dấu để cột `anomaly` càng lớn càng ưu tiên kiểm tra. Không đọc số điểm thành phần trăm xác suất báo cáo sai.

Vì mục tiêu tìm số cực đoan thật nên nhánh này không winsorize, không sử dụng đầu vào PCA và không xóa công ty khỏi mẫu phân cụm. Mã điền trung vị trên train, học 400 cây, tối đa 256 mẫu/cây, contamination="auto"; xếp hạng rồi lấy 10 ca đầu để đọc báo cáo. Cột inspect chỉ là gợi ý tỷ số xa trung tâm thứ hạng, không phải lời giải thích của cây.

**Ngoại lai thống kê khác lỗi dữ liệu:** một quán có doanh thu 1 triệu và lỗ 10 triệu có biên -1.000%, bất thường nhưng phép chia đúng. Cần xem chứng từ để biết tử số/mẫu số có đúng đơn vị, đúng kỳ và đúng phạm vi. Ngay cả khi số liệu khớp 10-K, chưa chứng minh toàn bộ báo cáo không có sai sót. [Code](src/analysis/prepare.py), [bảng đối chiếu](results/outlier_checks.csv).

## 11. Vì sao tách doanh nghiệp tài chính?

Với cửa hàng, hàng tồn kho bán đi và tiền thu từ khách giúp trả nợ ngắn hạn. Với ngân hàng, nhận tiền gửi và cho vay là hoạt động chính. Muốn hiểu rủi ro thanh khoản phải xem cả kỳ hạn và khả năng đáp ứng dòng tiền rút ra. So trực tiếp tỷ số thanh toán hiện hành của hai loại hình dễ gây hiểu nhầm. Nhóm SIC 6000–6799 rộng hơn riêng ngân hàng.

[Nhánh tài chính](results/fin_flow.csv) giữ 1.116 doanh nghiệp, sử dụng 5 tỷ số gồm ROA, ROE, nợ / tài sản, tiền / tài sản và CFO / tài sản. Ngưỡng 80% ở đây là đủ ít nhất 4 trong 5. Chia 669 train, 223 dev và 224 test.

**Điểm phải nói thẳng khi bảo vệ.** [Không k nào từ 2 đến 7](results/fin_selection_dev.csv) đạt điều kiện 5% trên cả train và dev. Quy tắc dự phòng chọn phương án có tỷ trọng cụm nhỏ nhất cao nhất. K-means k = 2 được chọn, nhưng cụm nhỏ trên dev vẫn chỉ có 10/223 ≈ 4,48%. [Toàn bộ nhánh](results/fin_profiles.csv) chia thành 62 và 1.054 doanh nghiệp. [Silhouette test](results/fin_test.csv) khoảng 0,6459. Kết quả này chỉ mang tính khám phá vì cụm lệch mạnh và đặc trưng khác bài chính.

### Tự giải thích nhánh tài chính bằng ví dụ

Một quán giữ tiền, hàng tồn kho và máy pha; một ngân hàng có các khoản cho vay là tài sản, tiền gửi của khách là nghĩa vụ phải trả. Tỷ lệ nợ cao của ngân hàng không thể đọc giống hoàn toàn tỷ lệ nợ của quán cà phê. Một số chỉ tiêu như tồn kho hoặc tài sản/nợ ngắn hạn có cách công bố hoặc ý nghĩa khác.

Vì thế nhánh SIC 6000–6799 chỉ dùng năm tỷ số chung. Lưu ý ngay cả năm tỷ số này cũng chưa bao quát hết thanh khoản, an toàn vốn hay rủi ro của tổ chức tài chính. Không dùng cụm nhánh tài chính để gắn nhãn an toàn/nguy hiểm.

Với 5 cột, ngưỡng đủ 80% nghĩa là ít nhất 4 cột. Nếu k từ 2 đến 7 đều không đạt 5% cho cụm nhỏ trên train và dev, code chọn cấu hình có tỷ trọng nhỏ nhất tốt nhất trong số các lựa chọn, sau đó mới áp dụng thứ tự điểm. Đây là phương án dự phòng chứ không phải một ứng viên đạt điều kiện chính. Cụm nhỏ không tự động vô ích, nhưng phải trình bày rõ giới hạn và không so điểm với nhánh chính như cùng một không gian 10 chiều.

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

### Đọc code theo dòng dữ liệu thay vì học thuộc tên hàm

| Bước | Input | Hàm/tệp thật | Output |
|---|---|---|---|
| Dựng bảng | 16 bảng Parquet theo quý | [build.py](src/build.py), extract/build | companies.csv, facts.csv.gz |
| Tạo đặc trưng | Bảng một hàng mỗi CIK | [prepare.py](src/analysis/prepare.py), ratios | 10 tỷ số (5 với tài chính) |
| Chọn và chia | Tỷ số gốc, SIC, assets | select/split | sample có cột split |
| Học phép biến đổi | train | Transform.fit/clean/apply | Mảng số đã điền, chặn, chuẩn hóa |
| Thử cấu hình | train và dev | [models.py](src/analysis/models.py), fit/tune | model, prep, nhãn dev, điểm |
| Chọn và kiểm tra | model đã chốt, test | evaluate | test.csv, gồm fitted và permuted |
| Mô tả | Mọi công ty đã lọc, mô hình cố định | [pipeline.py](src/analysis/pipeline.py), describe_clusters | assignments, profiles, bảng SIC |
| Kiểm tra ngoại lai | Tỷ số gốc của train | flag_outliers, [verify_sec.py](src/verify_sec.py) | Danh sách ca ưu tiên và bảng kiểm tra |

Học `fit` (học tham số), `transform` (biến đổi theo tham số) và `predict` (gán bằng mô hình đã học) là đủ để lần luồng xử lý. `NaN` biểu thị giá trị thiếu, không phải số 0; `DataFrame` là bảng có hàng/cột; boolean mask là dãy đúng/sai dùng lọc hàng. Pipeline là chuỗi các bước theo thứ tự, bước sau nhận kết quả từ bước trước.

Tại sao profile cụm không lấy trung vị sau chuẩn hóa? Vì người đọc cần ý nghĩa tài chính ban đầu. Code lấy trung vị từ các tỷ số quan sát được, không dùng giá trị điền thay để mô tả thực tế. Mô hình phân cụm dùng mảng đã xử lý; bảng profile dùng dữ liệu gốc nhưng nhãn từ mô hình. Nhãn C1/C2 được đánh lại theo ROA trung vị train thấp đến cao; không làm thay đổi thành viên của cụm.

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

### Câu hỏi đào sâu: tự trả lời trước khi mở gợi ý

1. **ROA và ROE đều chứa lãi, sao không bỏ một cái?** Hai mẫu số hỏi hai góc khác nhau: tổng nguồn lực và phần vốn chủ. Chúng tương quan cao nên thông tin có thể lặp; đồ án chưa chứng minh chọn bộ 10 đặc trưng là tối ưu. Có thể kiểm tra độ nhạy khi bỏ từng biến trong nghiên cứu tiếp.
2. **Tại sao không dùng số tiền tuyệt đối?** Muốn so cấu trúc thay vì chỉ quy mô. Tỷ số giúp so tương đối nhưng mất thông tin quy mô; lọc tài sản tối thiểu vẫn ảnh hưởng phạm vi.
3. **78 hay 2.738 công ty là mẫu?** 78 có đủ cả 18 khoản mục gốc trong 5.478; 2.738 là mẫu phi tài chính đạt các bộ lọc, trong đó cần 8/10 tỷ số. Không trộn mẫu số.
4. **Điền thiếu có tạo dữ liệu giả không?** Giá trị điền là ước lượng kỹ thuật cho đầu vào, không khẳng định giá trị thật. Báo cáo profile dùng số quan sát, và cần nói rõ hạn chế của imputation.
5. **Tại sao PCA giữ 46,87% mà vẫn chạy mô hình?** PCA chỉ tạo hình minh họa, mô hình dùng đủ 10 chiều. Đây không phải độ chính xác.
6. **K-means chọn tâm thế nào?** Gán về tâm gần theo Euclid, cập nhật trung bình vì trung bình tối thiểu tổng bình phương độ lệch. Lặp đến hội tụ/giới hạn; thử nhiều khởi tạo.
7. **GMM có phải K-means nhưng thêm xác suất không?** Không hoàn toàn. GMM tối ưu likelihood hỗn hợp các phân bố, xét tỷ trọng, tâm và phương sai. E-step tính responsibility, M-step cập nhật tham số.
8. **Silhouette 0,4357 là 43,57% dự đoán đúng?** Không, đây là trung bình điểm tách cụm theo khoảng cách. Không có nhãn cụm đúng để tính accuracy.
9. **Tại sao ARI với SIC thấp nếu K-means tốt hơn GMM?** Hai phép đo khác mục tiêu. Silhouette đánh giá sự gần gũi theo tỷ số; ARI đối chiếu cặp công ty theo ngành. Mức trùng yếu trong mẫu không có nghĩa ngành không liên quan gì tới tài chính.
10. **C1 có nên gọi là nhóm công ty xấu?** Không. C1 có ROA/CFO trung vị thấp trong kết quả K-means; tên mô tả phân bố, không phán xét từng doanh nghiệp hay dự báo tương lai.
11. **Nếu train bị đổi 20% thì sao?** Kết quả stability cho thấy mức đồng thuận cao trên dev trong 20 lần thử cấu hình cố định. Đó không phải thử nghiệm theo thời gian hoặc trên thị trường khác.
12. **40/40 khớp có chứng minh dữ liệu sạch tuyệt đối?** Không. Chỉ khớp các khoản mục đối chiếu trên 10 hồ sơ ưu tiên; không suy rộng ra mọi giá trị, không kiểm định gian lận.
13. **Nếu giảng viên hỏi vì sao chọn StandardScaler trước khi thấy điểm?** Đây là cấu hình chính quy định trong code, phù hợp việc so khoảng cách giữa các cột đã chặn đuôi. RobustScaler được thử để đo độ nhạy. Không nói đã chứng minh đây là cách tốt nhất cho mọi bài toán.
14. **Có thể dùng kết quả để dự báo công ty phá sản không?** Chưa. Đề tài phân cụm hồ sơ một kỳ, không có nhãn phá sản hay đánh giá dự báo theo thời gian. Có thể dùng để tìm nhóm so sánh và đặt giả thuyết.
15. **Điểm yếu nhất cần tự nhận là gì?** Bản sao dữ liệu chưa đối chiếu toàn bộ với ZIP gốc; lọc mẫu, điền thiếu, tỷ số tương quan, thang đo và thời gian một kỳ ảnh hưởng kết quả. Đề xuất kiểm tra thêm nguồn, nhiều kỳ, bộ đặc trưng và cấu hình; chưa được nói các kiểm tra mới đã thực hiện nếu chưa chạy.

**Bài tập không cần code:** tự viết một hồ sơ quán có tài sản 200, nợ 100, vốn chủ 100, doanh thu 160, lợi nhuận -8, CFO +10, tiền 40, PPE 60, tồn kho 20, tài sản ngắn hạn 80, nợ ngắn hạn 40 (đơn vị triệu). Tính đủ 10 tỷ số, giải thích vì sao lỗ nhưng CFO dương có thể xảy ra. Đáp án tự đối chiếu: ROA -4%, ROE -8%, margin -5%, current 2 lần, leverage 50%, turnover 0,8 lần, cash share 20%, PPE share 30%, CFO share 5%, inventory share 10%. Chưa đủ để gán cụm thật nếu chưa áp dụng đúng phép biến đổi đã học và mô hình.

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
