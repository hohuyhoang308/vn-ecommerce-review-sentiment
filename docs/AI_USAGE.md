# Sử dụng công cụ AI

Đề bài cho phép trợ lý AI để giải thích lỗi, tra cứu API và gợi ý cách tiếp cận. Nhóm không nộp phần mã hoặc phân tích do AI sinh toàn bộ. Dưới đây ghi hỗ trợ đã dùng cho giai đoạn chuẩn bị, không thay bảng đóng góp thực tế của từng thành viên.

| Ngày | Công cụ và phạm vi hỗ trợ | Kiểm chứng đã chạy / việc nhóm cần tự làm |
|---|---|---|
| 28/11/2026 | Codex đối chiếu đề gốc, hỗ trợ soạn [bản nháp đăng ký](02_DANG_KY_VA_KHOI_DONG.md) và kiểm bộ tham chiếu Shopee v1; đây không phải dữ liệu nhóm tự thu. | Đã kiểm ZIP, số nhãn và SHA-256 của tệp gốc. Hoàng cần tự đối chiếu yêu cầu và duyệt nội dung trước khi gửi; Tuấn Anh tái kiểm nguồn và tự rà nhãn. |
| 28/11/2026 | Codex hỗ trợ dựng khung kiểm tra hai CSV chia tập, CV/train/evaluate và bộ kiểm thử. | Đã chạy 15 kiểm thử tự động bằng dữ liệu giả lập, không có điểm Shopee. Tuấn Anh và Khoa cần đọc, chạy lại, chỉnh mã theo quyết định đã chốt và tự làm phần phân tích/diễn giải trên dữ liệu thật. |
| 28/11/2026 | Codex hỗ trợ triển khai chức năng chuẩn bị dữ liệu, EDA, demo và kiểm thử tích hợp; soạn khung báo cáo/slide để nhóm điền bằng chứng. | Đã chạy kiểm thử tự động trên dữ liệu giả lập; chưa có kết quả Shopee. Các thành viên cần tự đọc/chỉnh mã, xác nhận mẫu nhãn, chạy lại và tự viết diễn giải trước khi nộp. |
| 28/11/2026 | Codex đối chiếu Điều khoản Dịch vụ Shopee, đồng bộ phạm vi chỉ Shopee Việt Nam và chuẩn bị mẫu xin quyền thu thập. | Đã đọc mục 3.1; chưa gửi yêu cầu và chưa thu trực tiếp. Cần xác nhận và lưu phạm vi quyền/kênh lấy dữ liệu trước khi lấy dữ liệu thật. |

Codex hỗ trợ luồng hai phiếu nhãn, phân xử, khóa nguồn, dọn README/docs và lắp demo tham chiếu có cảnh báo phân biệt nguồn. Đã chạy 35 kiểm thử, kiểm toàn luồng giả lập và kiểm app trên mô hình tham chiếu. Việc thu, gán/phân xử nhãn và diễn giải kết quả nghiên cứu tự thu vẫn chưa thực hiện.

Chưa ghi nhận người trong nhóm đã kiểm chéo các mục trên. Khi có người kiểm, bổ sung tên, lệnh kiểm, commit và phần do thành viên tự thực hiện; không copy thông tin nhận diện hay nguyên văn review vào tài liệu này.
