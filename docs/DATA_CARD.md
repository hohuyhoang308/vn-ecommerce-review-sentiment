# Thẻ dữ liệu — Shopee Việt Nam

**Bộ dữ liệu chính:** [`data/raw/shopee_training.jsonl`](../data/raw/shopee_training.jsonl), có sẵn sau khi clone. Phiên bản hiện tại (**v2**) có **11.907 review công khai từ Kaggle và 0 review tự thu** (đã giữ nguyên bộ kết quả thí nghiệm `v1` tại `artifacts/` và lưu kết quả `v2` tại `artifacts/v2/`).

| Nguồn trong tệp (`source`) | Dòng ở v2 | Xuất xứ và nhãn |
|---|---:|---|
| `kaggle_dduongdev_v1` | 9.599 | [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), Duong Nguyen (`dduongdev`). Nhà công bố ghi Apache 2.0 và cung cấp nhãn có sẵn: 5.965 `negative`, 3.634 `positive`. Không tính là nhóm tự thu hoặc tự gán nhãn. |
| `kaggle_khuongxuandinh_v1` | 2.308 | [Shopee and tiki reviews _ vietnamese version](https://www.kaggle.com/datasets/khngxuninh/shopee-and-tiki-reviews-vietnamese-version), Khương Xuân Đinh (`final_train_dataset.csv`, SHA-256: `8d02e70b9803cf6728efb7352fa59aaee6ee2ae0cd2a7e7c73fb96685990af56`, 2.843 dòng gốc). **Quy đổi nhãn từ điểm sao (proxy label):** giữ 1–2 sao là `negative` (600 dòng sau lọc trùng), 4–5 sao là `positive` (1.708 dòng sau lọc trùng); loại 243 dòng 3 sao và 292 dòng trùng nội dung (0 dòng trùng với `v1`). Không tính là nhóm tự thu hoặc tự gán tay. |
| `shopee_vn_collected` | 0 | Chưa có tệp tự thu. Chỉ bổ sung khi có nguồn được phép và lô đã rà riêng tư, gán nhãn độc lập, phân xử nếu cần. |

- **Schema:** `id` (có tiền tố theo nguồn: `kaggle:`, `khuongxuandinh:`, `collected:`), `review`, `rating` (1–5 hoặc `null`), `label` (`negative` hoặc `positive`), `source`. Mô hình chỉ dùng `review`; không dùng `rating`, `source` hoặc `id` để dự đoán.
- **Kiểm đầu vào:** SHA-256 của corpus `v1` (9.599 dòng): `8a6f790b5daebed7a2d953ddc34afe9cdad6c928d06574e354f7c024b37dbe1d`. SHA-256 của corpus `v2` (11.907 dòng): `e4bf0d75c823bdbb6dcd78c72c758923af61f14ebee1d4807da055035c13bf9a`.
- **Chia tập v2:** 9.525 train (5.252 `negative`, 4.273 `positive`) / 2.382 test (1.313 `negative`, 1.069 `positive`), phân tầng theo nhãn, seed 42. Kiểm trùng theo ID và văn bản chuẩn hóa. `split_manifest.json` ghi số sau lọc và phân bố nguồn/nhãn ở từng tập.
- **Giới hạn:** v2 chưa có dữ liệu nhóm tự thu và không đại diện cho toàn bộ Shopee Việt Nam. Lô `kaggle_khuongxuandinh_v1` dùng nhãn suy ra từ số sao nên có thể còn nhiễu (ví dụ review 4 sao nhưng nội dung phàn nàn). Nguồn công khai và các lô tự thu có thể khác nhau về cách lấy mẫu hoặc gán nhãn.
- **Quản lý tệp:** dùng corpus có sẵn trong Git để tái huấn luyện. Không lưu thêm bản ZIP/JSONL nguồn, phiếu gán nhãn, train/test hoặc dự đoán từng dòng trong repo. Lô bổ sung phải được phép công bố và rà thông tin nhận diện trước khi đưa vào corpus chung.
