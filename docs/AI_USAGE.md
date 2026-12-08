# Sử dụng công cụ AI

Đề bài cho phép trợ lý AI để giải thích lỗi, tra cứu API và gợi ý cách tiếp cận. Nhóm không nộp phần mã hoặc phân tích do AI sinh toàn bộ. Dưới đây ghi hỗ trợ đã dùng cho giai đoạn chuẩn bị, không thay bảng đóng góp thực tế của từng thành viên.

| Ngày | Công cụ và phạm vi hỗ trợ | Kiểm chứng đã chạy / việc nhóm cần tự làm |
|---|---|---|
| 28/11/2026 | Codex đối chiếu đề gốc, hỗ trợ soạn bản nháp đăng ký nội bộ và kiểm bộ tham chiếu Shopee v1; đây không phải dữ liệu nhóm tự thu. | Đã kiểm ZIP, số nhãn và SHA-256 của tệp gốc. Hoàng cần tự đối chiếu yêu cầu và duyệt nội dung trước khi gửi; Tuấn Anh tái kiểm nguồn và tự rà nhãn. |
| 28/11/2026 | Codex hỗ trợ dựng khung kiểm tra hai CSV chia tập, CV/train/evaluate và bộ kiểm thử. | Đã chạy 15 kiểm thử tự động bằng dữ liệu giả lập, không có điểm Shopee. Tuấn Anh và Khoa cần đọc, chạy lại, chỉnh mã theo quyết định đã chốt và tự làm phần phân tích/diễn giải trên dữ liệu thật. |
| 28/11/2026 | Codex hỗ trợ triển khai chức năng chuẩn bị dữ liệu, EDA, demo và kiểm thử tích hợp; soạn khung báo cáo/slide để nhóm điền bằng chứng. | Đã chạy kiểm thử tự động trên dữ liệu giả lập; chưa có kết quả Shopee. Các thành viên cần tự đọc/chỉnh mã, xác nhận mẫu nhãn, chạy lại và tự viết diễn giải trước khi nộp. |
| 28/11/2026 | Codex đối chiếu Điều khoản Dịch vụ Shopee, đồng bộ phạm vi chỉ Shopee Việt Nam và chuẩn bị mẫu xin quyền thu thập. | Đã đọc mục 3.1; chưa gửi yêu cầu và chưa thu trực tiếp. Cần xác nhận và lưu phạm vi quyền/kênh lấy dữ liệu trước khi lấy dữ liệu thật. |
| 08/12/2026 | Claude (Anthropic) rà soát bản nộp theo yêu cầu của nhóm: phát hiện corpus trong Git (v2) lệch với báo cáo (v1), thêm tùy chọn `--sources` cho `reviewscope.dataset.prepare_data` cùng một kiểm thử, cập nhật README/checklist, sửa số kiểm thử và tài liệu tham khảo trong báo cáo/slide. | Đã chạy 41/41 kiểm thử, smoke test và tái tạo v1 (hash, điểm test, ma trận trùng `artifacts/`). Thành viên cần tự đọc thay đổi trong `reviewscope/dataset/prepare_data.py`, chạy lại trên Windows và tự xác nhận nội dung báo cáo. |
| 08/12/2026 | Codex tái cấu trúc demo sau mốc `nop-bai-v1`: tách React và FastAPI, thay giao diện Streamlit, cập nhật hướng dẫn và kiểm thử. | Đã kiểm dự đoán, nhập/xuất CSV, cách hiển thị số liệu v1 và bố cục trên điện thoại. Thay đổi thuộc bản demo phát triển tiếp; không cập nhật báo cáo, slide hay mô hình của bản nộp. |

Codex hỗ trợ luồng hai phiếu nhãn, phân xử, khóa nguồn, kiểm tích hợp và hợp nhất corpus theo nguồn từng dòng. Bộ Kaggle đã qua chạy kỹ thuật; chưa có nhãn nhóm tự gán trên review tự thu. Nhóm vẫn cần đối chiếu artifacts v1, tự đọc mẫu nhãn/lỗi, viết diễn giải và ghi kiểm chéo thực tế.

Chưa ghi nhận người trong nhóm đã kiểm chéo các mục trên. Khi có người kiểm, bổ sung tên, lệnh kiểm, commit và phần do thành viên tự thực hiện; không copy thông tin nhận diện hay nguyên văn review vào tài liệu này.
