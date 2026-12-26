# DM26-09 — Phân cụm doanh nghiệp theo cấu trúc tài chính

**Bài toán:** Cùng ngành chưa chắc giống nhau về tài chính. Ta gom công ty theo 10 tỷ số tài chính, sau đó đối chiếu với ngành nghề để tìm những công ty có hồ sơ tương tự.

**Dữ liệu thật:** 5.478 doanh nghiệp nộp báo cáo năm trong 01/10/2025–30/09/2026. Mẫu chính sau lọc: 2.738 doanh nghiệp phi tài chính, 10 đặc trưng tài chính. Kỳ tài chính không nhất thiết trùng ngày nộp.

## Đọc theo thứ tự này (số ở cuối tên file)

**Bắt đầu bằng [ON_VAN_DAP_1.md](ON_VAN_DAP_1.md)**. Đọc xong 1 mới mở 2, rồi 3. File 4 kiểm tra yêu cầu của cô; tài liệu kỹ thuật và các sản phẩm nộp bài chỉ dùng để tham khảo.

| Bước | Tài liệu |
|---|---|
| 1. Hiểu bài toán, dữ liệu, từng cột và công thức | [Bắt đầu học — ON_VAN_DAP_1.md](ON_VAN_DAP_1.md) |
| 2. Khám phá dữ liệu (EDA), tiền xử lý | [KHAM_PHA_DU_LIEU_2.ipynb](notebooks/KHAM_PHA_DU_LIEU_2.ipynb) |
| 3. Phân cụm, đánh giá, ngoại lai và kết luận | [THUC_NGHIEM_3.ipynb](notebooks/THUC_NGHIEM_3.ipynb) |
| 4. Kiểm tra yêu cầu cô giao | [DOI_CHIEU_DE_CUONG_4.md](docs/DOI_CHIEU_DE_CUONG_4.md) |
| 5. Xem nguồn và cách dựng dữ liệu | [Tài liệu kỹ thuật](docs/data.md) |

## Sản phẩm đồ án

- [Notebook đầy đủ đã chạy của bản gốc](notebooks/DM26-09.ipynb).
- [Báo cáo PDF](BaoCao_DM26-09.pdf) · [Bản Word](BaoCao_DM26-09.docx).
- [Slide PDF](ThuyetTrinh_DM26-09.pdf) · [PowerPoint](ThuyetTrinh_DM26-09.pptx).
- [Dữ liệu gốc đã trích](data/companies.csv) · [Kết quả phân cụm](results/assignments.csv) · [Biểu đồ](results/figures/).
- [Mẫu minh chứng đóng góp cần nhóm xác nhận](docs/PHAN_CONG.md).

Bản này tổ chức lại nội dung học và chia notebook thành hai phần, dùng lại dữ liệu, code và kết quả thực nghiệm đã có. Các output (kết quả ô lệnh) trong hai notebook mới được giữ từ notebook đã chạy trước đó; ô bổ sung chưa chạy được đánh dấu rõ. Báo cáo và slide gốc được bảo toàn, không tuyên bố đã xuất lại chúng.

## Chạy lại

Dùng Python 3.13 (bản gốc ghi nhận 3.13.18). Từ thư mục gốc:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.analysis.pipeline --dev-only
python -m unittest discover -s tests -v
```

Mở KHAM_PHA_DU_LIEU_2.ipynb để khám phá dữ liệu. Chỉ khi đã khóa cấu hình trên tập chọn cấu hình (dev), mới chạy toàn bộ quy trình:

```bash
python -m src.analysis.pipeline
python src/verify_sec.py
```

Hoặc chạy notebook gốc bằng `jupyter execute --inplace --timeout=300 notebooks/DM26-09.ipynb` thay cho hai lệnh cuối. Không dùng tập kiểm tra cuối (test) để chọn cấu hình. Bản gốc ghi nhận khoảng 8 giây cho pipeline (quy trình xử lý), không tính tải dữ liệu và cài thư viện. Thời gian thực tế tùy máy.

Muốn tải lại dữ liệu, xem [docs/data.md](docs/data.md). Bản sử dụng là bản sao Parquet cố định vì máy SEC trả 403 lúc tải; không đưa 16 tệp nguồn lớn vào Git.

## Cấu trúc

`data/`: dữ liệu đã trích và ánh xạ tag; `src/`: mã dựng dữ liệu và thuật toán; `notebooks/`: notebook (tệp gồm lời giải, mã và kết quả); `results/`: CSV (bảng dữ liệu) và PNG (hình); `tests/`: kiểm thử; `docs/`: tài liệu và đối chiếu đề cương.

AI: OpenAI Codex và ChatGPT hỗ trợ code/tài liệu, rà soát và trình bày. Thành viên tự kiểm chứng, hiểu bài và xác nhận đóng góp thật; không tự tạo chữ ký, lịch sử đóng góp hoặc số liệu mới không có bằng chứng.
