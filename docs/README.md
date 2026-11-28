# Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm

[← Về trang chính của repo](../README.md)

**Học phần:** Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)  
**Nhóm:** Hồ Huy Hoàng · Trần Tuấn Anh · Nguyễn Hoàng Anh Khoa · Trần Trung Nguyên

Xem [README của repo](../README.md#cài-và-chạy-thử-không-cần-tải-dữ-liệu) để chạy thử luồng đã có mà không cần dữ liệu thật. Bên dưới là hướng dẫn phạm vi, thí nghiệm, demo, phân công và checklist nộp. Xem [Data Card](DATA_CARD.md) cho thông tin đã kiểm chứng về tệp Shopee v1.

## Bắt đầu ở đây

**Buổi đầu tiên, khoảng 60–90 phút:**

1. **Cả nhóm (15 phút):** Đọc [01 — Đọc yêu cầu của học phần](01_YEU_CAU_DE_TAI_10.md), chốt mục tiêu dự đoán cảm xúc từ **nội dung** đánh giá sản phẩm trên các sàn phổ biến tại Việt Nam, bắt đầu với Shopee Việt Nam. Hoàng ghi các câu hỏi còn thiếu và gửi giảng viên theo [02 — Đăng ký đề tài](02_DANG_KY_VA_KHOI_DONG.md).
2. **Hoàng + Tuấn Anh (25 phút):** Tạo repo riêng và thử tải/đọc dữ liệu Shopee Việt Nam theo [03 — Dữ liệu](03_DU_LIEU_VA_GAN_NHAN.md). In tên cột, số dòng, phân bố nhãn; đọc một số bình luận để kiểm tra nhãn. Chạy bằng dữ liệu thật, chưa cần viết app.
3. **Khoa + Nguyên (25 phút, có thể song song):** Khoa cài Python/thư viện, chuẩn bị notebook thử baseline TF-IDF + Logistic Regression; Nguyên chốt tên cột CSV `text`, lên luồng demo và tự viết 5 đánh giá mẫu. Có thể dựng màn hình trước khi có mô hình; chỉ hiển thị kết quả khi mô hình thật sẵn sàng.
4. **Cả nhóm (15 phút):** Ghi nguồn, số liệu đã kiểm tra, quyết định về phạm vi hai nhãn và người phụ trách mỗi đầu ra trong `docs/TEAM_LOG.md` của repo mới. Tạo issue cho từng mốc theo [08 — Phân công và tiến độ](08_PHAN_CONG_VA_TIEN_DO.md).

**Kết thúc buổi đầu cần có:** repo có README nháp, 4 người có quyền làm việc, một lần đọc dữ liệu thành công (hoặc đã ghi rõ lỗi cần xử lý), danh sách câu hỏi nghiên cứu, mốc họp tiếp theo và người chịu trách nhiệm từng phần.

## Bản đồ tài liệu A–Z

| Đọc | Tài liệu | Dùng để làm gì |
|---|---|---|
| 1 | [Yêu cầu chính thức của Đề tài 10](01_YEU_CAU_DE_TAI_10.md) | Đối chiếu PDF của học phần, năm câu hỏi của đề tài và đầu ra cần có. |
| 2 | [Đăng ký và khởi động](02_DANG_KY_VA_KHOI_DONG.md) | Chốt phạm vi, câu hỏi nghiên cứu, thông tin gửi giảng viên và cấu trúc repo. |
| 3 | [Dữ liệu và gán nhãn](03_DU_LIEU_VA_GAN_NHAN.md) | Lấy dữ liệu thật, kiểm quyền sử dụng, quy đổi số sao, làm sạch và khóa tập chia. |
| 4 | [EDA và chuẩn bị văn bản](04_EDA_VA_TIEN_XU_LY.md) | Vẽ 5 biểu đồ có nhận xét và xây quy trình TF-IDF tránh rò rỉ. |
| 5 | [Huấn luyện và đánh giá](05_HUAN_LUYEN_VA_DANH_GIA.md) | Chạy baseline + 2 mô hình, tuning, chốt mô hình, đánh giá và đọc lỗi. |
| 6 | [Demo Streamlit và kiểm thử](06_DEMO_STREAMLIT_VA_KIEM_THU.md) | Chốt giao diện nhập câu/CSV, cách nạp pipeline và ca demo. |
| 7 | [Báo cáo, slide và bảo vệ](07_BAO_CAO_SLIDE_VA_BAO_VE.md) | Viết từng chương, lưu bằng chứng và chuẩn bị vấn đáp. |
| 8 | [Phân công và tiến độ](08_PHAN_CONG_VA_TIEN_DO.md) | Giao đúng người, đúng file và đúng thời điểm bàn giao. |
| 9 | [Checklist trước khi nộp](09_CHECKLIST_NOP_BAI.md) | Kiểm độ đầy đủ, cài thử trên máy khác và chốt repo/ZIP. |
| 10 | [Mẫu điền nhanh](10_MAU_DIEN_NHANH.md) | Copy mẫu Data Card, issue, nhật ký, khai báo AI và kiểm tái lập. |

**Lộ trình kỹ thuật:** Chốt nguồn và nhãn → làm sạch, chia tập → EDA trên train → hai mốc baseline và hai mô hình so sánh → chọn bằng CV trên train → đánh giá test → đưa đúng pipeline lên demo → nghiệm thu bài nộp. Nhóm có thể làm khung app, báo cáo và README song song.

- **Bản tối thiểu nhóm nên nhắm tới:** Shopee Việt Nam làm nguồn chính, hai nhãn (tích cực/tiêu cực), năm biểu đồ, baseline TF-IDF + Logistic Regression, Dummy đối chứng và hai mô hình so sánh, kết quả đánh giá có phân tích lỗi, notebook hoặc mã chạy lại được, demo local, báo cáo/slide và nhật ký nhóm.
- **Việc cần chốt với giảng viên:** yêu cầu riêng của Đề tài 10 (ngôn ngữ, nguồn, số nhãn, phân tích theo khía cạnh nếu có), mẫu báo cáo, cách chấm, thời hạn và cách nộp. Nếu phải làm nhiều sàn hoặc có nhãn trung tính, chốt theo nhánh mở rộng trong tài liệu 03. Kế hoạch đã đối chiếu trực tiếp `Huong_Dan_Do_An_CuoiKy.pdf`: yêu cầu chung ở trang 1–3, Đề tài 10 ở trang 5.
