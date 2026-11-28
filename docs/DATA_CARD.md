# Thẻ dữ liệu — Shopee Việt Nam

**Trạng thái:** đã được thông báo có quyền, chưa nhận chi tiết về kênh; **0 bản ghi tự thu**. Lần thử một trang sản phẩm công khai không trả văn bản đánh giá. Chưa có tập train/test hoặc kết quả huấn luyện trên nguồn nghiên cứu.

| Mục | Đã chốt hoặc cần ghi khi có dữ liệu |
|---|---|
| Phạm vi | Đối tượng là đánh giá tiếng Việt trên Shopee Việt Nam; phân tích trên mẫu trong phạm vi được cấp, chưa biết mức bao phủ thực tế. Một bản ghi là một đánh giá. Ghi shop/sản phẩm, thời kỳ và cách chọn mẫu khi có nguồn. |
| Nguồn và quyền | Ưu tiên kênh xuất dữ liệu hoặc tích hợp chính thức được phép; lưu đồng ý bằng văn bản, phạm vi xử lý và giới hạn công bố theo [quy trình thu thập](03_DU_LIEU_VA_GAN_NHAN.md). Chưa có chi tiết kênh hoặc giới hạn được cấp. |
| Schema | `id` nội bộ, `review` đã rà thông tin riêng tư, `rating` 1–5 hoặc `null`, `label` do nhóm gán. Mô hình chỉ dùng văn bản. |
| Gán nhãn | Hai lớp `negative`/`positive`; ghi hướng dẫn, số bản ghi đọc độc lập, mức đồng thuận, hệ số Cohen kappa, bất đồng và số mẫu `neutral`/`unclear` không đưa vào mô hình; tổng hợp trong `annotation_summary.json`. Không dùng sao để gán nhãn. |
| Quy mô và chia tập | Chưa có số thật. Ghi hash, tỷ lệ thiếu, số dòng trước/sau lọc và phân bố nhãn. Kế hoạch: kiểm trùng theo ID/text; split phân tầng 80/20, seed 42; ghi `cleaning_log.csv` và `split_manifest.json`. |
| Bảo vệ dữ liệu | Không đưa văn bản thô, định danh người dùng hoặc tệp xuất lên Git. Chỉ công bố nội dung đã được cho phép và ẩn thông tin nhận diện. |
| Giới hạn | Mẫu được cấp có thể lệch theo shop, ngành hàng hoặc thời điểm; không suy rộng ra toàn bộ Shopee nếu chưa có bằng chứng. |

Bộ Shopee v1 trên Kaggle chỉ dùng cho [demo tham chiếu](../README.md#demo-tạm-với-bộ-shopee-công-khai) chạy riêng; [xem kiểm tra nguồn và SHA-256](03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc-tham-chiếu). Không tính review/nhãn tham chiếu vào bảng trên và không dùng điểm demo làm kết quả nghiên cứu tự thu.
