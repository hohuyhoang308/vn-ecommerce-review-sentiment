# 08 — Phân công bốn thành viên và lịch bàn giao

[← Về mục lục](README.md) · [Tiếp: checklist nộp →](09_CHECKLIST_NOP_BAI.md)

Phân công dưới đây là điểm bắt đầu. Khi đổi việc, sửa bảng và ghi người thực hiện thật trong nhật ký. Điền deadline chính thức ngay khi có; lịch 14 ngày là gợi ý tính từ ngày nhóm bắt đầu.

## 1. Mỗi người có phần riêng và đầu ra cụ thể

| Thành viên | Chịu trách nhiệm | File/đầu ra | Người nhận và kiểm |
|---|---|---|---|
| **Hồ Huy Hoàng** | Tạo repo/issue, đăng ký, khóa phạm vi, kiểm đủ yêu cầu, viết giới thiệu/kết luận, tổng hợp báo cáo/slide, nghiệm thu gói nộp. | Đề cương và phản hồi, `docs/TEAM_LOG.md`, báo cáo, slide, checklist đã soát. | Nguyên thử nộp/chạy theo README; cả nhóm đối chiếu báo cáo. |
| **Trần Tuấn Anh** | Lấy dữ liệu, trích nguồn, rà nhãn, viết làm sạch, khóa chia tập và làm EDA; chuẩn bị phần tiếng Việt cùng Khoa. | `src/prepare_data.py` hoặc notebook chạy được, Data Card, log/split manifest, `notebooks/01_eda.ipynb`, ≥5 hình + CSV nguồn. | Khoa đọc schema/reproduce split; Hoàng đối số hình. |
| **Nguyễn Hoàng Anh Khoa** | Viết pipeline, baseline Dummy + LR, LinearSVC/CNB, CV/tuning, test, đọc lỗi, xuất model và metadata. | `src/train.py`, `src/evaluate.py` hoặc notebook chạy được, bảng CV/test, ảnh, pipeline, phân tích lỗi. | Nguyên nạp pipeline; Tuấn Anh đọc chéo phần chống rò rỉ và nhãn. |
| **Trần Trung Nguyên** | Chốt giao diện nhập câu/file, tích hợp model, test, chuẩn bị demo và kiểm trên máy khác; viết phần triển khai. | `app.py`, CSV mẫu, kiểm thử/ảnh, hướng dẫn chạy demo, slide demo. | Hoàng dùng README để chạy trên máy khác; Khoa đối nhãn từ app và pipeline. |
| **Cả nhóm** | Tự viết và kiểm phần mình, đóng góp thực, khai báo AI, tập bảo vệ; nếu mở rộng Tiki, hai người đọc/gán độc lập và người thứ ba phân xử. | Log việc đã thực hiện, ghi chú review chéo, lần chạy đã chốt, câu trả lời và minh chứng. | Cả bốn xác nhận bản cuối. |

## 2. Lịch đề xuất 14 ngày

| Ngày | Việc song song | Khi nào coi như qua mốc |
|---|---|---|
| 1 | Hoàng đăng ký/tạo repo; Tuấn Anh thử tải Shopee; Khoa cài Python; Nguyên chốt hợp đồng CSV và khung app. | Đọc được file mẫu thật và hiểu hai nhãn. Có câu hỏi nghiên cứu, danh sách trách nhiệm và lịch. |
| 2–4 | Tuấn Anh kiểm dữ liệu/nhãn, làm sạch/chia tập, vẽ nháp EDA. Khoa dựng pipeline và chạy nhỏ trên phần train được bàn giao. Nguyên dựng nhập câu/CSV. Hoàng tạo dàn báo cáo. | Data Card/log có số thực, ID/text không giao train/test; schema đọc được, ít nhất hình EDA khởi đầu đã chạy. |
| 5–7 | Tuấn Anh hoàn thiện 5 hình; Khoa chạy Dummy, LR, LinearSVC và CNB, tune trên CV, chốt mô hình. Nguyên kiểm thông báo lỗi CSV. Hoàng viết phần yêu cầu và đọc chéo. | Có bảng CV đủ 4 hàng, config/seed, `selection.json` trước test. |
| 8–9 | Khoa đánh giá test và bàn giao đúng pipeline; Nguyên tích hợp/demo; Tuấn Anh và Khoa đọc lỗi thật, Hoàng ghép số liệu. | App nạp được model; bảng test, confusion matrix và `error_analysis.md` đi kèm cùng phiên bản. |
| 10–11 | Mỗi người viết phần báo cáo; Hoàng tổng hợp. Nếu cốt lõi xong và đã chốt phạm vi, làm thử Tiki theo [03](03_DU_LIEU_VA_GAN_NHAN.md). | Báo cáo trả lời 5 câu riêng, có đủ bảng, biểu đồ và giới hạn. Không thiếu kết quả chính vì làm phần mở rộng. |
| 12–13 | Chạy trên máy thứ hai/môi trường sạch, chỉnh README, chụp bằng chứng, xây slide và luyện vấn đáp ít nhất một vòng. | Người không viết phần cài đặt chạy được, câu hỏi yếu đã có câu trả lời, báo cáo/slide trùng số. |
| 14 | Khóa bản nộp, tạo Git link hoặc ZIP, mở tệp đã đóng gói kiểm lần cuối. | Checklist [09](09_CHECKLIST_NOP_BAI.md) đạt, cả nhóm lưu được bản nộp và mã phiên bản. |

**Điểm phụ thuộc:** pipeline chính thức đợi split khóa; app hoàn thiện đợi pipeline/metadata; báo cáo kết quả đợi artifacts. App khung, báo cáo lý thuyết và hướng dẫn cài có thể làm từ ngày 1. Khi chậm, cắt mở rộng đa sàn nếu không bắt buộc, nâng cấp UI và thử model phức tạp; giữ dữ liệu, EDA, baseline, hai mô hình, test, lỗi và bộ nộp.

## 3. Cách giao việc và theo dõi

- Mỗi issue ghi: mục tiêu, đầu vào, một người phụ trách, file bàn giao, điều kiện đạt, deadline, người kiểm. Ví dụ: “T-03 khóa split: chạy từ JSONL, tạo train/test và manifest; không giao nhau theo ID/text; Khoa kiểm đọc.”
- Mỗi khi bàn giao, gửi ở kênh nhóm hoặc issue: `đã làm → link commit/file → cách kiểm → vướng gì`. Chốt phiên bản theo commit hoặc mã lần chạy.
- Nếu phải đổi nguồn, nhãn hoặc schema sau khi chia tập, họp nhanh và ghi lý do, tạo phiên bản dữ liệu mới và chạy lại các bước chịu ảnh hưởng. Giữ số liệu và ảnh cùng phiên bản.
- Mẫu điền Data Card, nhật ký, issue và AI usage ở [10](10_MAU_DIEN_NHANH.md).
