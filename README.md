# Phân tích cảm xúc đánh giá sản phẩm tiếng Việt

Đề tài 10 · Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)

Đồ án phân loại đánh giá sản phẩm tiếng Việt thành hai nhóm **tích cực** và **tiêu cực** dựa trên nội dung. Phạm vi nghiên cứu chỉ gồm đánh giá bằng tiếng Việt trên **Shopee Việt Nam**.

| Thành viên | Phần phụ trách |
|---|---|
| Hồ Huy Hoàng | Đăng ký đề tài, điều phối, tổng hợp báo cáo và slide |
| Trần Tuấn Anh | Thu thập, làm sạch, chia tập và khám phá dữ liệu |
| Nguyễn Hoàng Anh Khoa | Tiền xử lý văn bản, huấn luyện, đánh giá và phân tích lỗi |
| Trần Trung Nguyên | Demo Streamlit, kiểm thử và hướng dẫn chạy |

## Trạng thái

Luồng Python và demo Streamlit đã có; có thể chạy toàn bộ bằng dữ liệu giả lập. Nhóm chưa thu trực tiếp bản ghi nào; cần Shopee đồng ý trước bằng văn bản và xác nhận kênh lấy dữ liệu. Bộ Shopee v1 trên Kaggle từng được đối chiếu, không phải dữ liệu tự thu và không dùng làm nguồn nghiên cứu trực tiếp. Repo chưa ghi nhận xác nhận đề tài của giảng viên và chưa công bố kết quả mô hình trên Shopee. Xem [bản nháp đăng ký](docs/02_DANG_KY_VA_KHOI_DONG.md) và [Data Card](docs/DATA_CARD.md).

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

## Chạy thí nghiệm khi có dữ liệu Shopee được phép sử dụng

1. Sau khi nguồn được phép và phạm vi được xác nhận với giảng viên, lấy dữ liệu qua kênh được Shopee chấp thuận, rà thông tin riêng tư và lưu `data/raw/shopee_authorized_unlabeled.jsonl` theo [schema và quy trình thu thập](docs/03_DU_LIEU_VA_GAN_NHAN.md).
2. Xuất hai phiếu với `& $python -m src.label_reviews export`; hai người điền độc lập. Chạy `& $python -m src.label_reviews combine`. Nếu có phiếu phân xử, người thứ ba điền và chạy `combine` lại. Đầu ra là tệp đã gán nhãn và bản tổng hợp đồng thuận.
3. Chuẩn bị tập, kiểm trùng, tạo EDA trên train và chọn mô hình bằng CV:

   ```powershell
   & $python -m src.prepare_data
   & $python scripts/validate_dataset.py
   & $python -m src.eda
   & $python -m src.train --dataset shopee-vn-authorized-v1 --manifest data/processed/split_manifest.json
   ```

4. Kiểm tra `artifacts/cv_results.csv` và `artifacts/selection.json`. Chỉ đo test sau khi chốt cấu hình; không chọn lại mô hình từ điểm test.

   ```powershell
   & $python -m src.evaluate
   & $python -m streamlit run app.py
   ```

   Mở `http://localhost:8501`. Demo dùng mô hình đã lưu, không huấn luyện lại; tải thử [CSV tự viết](data/samples/reviews_sample.csv). Nếu chưa có model, app vẫn mở nhưng không dự đoán.

| Đầu ra local | Dùng để |
|---|---|
| `data/raw/annotation_summary.json` | Đối chiếu mức đồng thuận, số mẫu loại và hash trước/sau gán nhãn. |
| `data/processed/cleaning_log.csv`, `split_manifest.json` | Đối chiếu số loại, phân bố và SHA-256 của hai tập. `src.prepare_data` đối chiếu hash/số nhãn với tệp tổng hợp gán nhãn trước khi khóa và không ghi đè split đã có. |
| `artifacts/eda/` | Năm hình, CSV đằng sau mỗi hình và `summary.md` chỉ từ train. |
| `artifacts/cv_results.csv`, `selection.json`, `test_metrics.csv`, `confusion_matrix.png` | Đối chiếu baseline, quyết định trước test và kết quả đánh giá. |
| `artifacts/test_predictions.csv`, `error_analysis.md` | Chọn lỗi để đọc thủ công. Không đưa ID nguồn, bản ghi riêng tư hoặc review chưa ẩn danh lên GitHub. |

Bản nháp chỉnh sửa: [báo cáo Word](reports/Bao_cao_nhap.docx) · [slide PowerPoint](reports/Slide_bao_ve_nhap.pptx). Chưa phải bản nộp; cần điền kết quả thật và diễn giải đã được nhóm kiểm.

[Xem mục lục tài liệu](docs/README.md) · [Checklist nộp và bảo vệ](docs/09_CHECKLIST_NOP_BAI.md) · [Khai báo hỗ trợ AI](docs/AI_USAGE.md)
