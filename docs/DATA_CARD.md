# Thẻ dữ liệu — Shopee Việt Nam

**Bộ dữ liệu chính:** [`data/raw/shopee_training.jsonl`](../data/raw/shopee_training.jsonl), có sẵn sau khi clone. Phiên bản v1 có **9.599 review công khai từ Kaggle và 0 review tự thu**. Khi có dữ liệu tự thu đã gán nhãn, bổ sung vào cùng corpus và tạo phiên bản đánh giá mới.

| Nguồn trong tệp (`source`) | Dòng ở v1 | Xuất xứ và nhãn |
|---|---:|---|
| `kaggle_dduongdev_v1` | 9.599 | [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), Duong Nguyen (`dduongdev`). Nhà công bố ghi Apache 2.0 và cung cấp nhãn có sẵn: 5.965 `negative`, 3.634 `positive`. Không tính là nhóm tự thu hoặc tự gán nhãn. |
| `shopee_vn_collected` | 0 | Chưa có tệp tự thu. Chỉ bổ sung khi có nguồn được phép và lô đã rà riêng tư, gán nhãn độc lập, phân xử nếu cần. |

- **Schema:** `id` (có tiền tố theo nguồn), `review`, `rating` (1–5 hoặc `null`), `label` (`negative` hoặc `positive`), `source`. Mô hình chỉ dùng `review`; không dùng `rating`, `source` hoặc `id` để dự đoán.
- **Kiểm đầu vào:** v1 dùng review từ tệp gốc, không dùng file tăng cường; [xem SHA-256 của tệp nguồn](03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc-kaggle). SHA-256 của corpus v1: `8a6f790b5daebed7a2d953ddc34afe9cdad6c928d06574e354f7c024b37dbe1d`. Khi ghép lô tự thu, giữ `annotation_summary.json` gốc và dùng [quy trình bổ sung](../README.md#bổ-sung-review-tự-thu-vào-cùng-bộ-dữ-liệu) để đối chiếu hash và các nhãn.
- **Chia tập v1:** 7.679 train / 1.920 test, phân tầng theo nhãn, seed 42. Kiểm trùng theo ID và văn bản chuẩn hóa. `split_manifest.json` ghi số sau lọc và phân bố nguồn/nhãn ở từng tập; tạo phiên bản tách biệt khi thành phần thay đổi.
- **Giới hạn:** v1 chưa có dữ liệu nhóm tự thu và không đại diện cho toàn bộ Shopee Việt Nam. Nguồn công khai và các lô tự thu có thể khác nhau về cách lấy mẫu hoặc gán nhãn; không suy rộng điểm v1 sang dữ liệu tự thu.
- **Quản lý tệp:** dùng corpus có sẵn trong Git để tái huấn luyện. Không lưu thêm bản ZIP/JSONL nguồn, phiếu gán nhãn, train/test hoặc dự đoán từng dòng trong repo. Lô bổ sung phải được phép công bố và rà thông tin nhận diện trước khi đưa vào corpus chung.
