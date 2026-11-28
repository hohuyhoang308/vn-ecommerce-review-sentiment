# Thẻ dữ liệu — Shopee Việt Nam

**Bộ dữ liệu chính:** `data/raw/shopee_training.jsonl`. Phiên bản v1 có **9.599 review công khai từ Kaggle và 0 review tự thu**. Khi có dữ liệu tự thu đã gán nhãn, bổ sung vào cùng corpus và tạo phiên bản đánh giá mới.

| Nguồn trong tệp (`source`) | Dòng ở v1 | Xuất xứ và nhãn |
|---|---:|---|
| `kaggle_dduongdev_v1` | 9.599 | [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), Duong Nguyen (`dduongdev`). Nhà công bố ghi Apache 2.0 và cung cấp nhãn có sẵn: 5.965 `negative`, 3.634 `positive`. Không tính là nhóm tự thu hoặc tự gán nhãn. |
| `shopee_vn_collected` | 0 | Chưa có tệp tự thu. Chỉ bổ sung khi có nguồn được phép và lô đã rà riêng tư, gán nhãn độc lập, phân xử nếu cần. |

- **Schema:** `id` (có tiền tố theo nguồn), `review`, `rating` (1–5 hoặc `null`), `label` (`negative` hoặc `positive`), `source`. Mô hình chỉ dùng `review`; không dùng `rating`, `source` hoặc `id` để dự đoán.
- **Kiểm đầu vào:** v1 dùng tệp gốc, không dùng file tăng cường; [xem SHA-256 nguồn](03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc-kaggle). Khi ghép lô tự thu, giữ `annotation_summary.json` gốc và dùng [quy trình bổ sung](../README.md#bổ-sung-review-tự-thu-vào-cùng-bộ-dữ-liệu) để đối chiếu hash và các nhãn.
- **Chia tập v1:** 7.679 train / 1.920 test, phân tầng theo nhãn, seed 42. Kiểm trùng theo ID và văn bản chuẩn hóa. `split_manifest.json` ghi số sau lọc và phân bố nguồn/nhãn ở từng tập; tạo phiên bản tách biệt khi thành phần thay đổi.
- **Giới hạn:** v1 chưa có dữ liệu nhóm tự thu và không đại diện cho toàn bộ Shopee Việt Nam. Nguồn công khai và các lô tự thu có thể khác nhau về cách lấy mẫu hoặc gán nhãn; không suy rộng điểm v1 sang dữ liệu tự thu.
- **Riêng tư:** giữ văn bản, ID và tệp chia tập trong các thư mục local đã ignore. Tải tệp nguyên văn từ Kaggle để tái huấn luyện, không sao chép lên GitHub public. Chỉ chia sẻ pipeline demo và kết quả tổng hợp đã rà; không đưa phiếu gán nhãn hoặc dự đoán từng dòng lên Git.
