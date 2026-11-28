# Phân tích cảm xúc đánh giá sản phẩm tiếng Việt

Đề tài 10 · Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)

Đồ án phân loại đánh giá sản phẩm tiếng Việt thành hai nhóm **tích cực** và **tiêu cực** dựa trên nội dung. Nhóm dự kiến xây dựng bộ thí nghiệm trên dữ liệu **Shopee Việt Nam**, sau đó có thể thử trên **Tiki** để đánh giá khi đổi nguồn dữ liệu.

| Thành viên | Phần phụ trách |
|---|---|
| Hồ Huy Hoàng | Đăng ký đề tài, điều phối, tổng hợp báo cáo và slide |
| Trần Tuấn Anh | Thu thập, làm sạch, chia tập và khám phá dữ liệu |
| Nguyễn Hoàng Anh Khoa | Tiền xử lý văn bản, huấn luyện, đánh giá và phân tích lỗi |
| Trần Trung Nguyên | Demo Streamlit, kiểm thử và hướng dẫn chạy |

## Trạng thái

Luồng Python và demo Streamlit đã có; có thể chạy toàn bộ bằng dữ liệu giả lập. Số đã xác minh trên **tệp gốc Shopee v1** là 9.599 review (5.965 tiêu cực, 3.634 tích cực), chưa phải số sau làm sạch. Repo chưa ghi nhận xác nhận đề tài của giảng viên và chưa công bố kết quả mô hình trên Shopee. Xem [bản nháp đăng ký](docs/02_DANG_KY_VA_KHOI_DONG.md) và [Data Card](docs/DATA_CARD.md).

## Cài và chạy thử không cần tải dữ liệu

Cần Python 3.11 trở lên; môi trường đã kiểm thử dùng Python 3.14 trên Windows. Từ thư mục gốc, chạy bằng PowerShell:

```powershell
py -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
& $python -m pip check
& $python -m unittest discover -s tests -v
& $python scripts/smoke_test.py
```

macOS/Linux: tạo môi trường bằng `python3 -m venv .venv` rồi dùng `.venv/bin/python` thay cho `& $python`. Smoke test tạo dữ liệu và kết quả trong thư mục tạm, kiểm tra từ JSONL đến dự đoán và tải CSV; không sửa `data/raw/`, `data/processed/` hay `artifacts/` của bạn. Nhãn và điểm của dữ liệu giả lập không dùng làm kết quả đồ án.

## Chạy thí nghiệm trên Shopee sau khi phạm vi được xác nhận

1. Tải **Shopee v1** từ [Kaggle](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), giải nén đúng tệp `shopee_reviews_dataset.jsonl` vào `data/raw/`. Không trộn tệp tăng cường. Đối chiếu SHA-256 theo [hướng dẫn dữ liệu](docs/03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc) và rà mẫu nhãn trước khi khóa tập.
2. Chuẩn bị tập, kiểm trùng, tạo EDA trên train và chọn mô hình bằng CV:

   ```powershell
   & $python -m src.prepare_data
   & $python scripts/validate_dataset.py
   & $python -m src.eda
   & $python -m src.train --dataset shopee-kaggle-v1 --manifest data/processed/split_manifest.json
   ```

3. Kiểm tra `artifacts/cv_results.csv` và `artifacts/selection.json`. Chỉ đo test sau khi chốt cấu hình; không chọn lại mô hình từ điểm test.

   ```powershell
   & $python -m src.evaluate
   & $python -m streamlit run app.py
   ```

   Mở `http://localhost:8501`. Demo dùng mô hình đã lưu, không huấn luyện lại; tải thử [CSV tự viết](data/samples/reviews_sample.csv). Nếu chưa có model, app vẫn mở nhưng không dự đoán.

| Đầu ra local | Dùng để |
|---|---|
| `data/processed/cleaning_log.csv`, `split_manifest.json` | Đối chiếu số loại, phân bố và SHA-256 của hai tập. `src.prepare_data` không ghi đè split đã có. |
| `artifacts/eda/` | Năm hình, CSV đằng sau mỗi hình và `summary.md` chỉ từ train. |
| `artifacts/cv_results.csv`, `selection.json`, `test_metrics.csv`, `confusion_matrix.png` | Đối chiếu baseline, quyết định trước test và kết quả đánh giá. |
| `artifacts/test_predictions.csv`, `error_analysis.md` | Chọn lỗi để đọc thủ công. Không đưa ID nguồn, bản ghi riêng tư hoặc review chưa ẩn danh lên GitHub. |

Bản nháp chỉnh sửa: [báo cáo Word](reports/Bao_cao_nhap.docx) · [slide PowerPoint](reports/Slide_bao_ve_nhap.pptx). Chưa phải bản nộp; cần điền kết quả thật và diễn giải đã được nhóm kiểm.

[Xem mục lục tài liệu](docs/README.md) · [Checklist nộp và bảo vệ](docs/09_CHECKLIST_NOP_BAI.md) · [Khai báo hỗ trợ AI](docs/AI_USAGE.md)
