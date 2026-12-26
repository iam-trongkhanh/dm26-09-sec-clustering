# Đối chiếu đề cương DM26-09

Nguồn: [Đề cương của giảng viên](https://drive.google.com/file/d/1SlcWP3HIwifYhUx7bSVOoBIGNYp1uPCL/view), mục DM26-09 và phần 4–7. Đọc [tài liệu học](../ON_VAN_DAP_1.md) trước.

## Mục tiêu và thực nghiệm

| Yêu cầu | Minh chứng hiện có | Ghi chú |
|---|---|---|
| M1 — SUB, NUM, TAG, PRE; khóa, form, USD, coreg, qtrs, ddate | [build.py](../src/build.py), [data.md](data.md), [Notebook 01](../notebooks/KHAM_PHA_DU_LIEU_2.ipynb) | Đúng quy tắc trong code đã rà soát |
| M2 — Tag thay thế và độ đủ chỉ tiêu | [mapping.csv](../data/mapping.csv), [coverage.csv](../data/coverage.csv) | 31 quy tắc; 78 đủ 18 khoản mục |
| M3 — Tỷ số, mẫu số, winsorize, tách tài chính | [prepare.py](../src/analysis/prepare.py), [ratio_quality_train.csv](../results/ratio_quality_train.csv) | Ngưỡng hiện tại ≥80% tỷ số, khác gợi ý ≥80% khoản mục; cần xác nhận với cô hoặc thực nghiệm ngưỡng nghiêm hơn |
| M4 — K-means + GMM, chọn k | [selection_dev.csv](../results/selection_dev.csv), [models.py](../src/analysis/models.py) | Thử 2–7; chọn k=2 theo quy tắc |
| M5 — ARI/NMI và bảng chéo SIC | [test.csv](../results/test.csv), [KMeans](../results/sic_KMeans.csv), [GMM](../results/sic_GMM.csv) | Có hai thuật toán |
| M6 — Isolation Forest, 10 ca thủ công | [outlier_checks.csv](../results/outlier_checks.csv) | 40/40 khoản mục khớp theo đối chiếu đã lưu; không tự xác minh lại trực tuyến |
| M7 — Hồ sơ, tên cụm | [profiles.csv](../results/profiles.csv) | Tên mô tả trung vị |
| Đối chiếu ≥3 công ty gốc | [checks.csv](../data/checks.csv), [verify_sec.py](../src/verify_sec.py) | 9/9 giá trị theo đối chiếu đã lưu |
| EDA 5–8 biểu đồ + nhận định | [Notebook 01](../notebooks/KHAM_PHA_DU_LIEU_2.ipynb), [hình 01–06](../results/figures/) | Sáu hình: độ phủ, thiếu, đuôi, ROA theo SIC, tương quan, PCA |
| Winsorize có/không × Standard/Robust | [sensitivity_dev.csv](../results/sensitivity_dev.csv) | Đủ 8 cấu hình; Standard là chính, Robust là nhánh thử |
| Độ ổn định | [stability_dev.csv](../results/stability_dev.csv) | 20 lần lấy lại 80% train |
| Mở rộng | [fin_profiles.csv](../results/fin_profiles.csv) | Phân riêng 1.116 công ty tài chính; nhóm nhỏ không đạt 5%, chỉ thăm dò |
| Q1–Q4 | [Mục 6 tài liệu học](../ON_VAN_DAP_1.md#6-kết-quả-thực-nghiệm--trả-lời-bốn-câu-hỏi) | Đều có bảng số liệu và giới hạn |

## Bảy sản phẩm bàn giao

| Sản phẩm | Tình trạng |
|---|---|
| Báo cáo PDF 15–25 trang chính, 7 chương, TNR 13, A4, giãn 1,3, ≥3 tài liệu tham khảo | [PDF gốc](../BaoCao_DM26-09.pdf), [Word gốc](../BaoCao_DM26-09.docx) còn nguyên. Chưa kiểm tra lại số trang, định dạng, toàn bộ trích dẫn hoặc xuất PDF mới trong lần này. |
| Mã nguồn và notebook có output | [Notebook gốc](../notebooks/DM26-09.ipynb), [Notebook 01](../notebooks/KHAM_PHA_DU_LIEU_2.ipynb), [Notebook 02](../notebooks/THUC_NGHIEM_3.ipynb), [src](../src/). Hai notebook tách từ bản đã chạy; ô mới chưa chạy. |
| Dataset hoặc hướng dẫn tải | [data.md](data.md), [data](../data/). Bản sao cố định do SEC trả 403; chưa đối chiếu toàn bộ ZIP gốc. |
| README, requirements, thời gian, cấu trúc | [README](../README.md), [requirements](../requirements.txt) |
| Biểu đồ, bảng | [results](../results/) |
| Slide 10–12 trang | [PDF gốc](../ThuyetTrinh_DM26-09.pdf), [PPTX gốc](../ThuyetTrinh_DM26-09.pptx). Chưa xác minh lại số slide/định dạng, không tạo slide mới lần này. |
| Phân công, chữ ký, nhật ký, commit, đánh giá chéo | [Mẫu cần nhóm điền thật](PHAN_CONG.md). Chưa có xác nhận; không tự điền hoặc ký. |

**Không tự chấm 100/100.** Các kết quả trên là dữ liệu/code/đối chiếu đã có; không phải một lần chạy Python mới. Cần nhóm chạy lại và tự giải thích khi vấn đáp. Đề cương nhóm 2 người cho phép giảm 10–12 chỉ tiêu/6–8 tỷ số và bỏ mở rộng; bản này giữ 18/10 và mở rộng để bảo toàn kết quả hiện có.
