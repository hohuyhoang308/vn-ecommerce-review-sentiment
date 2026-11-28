# Phân tích cảm xúc đánh giá sản phẩm tiếng Việt

Đề tài 10 · Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)

Phân loại nội dung đánh giá **Shopee Việt Nam** thành **tích cực** hoặc **tiêu cực**. Nhóm chọn trực tiếp thu thập qua kênh được phép và tự gán nhãn từ nội dung; điểm sao không dùng để gán nhãn hoặc làm đầu vào mô hình.

## Trạng thái

**Đã kiểm thử phần kỹ thuật và chạy được demo tham chiếu. Chưa đủ để nộp đồ án.**

| Hạng mục | Hiện trạng |
|---|---|
| Mã và kiểm thử | Đã có luồng gán nhãn, làm sạch/chia tập, 5 biểu đồ EDA, CV/đánh giá test và Streamlit cho một review hoặc CSV. `pip check`, 35/35 kiểm thử và kiểm toàn luồng bằng dữ liệu giả lập đã qua. |
| Demo tham chiếu | Đã chạy với bộ Shopee công khai, độc lập với nghiên cứu tự thu. [Cách mở và tái tạo demo](#demo-tạm-với-bộ-shopee-công-khai). |
| Dữ liệu nghiên cứu | **Chưa có: 0 review tự thu.** Đã được thông báo có quyền, nhưng repo chưa có thông tin kênh cụ thể hay tệp xuất được duyệt. Một lần thử trang sản phẩm không trả văn bản review; xem [ghi nhận thử truy cập](docs/03_DU_LIEU_VA_GAN_NHAN.md#1-kênh-thu-thập-trực-tiếp-và-quyền-sử-dụng). |
| Kết quả và bộ nộp | Chưa có nhãn, biểu đồ hay điểm mô hình trên dữ liệu nhóm tự thu. [Báo cáo Word](reports/Bao_cao_nhap.docx) và [slide](reports/Slide_bao_ve_nhap.pptx) là bản nháp. Xác nhận đề tài/nguồn và lịch nộp của giảng viên chưa được ghi nhận. |

**Việc tiếp theo:** nhận file xuất CSV/JSONL hoặc chốt kênh được duyệt có trả nội dung review. Chốt cách lấy mẫu trong phạm vi được cấp; không cần gom toàn sàn và không suy rộng quá phạm vi mẫu. Không thay dữ liệu tự thu bằng bộ tham chiếu mà chưa chốt lại với giảng viên.

**[Checklist: đã có và còn thiếu](docs/09_CHECKLIST_NOP_BAI.md)** · [Mục lục hướng dẫn](docs/README.md) · [Data Card](docs/DATA_CARD.md)

## Chạy kiểm tra không cần dữ liệu thật

Cần Python 3.11 trở lên; đã kiểm trên Windows với Python 3.14. Chạy từ thư mục gốc bằng PowerShell:

```powershell
py -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
& $python -m pip check
& $python -m unittest discover -s tests -v
& $python scripts/smoke_test.py
```

macOS/Linux: dùng `python3 -m venv .venv` và thay `& $python` bằng `.venv/bin/python`. Smoke test dùng thư mục tạm, không tạo mô hình để app dùng sau khi lệnh kết thúc. Nếu mở app khi chưa có model, app vẫn hiển thị giao diện và [CSV tự viết](data/samples/reviews_sample.csv), nhưng không dự đoán.

## Demo tạm với bộ Shopee công khai

Có thể chạy thử bằng [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment) do Duong Nguyen (`dduongdev`) công bố trên Kaggle và ghi giấy phép Apache 2.0. Bộ này có 9.599 review; **chỉ dùng demo**, không thay dữ liệu tự thu hoặc dùng làm kết quả chính thức. Dùng nhãn của bên công bố, không tính là nhãn nhóm tự gán. Không commit review, split hay mô hình đã lưu.

### Mở khi đã có mô hình trên máy

```powershell
$python = '.\.venv\Scripts\python.exe'
$env:SENTIMENT_ARTIFACTS = (Resolve-Path 'artifacts/shopee_public_reference/v1').Path
& $python -m streamlit run app.py --server.address 127.0.0.1
```

Mở [http://127.0.0.1:8501](http://127.0.0.1:8501). Nếu demo đã chạy, chỉ cần mở trang, không khởi động thêm. App hiện cảnh báo khi nạp mô hình tham chiếu.

### Tái tạo từ bản clone mới

Cài môi trường như mục trên. Tải ZIP từ trang nguồn, chỉ giải nén `shopee_reviews_dataset.jsonl` vào `data/raw/shopee_public_reference/v1/`; không dùng tệp tăng cường. Đối chiếu [SHA-256 của bản v1](docs/03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc-tham-chiếu) trước khi chạy:

```powershell
$python = '.\.venv\Scripts\python.exe'
$raw = 'data/raw/shopee_public_reference/v1/shopee_reviews_dataset.jsonl'
$split = 'data/processed/shopee_public_reference/v1'
$model = 'artifacts/shopee_public_reference/v1'
& $python -m src.prepare_data --input $raw --output-dir $split
& $python scripts/validate_dataset.py --train "$split/train.csv" --test "$split/test.csv"
& $python -m src.eda --train "$split/train.csv" --output-dir "$model/eda"
& $python -m src.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-kaggle-dduongdev-v1-reference-only
& $python -m src.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
```

Dừng khi một lệnh báo lỗi; không ghi đè split đã có. Sau khi tạo xong, chạy các lệnh ở **Mở khi đã có mô hình trên máy**. Dùng terminal mới cho luồng chính thức để không kéo theo biến `SENTIMENT_ARTIFACTS` của bản demo.

## Chạy chính thức khi có dữ liệu được phép

1. Rà thông tin riêng tư rồi đặt JSONL tại `data/raw/shopee_authorized_unlabeled.jsonl`. Mỗi dòng cần `id` nội bộ, `review` và `rating` (1–5 hoặc `null`). Nếu nhận CSV, xem [quy trình dữ liệu](docs/03_DU_LIEU_VA_GAN_NHAN.md) để truyền `--input` cho cả hai lệnh gán nhãn.
2. Chạy `& $python -m src.label_reviews export`; hai người điền hai phiếu độc lập. Chạy `& $python -m src.label_reviews combine`; nếu có phiếu phân xử, người thứ ba điền rồi chạy `combine` lần nữa. Kiểm số nhãn, mức đồng thuận và số mẫu loại trước khi khóa dữ liệu.
3. Chuẩn bị split, QA, EDA trên train và chọn mô hình bằng CV:

   ```powershell
   & $python -m src.prepare_data
   & $python scripts/validate_dataset.py
   & $python -m src.eda
   & $python -m src.train --dataset shopee-vn-authorized-v1 --manifest data/processed/split_manifest.json
   ```

4. Soát `artifacts/cv_results.csv` và `artifacts/selection.json`, sau đó mới đánh giá test đã khóa. Không chọn lại mô hình theo điểm test.

   ```powershell
   & $python -m src.evaluate
   & $python -m streamlit run app.py
   ```

   Mở `http://localhost:8501`. App nạp mô hình đã lưu; không huấn luyện lại khi dự đoán.

| Đầu ra local | Dùng để |
|---|---|
| `data/raw/annotation_summary.json` | Đối chiếu đồng thuận, số mẫu loại và hash gán nhãn. |
| `data/processed/cleaning_log.csv`, `split_manifest.json` | Đối chiếu số liệu làm sạch, phân bố lớp và hash hai tập. |
| `artifacts/eda/` | 5 ảnh và CSV trên train để nhóm viết nhận xét. |
| `artifacts/cv_results.csv`, `selection.json`, `test_metrics.csv`, `confusion_matrix.png` | So sánh baseline/mô hình, kiểm quyết định trước test và báo kết quả. |
| `artifacts/test_predictions.csv`, `error_analysis.md` | Đọc lỗi thật. `error_analysis.md` liệt kê lỗi để nhóm đọc và bổ sung diễn giải. |

Repo public không lưu review gốc, phiếu nhãn, dữ liệu chia tập, dự đoán từng dòng hoặc bí mật truy cập. Chỉ đưa dẫn chứng đã rà quyền chia sẻ và thông tin nhận diện vào bộ nộp.
