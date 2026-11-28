# 09 — Checklist hoàn thành và nộp bài

[← Về mục lục](README.md) · [Yêu cầu Đề tài 10](01_YEU_CAU_DE_TAI_10.md) · [Mẫu ghi bằng chứng](10_MAU_DIEN_NHANH.md)

**Chưa đủ để nộp.** `[x]` chỉ xác nhận đúng đầu ra ghi trên dòng; kiểm thử giả lập và demo tham chiếu không thay cho thí nghiệm trên review nhóm tự thu. Khi đóng một mục còn thiếu, ghi đường dẫn, commit hoặc nơi lưu bằng chứng nội bộ để người khác kiểm lại.

## Đã có trong repo

- [x] Phạm vi nhóm chọn: Shopee Việt Nam, dữ liệu nhóm tự thu được phép và tự gán nhãn theo nội dung. Có bản nháp đăng ký và bảng đối chiếu đề bài.
- [x] Mã xuất hai phiếu nhãn không có sao, phân xử bất đồng, thống kê đồng thuận/kappa; chuẩn bị và kiểm trùng tập chia, khóa train/test bằng manifest.
- [x] Mã tạo 5 biểu đồ trên train, chạy Dummy, baseline TF-IDF + Logistic Regression và hai mô hình so sánh (LinearSVC, ComplementNB); chọn bằng CV trên train, đo test sau khi khóa lựa chọn.
- [x] Demo nhập một câu/CSV, xuất kết quả và hiển thị đánh giá khi có artifacts. Có CSV tự viết để thử ca hợp lệ và ca lỗi.
- [x] `pip check`, 35/35 unit tests và kiểm toàn luồng bằng dữ liệu giả lập đã qua. Đây là bằng chứng kỹ thuật, không phải số liệu nghiên cứu hoặc nghiệm thu bản nộp.
- [x] Có [báo cáo Word nháp](../reports/Bao_cao_nhap.docx) và [slide nháp](../reports/Slide_bao_ve_nhap.pptx).

## Demo tham chiếu — đã kiểm trên máy, không tính là mốc nghiên cứu

- [x] Đối chiếu SHA-256 tệp Kaggle v1 và QA train/test: 9.599 review, chia 7.679 train / 1.920 test. Dùng nhãn có sẵn của bên công bố.
- [x] Chạy 5 hình EDA trên train và đánh giá 4 mô hình trên split tham chiếu riêng. Pipeline demo là TF-IDF + LinearSVC; không đưa điểm của bản này vào báo cáo tự thu.
- [x] Kiểm app nạp pipeline, dự đoán một câu, xử lý CSV mẫu và hiển thị bảng đánh giá. Có cảnh báo nguồn tham chiếu và [lệnh mở/tái tạo trong README](../README.md#demo-tạm-với-bộ-shopee-công-khai). Tệp nguồn, split và mô hình chỉ lưu local.

## Còn thiếu để nộp — dữ liệu nhóm tự thu

### 1. Chốt nguồn và xác nhận đề tài

- [ ] **Đang chặn: nhận file xuất được phép hoặc xác nhận kênh thực sự trả văn bản review.** Nhóm đã được thông báo có quyền, nhưng chưa ghi nhận kênh/phạm vi cụ thể; lần thử một trang thu được **0 review**. Lưu xác nhận quyền xử lý/chia sẻ ở nơi riêng, không đẩy giấy tờ hay dữ liệu thô lên Git.
- [ ] Xác nhận đăng ký Đề tài 10, nguồn/phạm vi, mẫu/BM06 nếu có, deadline và nơi nộp với giảng viên. Hiện chưa có xác nhận được ghi nhận; nếu đã có, chỉ bổ sung bằng chứng chứ không cần đăng ký lại.
- [ ] Chốt ngành hàng, sản phẩm, thời gian và cách lấy mẫu trong phạm vi được phép; rà nhận diện và cập nhật nguồn, phiên bản/hash, số dòng/cột, kiểu và mức thiếu trong [Data Card](DATA_CARD.md).

### 2. Gán nhãn và chuẩn bị dữ liệu tự thu

- [ ] Hai người gán độc lập; người thứ ba phân xử. Lưu số lượng từng nhãn, số mẫu trung tính/mơ hồ bị loại và mức đồng thuận/kappa (ghi lý do nếu kappa không xác định).
- [ ] Có log làm sạch trước/sau, phân bố theo lớp, seed và manifest; QA xác nhận không giao ID/nội dung giữa train/test, đủ mẫu mỗi lớp để chạy CV và đánh giá.
- [ ] Có **ít nhất 5 hình trên train**, CSV nguồn và nhận xét của nhóm; nêu phạm vi mẫu thay vì suy rộng ra cả sàn.

### 3. Chạy thực nghiệm và demo trên mẫu tự thu

- [ ] Lưu bảng CV và quyết định chọn trước khi mở test; ghi seed, phiên bản môi trường và số chiều TF-IDF. Báo baseline riêng, hai mô hình so sánh và đối chứng Dummy.
- [ ] Đánh giá trên test đã khóa: macro-F1, bảng từng lớp, ma trận nhầm lẫn; đọc lỗi thật đã ẩn nhận diện và tách rõ ví dụ tự viết. Không chọn lại mô hình theo test.
- [ ] Nạp pipeline đúng phiên bản; kiểm nhập câu hợp lệ/rỗng, CSV hợp lệ/lỗi, tải xuống và đối chiếu số trên giao diện với artifacts. Lưu ảnh hoặc biên bản nghiệm thu được phép chia sẻ.

### 4. Hoàn thiện và kiểm bản sẽ nộp

- [ ] Hoàn thiện báo cáo/slide bằng số thật. Ghi vị trí trả lời đủ **5 câu đề tài + 8 câu chung**, kiểm trích nguồn và giới hạn, mở Word/PDF/PPTX để rà bố cục và số liệu.
- [ ] Ghi đóng góp thực tế, người kiểm chéo và cập nhật [khai báo AI](AI_USAGE.md); cả nhóm luyện giải thích kết quả, chạy demo và vấn đáp.
- [ ] Người khác chạy từ clone mới hoặc máy thứ hai theo README, dùng dữ liệu/artifacts đúng quyền; ghi commit, môi trường và kết quả đối chiếu. Đây là bản chạy thật, không dùng kết quả smoke để thay thế.
- [ ] Khóa commit/tag hoặc ZIP theo cách giảng viên yêu cầu; kiểm quyền đọc link, loại cache/venv/thông tin riêng tư; cả nhóm mở đúng bộ sẽ nộp và lưu xác nhận nộp.
