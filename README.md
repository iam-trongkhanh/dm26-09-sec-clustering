# DM26-09 · Cùng ngành có cùng cấu trúc tài chính?

[Notebook đã chạy](notebooks/DM26-09.ipynb) · [Báo cáo](BaoCao_DM26-09.pdf) · [Slide PDF](ThuyetTrinh_DM26-09.pdf) · [PowerPoint có lời thuyết trình](ThuyetTrinh_DM26-09.pptx) · [Bản Word](BaoCao_DM26-09.docx) · [Ôn vấn đáp](ON_VAN_DAP.md) · [Nguồn và từ điển dữ liệu](docs/data.md)

Trong **431 doanh nghiệp SIC 28**, K-means chia gần đều thành hai nhóm (212 và 219). ROA trung vị của hai nhóm trong chính ngành này lần lượt là **−43,85% và +1,45%**. Khi tìm doanh nghiệp để so sánh, ngoài mã ngành, nên xem cả khả năng sinh lời, vòng quay tài sản và dòng tiền hoạt động.

![Trung vị các tỷ số theo hai cụm K-means trên toàn mẫu phi tài chính](results/figures/10_profiles.png)

## Đọc kết quả

Dữ liệu gồm 5.478 CIK có hồ sơ 10-K trong bốn quý từ quý IV/2025 đến quý III/2026. Sau lọc còn 2.738 doanh nghiệp phi tài chính và 1.116 doanh nghiệp tài chính để phân tích riêng. Chưa kiểm tra độc lập tình trạng niêm yết của từng CIK.

| Câu hỏi | Kết quả và bằng chứng |
|---|---|
| Có những nhóm nào? | [K-means trên toàn mẫu chính](results/profiles.csv) có C1 lỗ sâu, nhiều tiền mặt (535 doanh nghiệp) và C2 dòng tiền dương, vòng quay cao hơn (2.203). Tên cụm mô tả trung vị. |
| Cụm có trùng ngành? | Trên [548 doanh nghiệp test](results/test.csv), Silhouette của K-means và GMM là 0,436 và 0,350 nhưng ARI so với SIC đều gần 0,002. Theo entropy chuẩn hóa trong các ngành có ít nhất 30 doanh nghiệp, [K-means](results/sic_KMeans.csv) xếp SIC 28 phân tán nhất, [GMM](results/sic_GMM.csv) xếp SIC 38. |
| Có lỗi ở ngoại lai? | [Mười hồ sơ EDGAR](results/outlier_checks.csv) khớp 40/40 giá trị đã đối chiếu. Chưa xác nhận lỗi trích xuất trong 10 ca này. Kết quả chỉ áp dụng cho các trường và hồ sơ đã kiểm tra. |
| Xử lý đuôi và chuẩn hóa ảnh hưởng thế nào? | Trên [dev](results/sensitivity_dev.csv), K-means dùng RobustScaler sau chặn đuôi đạt Silhouette 0,966 nhưng cụm nhỏ chỉ có 8/548 doanh nghiệp. Khi bỏ chặn đuôi với cùng phép chuẩn hóa, dev chỉ còn một nhãn. |

[Nhánh tài chính](results/fin_profiles.csv) dùng năm tỷ số. Không k nào đạt ngưỡng cỡ cụm tối thiểu 5% trên cả train và dev. Quy tắc dự phòng chọn k = 2 với mức thấp nhất 4,48% trên dev. Chỉ nên xem đây là kết quả thăm dò.

## Chạy lại

Dùng **CPython 3.13** (đã kiểm tra với 3.13.18). Chạy lệnh từ thư mục chứa README. Các phiên bản thư viện nằm trong [requirements.txt](requirements.txt).

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Trên Windows PowerShell, tạo môi trường bằng `py -3.13 -m venv .venv` và kích hoạt bằng `.\.venv\Scripts\Activate.ps1`.

**Cách 1 · Chạy notebook.** Sau khi cài môi trường, không cần mạng. Notebook gọi quy trình phân tích, đối chiếu hồ sơ rồi hiển thị các bảng và hình. Lệnh cập nhật kết quả ngay trong notebook.

```sh
jupyter execute --inplace --timeout=300 notebooks/DM26-09.ipynb
python -m unittest discover -s tests -v
```

**Cách 2 · Chạy từng bước.** Dùng khi chỉ cần cập nhật CSV và PNG hoặc muốn theo dõi từng công đoạn.

```sh
python -m src.analysis.pipeline
python src/verify_sec.py
python -m unittest discover -s tests -v
```

- Trên máy kiểm tra, chạy notebook mất khoảng 8 giây. Quy trình phân tích riêng mất khoảng 8 giây, kiểm tra dữ liệu và chạy 10 kiểm thử mất vài giây. Tốc độ phụ thuộc phần cứng, chưa tính cài đặt và tải dữ liệu.
- Hai cách đều ghi lại `results/` và `data/checks.csv`. Không cần chạy cả hai. Kết quả kiểm tra dự kiến gồm 5.478 CIK, 68.381 giá trị khớp giữa hai dạng bảng, 9/9 số liệu của ba hồ sơ mẫu và 40/40 số liệu của mười ngoại lai.
- Khi thử nghiệm, `python -m src.analysis.pipeline --dev-only` dừng trước bước đánh giá test. Lệnh chỉ cập nhật các bảng phát triển. Không dùng các tệp test có sẵn để chọn cấu hình.
- Muốn dựng lại từ đầu, làm theo [các bước lấy 16 tệp và kiểm tra SHA-256](docs/data.md) trước khi chạy phân tích. Không cần đưa dữ liệu thô lên Git.

## Dữ liệu và cách đánh giá

Nguồn gốc là [SEC Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets). Trang SEC công bố dữ liệu kèm tuyên bố miễn trừ và không ghi giấy phép riêng. Lần tải ngày **23/12/2026 (GMT+7)** gặp HTTP 403 ở máy chủ SEC, nên dùng [bản sao Parquet cố định](https://huggingface.co/datasets/syncster-data/economic-data/tree/10990903244941e14a354db9882057f32968a2a7/sec/financial_statements). Xem [giới hạn sử dụng và cách đối chiếu](docs/data.md).

Mỗi CIK đóng góp một hồ sơ. Chia train/dev/test khoảng 60/20/20 với seed 42. Các biến đổi và mô hình được học trên train. Dev dùng chọn k từ 2 đến 7, đo độ nhạy và [độ ổn định qua 20 lần lấy mẫu](results/stability_dev.csv). Test dành cho cấu hình cố định. [Bảng nhãn](results/assignments.csv), [hồ sơ cụm](results/profiles.csv) và [điểm toàn mẫu](results/all_scores.csv) phục vụ mô tả. Phân tích một kỳ chưa cho biết doanh nghiệp có chuyển nhóm theo thời gian hay không.

| Đường dẫn | Nội dung |
|---|---|
| [data/](data/) | Bảng rộng, bảng dài nén, ánh xạ tag, thống kê lọc, độ phủ và mốc đối chiếu |
| [src/build.py](src/build.py) · [src/verify_sec.py](src/verify_sec.py) | Lấy bốn bảng theo quý, lọc, xoay bảng và đối chiếu 10-K |
| [src/analysis/](src/analysis/) | Công thức, chia mẫu, mô hình, đánh giá, xuất bảng và hình |
| [notebooks/](notebooks/) | Notebook chạy trọn quy trình từ dữ liệu đã trích, có kết quả và diễn giải |
| [results/](results/) · [figures/](results/figures/) | Các bảng CSV và 10 hình PNG. Tiền tố `fin_` chỉ nhánh tài chính |
| [tests/](tests/) | Kiểm thử bộ lọc SEC, tỷ số, tách mẫu, xử lý thiếu và tính nhất quán của kết quả |

**Khai báo AI.** OpenAI Codex hỗ trợ lập trình, kiểm thử, đối chiếu bảng kết quả và soạn tài liệu. Các mốc kiểm tra có liên kết tới từng hồ sơ 10-K để người đọc có thể đối chiếu độc lập.
