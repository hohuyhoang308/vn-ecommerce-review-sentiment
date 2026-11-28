# 03 — Lấy dữ liệu từ sàn Việt Nam, kiểm nhãn và chia tập

[← Về mục lục](README.md) · [Tiếp: EDA →](04_EDA_VA_TIEN_XU_LY.md)

**Chủ trì:** Trần Tuấn Anh. **Bàn giao:** `docs/DATA_CARD.md`, `artifacts/data/cleaning_log.csv`, `data/processed/{train,test}.csv` và `split_manifest.json` cho Khoa.

## 1. Chốt nguồn theo thứ tự này

| Nguồn | Có gì | Cách dùng |
|---|---|---|
| [Shopee Việt Nam — Kaggle](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment) | Bản v1, 9.599 đánh giá. Xem [kết quả kiểm tra tệp gốc](#kết-quả-kiểm-tra-tệp-gốc). | **Nguồn chính.** Giữ `label` sẵn có, dùng `review` làm đầu vào. Tác giả mô tả nhãn dựa trên nội dung; không khẳng định nhãn do người gán khi chưa có bằng chứng. Không dùng file `aug_unaccented_reviews.jsonl` ở vòng đầu. |
| [Tiki Cleaned Book Reviews — Kaggle](https://www.kaggle.com/datasets/jyang10/tiki-cleaned-book-reviews) | Đã mở ZIP: `train_clean.json`, `val_clean.json`, `test_clean.json` có lần lượt 9.360, 2.009, 2.005 dòng; có `content`, `review_id`, `sentiment_llm` và các cột khía cạnh. Trang công bố CC0. | **Mở rộng thử ngoài nguồn.** Review sách là miền khác; đọc hướng dẫn/nhãn và ưu tiên gán tay một mẫu để có nhãn tham chiếu đáng tin hơn. |
| [Điện Máy Xanh / Thế Giới Di Động — Hugging Face](https://huggingface.co/datasets/p-storm/vietnamese-electronics-product-reviews) | Trang nguồn ghi 24.930 review Điện Máy Xanh, 7.169 review Thế Giới Di Động; có `text`, `rating`, `source`. Trang công bố Apache 2.0. | Dự phòng nếu cần thử ba lớp dựa trên số sao và được duyệt. Đây là **web bán lẻ**, dùng để mở rộng dữ liệu Việt; nếu yêu cầu hai sàn TMĐT, ưu tiên Shopee + Tiki. |

Lazada và TikTok Shop có thể nêu như hướng phát triển. Chỉ đưa logo/tên nguồn vào danh sách “đã phân tích” sau khi nhóm thực sự có dữ liệu, biết nguồn và làm xong phép thử. Trước khi đưa dữ liệu vào ZIP/Git, ghi điều kiện sử dụng do bên đăng công bố và kiểm quyền chia sẻ lại của dữ liệu gốc; nếu chưa rõ, nộp link + lệnh chuẩn bị + mẫu do nhóm tự viết. Bỏ thông tin nhận diện không cần thiết trong ví dụ báo cáo và ảnh demo.

## 2. Tải Shopee và kiểm ngay trong buổi đầu

1. Mở trang Kaggle, bấm **Download**; đăng nhập nếu được yêu cầu. Nếu nhóm dùng Kaggle CLI đã cấu hình, lệnh tham khảo: `kaggle datasets download -d dduongdev/shopee-vietnamese-product-reviews-sentiment -p data/raw --unzip`. Không đưa token vào repo.
2. Giải nén file `shopee_reviews_dataset.jsonl` vào `data/raw/` của repo nhóm. File tăng cường có thể chứa biến thể từ cùng review, không nối vào dữ liệu gốc.
3. Chạy đoạn sau trong notebook hoặc từ thư mục gốc. Số dòng kiểm trên ZIP chỉ để đối chiếu phiên bản; nếu kết quả khác, ghi phiên bản và kiểm lại file thay vì sửa số trong báo cáo cho khớp.

```python
from pathlib import Path
import pandas as pd

path = Path('data/raw/shopee_reviews_dataset.jsonl')
raw = pd.read_json(path, lines=True, dtype={'id': 'string'})
required = {'id', 'review', 'rating', 'label'}
assert required <= set(raw.columns), f'Thiếu cột: {required - set(raw.columns)}'
print(raw.shape)
print(raw.dtypes)
print(raw[['id', 'review', 'rating', 'label']].isna().sum())
print(raw['label'].value_counts(dropna=False))
print(raw['rating'].value_counts(dropna=False).sort_index())
print('ID trùng:', raw['id'].duplicated().sum())
```

4. Lấy mẫu khoảng 40–60 review (cân bằng nhãn; có câu rất ngắn, câu phủ định, câu sao lệch nhãn) xem nội bộ. Hai người đọc độc lập một phần. Ghi số mẫu thấy nhãn rõ ràng, mơ hồ, hoặc có khả năng lệch; không chỉnh chọn lọc nhãn test sau khi xem mô hình chạy.
5. Lập `DATA_CARD.md`: URL, tác giả/bên đăng, phiên bản/ngày tải, hash tệp gốc nếu có, giấy phép công bố, đơn vị một dòng, phạm vi ngôn ngữ/sản phẩm, quy tắc nhãn, giới hạn, số dòng trước/sau lọc và quyết định chia lại.

### Kết quả kiểm tra tệp gốc

Kiểm tra tiền đăng ký ngày **28/11/2026**: đọc toàn bộ `shopee_reviews_dataset.jsonl` trong ZIP của Kaggle, bản **v1** do **Duong Nguyen (`dduongdev`)** công bố ngày 24/03/2026. Kaggle ghi giấy phép **Apache 2.0**; kết quả dưới đây không xác nhận quyền phát hành lại nội dung từng review. Repo công khai chỉ lưu liên kết nguồn và số liệu tổng hợp.

| Kiểm tra | Kết quả trên tệp gốc, trước làm sạch |
|---|---|
| Kích thước và kiểu dữ liệu | 9.599 dòng; `id`, `review`, `label` là chuỗi, `rating` là số nguyên. |
| Nhãn có sẵn | 5.965 `negative` (62,14%); 3.634 `positive` (37,86%). |
| Giá trị thiếu hoặc rỗng | 0 ở cả bốn cột, tính cả chuỗi chỉ có khoảng trắng. |
| Trùng chính xác | 0 ID trùng; 0 nội dung trùng theo khóa Unicode NFC, `casefold()` và gộp khoảng trắng. Chưa kiểm tra câu gần trùng. |
| Nhãn và điểm sao | Trong 1.782 review 3 sao, 1.691 có nhãn `negative` và 91 có nhãn `positive`. Không dùng số sao để thay nhãn; chưa đánh giá độ đúng của nhãn. |

Sau khi tải và giải nén theo mục 2, dùng `Get-FileHash data/raw/shopee_reviews_dataset.jsonl -Algorithm SHA256` trong PowerShell để đối chiếu **tệp JSONL** (không phải tệp ZIP): `9e9c1c19b68c9d758ad5b006ae65777f97fce0f6b8ed8bbd75fe368321c11270`. Đây là kiểm tra tệp nguồn, chưa phải Data Card hoàn chỉnh, kết quả rà nhãn thủ công hay số liệu train/test.

## 3. Chuẩn hóa và làm sạch theo thứ tự

Schema đầu ra: `review_id` (đổi tên từ `id`, giữ string), `text` (từ `review`), `label`, `source` (`shopee_vn`), `rating` (chỉ dùng EDA; có thể rỗng). **X chỉ gồm `text`**, y = `label`. Không để ID, tên sàn, rating hoặc đường dẫn lọt vào X. Không đổi Shopee 3 sao thành `neutral`; bộ này chỉ có nhãn dương/âm.

| Kiểm tra | Cách xử lý và ghi lại |
|---|---|
| Thiếu, sai kiểu, rỗng | Kiểm `isna()` trước khi đổi string để không sinh chữ `nan`; strip, loại dòng không có nội dung đọc được hoặc ID/nhãn không hợp lệ theo quy tắc đã chốt. Không bỏ chỉ vì thiếu sao nếu text và nhãn vẫn hợp lệ. |
| Nhãn | Chuẩn hóa khoảng trắng và chữ thường, xác nhận chỉ `negative`/`positive`. Nếu gặp nhãn khác, đếm và tra định nghĩa; không tự gom về một lớp. |
| Trùng | Tạo khóa từ text Unicode NFC, chữ thường/casefold, gộp khoảng trắng. Nếu nội dung trùng cùng nhãn, giữ một dòng theo thứ tự cố định. Nếu ID hoặc text giống nhưng nhãn xung đột, tách nhóm để kiểm; mặc định loại nhóm xung đột khỏi thí nghiệm và ghi số lượng. |
| Cực ngắn/dài | Thống kê phân vị và đọc mẫu. Giữ câu ngắn có nghĩa như “tệ”, “ổn”, emoji nếu phù hợp. Nếu loại rác hoặc đặt giới hạn độ dài, ghi lý do và số dòng. |
| Câu gần trùng | Rà các mẫu phổ biến kiểu “sản phẩm rất tốt, giao hàng nhanh” và biến thể; nếu nhận diện được nhóm biến thể, giữ cùng tập hoặc bỏ bản sao. Không tuyên bố đã loại sạch mọi câu gần trùng. |

Mỗi bước ghi `bước`, `điều kiện`, `số dòng trước`, `số bị loại`, `số còn lại`, `lý do`. Bảng tổng phải cộng khớp. Không ghi nguyên văn nội dung nhạy cảm vào log.

## 4. Chia tập và khóa test

- Mặc định **80% train / 20% test**, stratify theo nhãn, `random_state=42`, sau khi lọc trùng. Khoa dùng **5-fold StratifiedKFold trên train** để tuning; không cần thêm validation ngoài CV. Lưu các ID, số lượng theo lớp, seed, hash/phiên bản dữ liệu và quy tắc lọc trong manifest.
- Kiểm không giao nhau cả theo `review_id` và khóa văn bản đã chuẩn hóa; cả hai nhãn phải có mặt ở mỗi tập. Nếu giữ nhiều biến thể cùng nguồn gốc, chia theo nhóm cả ở test và CV, kiểm tỷ lệ lớp và số nhóm. Nếu sau này có `product_id` đáng tin và mục tiêu là sản phẩm chưa thấy, có thể làm thí nghiệm chia theo sản phẩm riêng.
- Dùng train để vẽ EDA, fit từ điển TF-IDF và chọn mô hình. Giữ test ngoài quá trình phát triển; chạy phép đánh giá sau khi chốt lựa chọn. Nếu xem biểu đồ phân bố nhãn của split để kiểm tra chia tầng, chỉ dùng nó xác nhận kỹ thuật.

Sau khi chốt phạm vi và có tệp gốc, chạy `python -m src.prepare_data` từ thư mục gốc. Module tạo `train.csv`, `test.csv`, `cleaning_log.csv` và `split_manifest.json` trong `data/processed/`; không ghi đè kết quả đã có. Điểm sao không hợp lệ giữ trống và được đếm trong manifest; log loại dòng không chứa nội dung review. Sau đó chạy `python scripts/validate_dataset.py`. Lệnh kiểm tra schema, nhãn, số mẫu tối thiểu cho CV và trùng ID/nội dung trong hoặc giữa hai tập; chỉ in số lượng và số dòng, không in review. Lệnh không thay cho kiểm chất lượng nhãn hay câu gần trùng.

## 5. Nếu muốn làm nhiều sàn hoặc giảng viên yêu cầu 3 nhãn

**Shopee + Tiki (khuyến nghị khi cần hai sàn):** giữ Shopee là nguồn huấn luyện/đánh giá chính. Dùng `content` của Tiki, loại trùng với Shopee theo khóa text, chọn một mẫu theo quy tắc cố định (ví dụ lấy ngẫu nhiên 150–200 dòng, ghi seed), hai người gán độc lập `positive`, `negative`, `neutral/unclear`, người thứ ba xử lý bất đồng. Với mô hình 2 lớp, chỉ tính macro-F1 trên hai lớp tương thích; công bố bao nhiêu mẫu bị loại vì trung tính/mơ hồ, tỷ lệ đồng ý và quy mô từng lớp. Đánh giá Tiki **sau khi chốt mô hình**, không dùng để làm đẹp điểm Shopee. Nếu dùng `sentiment_llm` thay nhãn tay, phải ghi rõ đây là nhãn tạo bởi mô hình và kết quả chỉ là mức khớp với nhãn đó. Không diễn giải kết quả chênh lệch là do “chất lượng sàn”: khác danh mục (sách), thời điểm và cách gán nhãn cũng ảnh hưởng.

**Nếu bắt buộc có trung tính:** chốt một bộ quy tắc 3 lớp và dùng nhất quán. Nếu đề yêu cầu sàn TMĐT, xem xét gán tay tập đủ lớn cho cả ba lớp hoặc tìm bộ Shopee/Tiki có ba nhãn đáng tin được duyệt. Đường dự phòng với Điện Máy Xanh là dùng 1–2 sao→tiêu cực, 3→trung tính, 4–5→tích cực; chỉ số khi đó đo mức khớp với **nhãn suy từ sao**, không phải cảm xúc được con người xác nhận. Không nối hai nguồn dùng hai định nghĩa nhãn khác nhau rồi báo một điểm chung. Khi đổi số lớp, cập nhật macro-F1, thứ tự nhãn, confusion matrix, app, báo cáo và mẫu demo cùng lúc.

**Đủ để bàn giao:** nguồn đọc được, nhãn có định nghĩa, `X` chỉ có text, nhật ký có số dòng, train/test đã khóa và không trùng, Khoa đọc được hai file theo schema đã chốt.
