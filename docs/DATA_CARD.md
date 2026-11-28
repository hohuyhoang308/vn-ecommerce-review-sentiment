# Thẻ dữ liệu — Shopee Việt Nam

**Trạng thái:** bản kế hoạch, chưa có quyền thu thập trực tiếp được xác nhận; **0 bản ghi tự thu**. Chưa có tập train/test hoặc kết quả huấn luyện trên nguồn nghiên cứu.

| Mục | Đã chốt hoặc cần ghi khi có dữ liệu |
|---|---|
| Phạm vi | Chỉ đánh giá sản phẩm tiếng Việt trên Shopee Việt Nam; một bản ghi là một đánh giá. Ghi shop/sản phẩm, thời kỳ và cách chọn mẫu một khi được cấp quyền. |
| Nguồn và quyền | Ưu tiên kênh xuất dữ liệu hoặc tích hợp chính thức được phép; lưu đồng ý bằng văn bản, phạm vi xử lý và giới hạn công bố theo [quy trình thu thập](03_DU_LIEU_VA_GAN_NHAN.md). Chưa xác nhận kênh hoặc phạm vi cụ thể. |
| Schema | `id` nội bộ, `review` đã rà thông tin riêng tư, `rating` 1–5 hoặc `null`, `label` do nhóm gán. Mô hình chỉ dùng văn bản. |
| Gán nhãn | Hai lớp `negative`/`positive`; ghi hướng dẫn, số bản ghi đọc độc lập, mức đồng thuận, bất đồng và số mẫu `neutral`/`unclear` không đưa vào mô hình; tổng hợp trong `annotation_summary.json`. Không dùng sao để gán nhãn. |
| Quy mô và chia tập | Chưa có số thật. Ghi hash, tỷ lệ thiếu, số dòng trước/sau lọc và phân bố nhãn. Kế hoạch: kiểm trùng theo ID/text; split phân tầng 80/20, seed 42; ghi `cleaning_log.csv` và `split_manifest.json`. |
| Bảo vệ dữ liệu | Không đưa văn bản thô, định danh người dùng hoặc tệp xuất lên Git. Chỉ công bố nội dung đã được cho phép và ẩn thông tin nhận diện. |
| Giới hạn | Mẫu được cấp có thể lệch theo shop, ngành hàng hoặc thời điểm; không suy rộng ra toàn bộ Shopee nếu chưa có bằng chứng. |

Bộ Shopee v1 trên Kaggle đã được đọc để đối chiếu trước đó; [xem số kiểm tham chiếu](03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc-tham-chiếu). Bộ này không phải dữ liệu tự thu và không dùng để điền số liệu nghiên cứu trực tiếp.
