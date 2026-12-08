# Phân tích cảm xúc đánh giá sản phẩm tiếng Việt

Đề tài 10 · Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)

Phân loại nội dung đánh giá **Shopee Việt Nam** thành **tích cực** hoặc **tiêu cực**. Mô hình chỉ dùng nội dung review, không dùng điểm sao hay nguồn làm đặc trưng.

## Trạng thái dữ liệu

| Hạng mục | Hiện trạng |
|---|---|
| **Bản nộp chính thức** | **v1**: 9.599 review `kaggle_dduongdev_v1` (nhãn do bên công bố cung cấp), 7.679 train / 1.920 test, LinearSVC đạt Macro-F1 `0.9378` trên test. Báo cáo, slide, demo và `artifacts/` đều dùng đúng bộ này. v2 là hướng mở rộng: nhãn của 2.308 review bổ sung được quy đổi từ số sao, nên không dùng làm kết quả chính. |
| Bộ dữ liệu chính v2 | [`data/raw/shopee_training.jsonl`](data/raw/shopee_training.jsonl): **11.907 review công khai (9.599 `kaggle_dduongdev_v1` + 2.308 `kaggle_khuongxuandinh_v1`), 0 review nhóm tự thu**. Nguồn 1: [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment) (`dduongdev`, nhãn có sẵn). Nguồn 2: [Shopee and tiki reviews _ vietnamese version](https://www.kaggle.com/datasets/khngxuninh/shopee-and-tiki-reviews-vietnamese-version) (Khương Xuân Đinh, nhãn quy đổi từ 1–2 / 4–5 sao, bỏ 3 sao và trùng lặp). |
| Thí nghiệm v1 & v2 | `v1` (khóa trong `artifacts/`): 7.679 train / 1.920 test (Macro-F1 `0.9378`). `v2` (cục bộ tại `artifacts/v2/`): 9.525 train / 2.382 test (Macro-F1 `0.9355`). Kết quả này chỉ nói về các bộ Kaggle, không phải kết quả trên review nhóm tự thu. |
| Dữ liệu sẽ bổ sung | Review nhóm tự thu cần được phép sử dụng, rà riêng tư, gán nhãn và phân xử trước khi thêm vào cùng tệp. `source` giữ nguồn của từng dòng; mã review tự thu phải ổn định và không trùng lô trước. |
| Bộ nộp | [Báo cáo Word 40 trang](reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.docx) và [slide PowerPoint 14 trang](reports/Thuyet_trinh_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pptx) của nhóm CT07PM đã thay thế hai bản nháp cũ. |

[Checklist nộp bài](docs/09_CHECKLIST_NOP_BAI.md) · [Data Card](docs/DATA_CARD.md) · [Quy trình thu thập và gán nhãn](docs/03_DU_LIEU_VA_GAN_NHAN.md)

## Cài và kiểm thử

Cần Python 3.11 trở lên; đã kiểm trên Windows với Python 3.14. Từ thư mục gốc, dùng PowerShell:

```powershell
py -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
& $python -m pip check
& $python -m unittest discover -s tests -v
& $python scripts/smoke_test.py
```

macOS/Linux: dùng `python3 -m venv .venv` và `.venv/bin/python`. Smoke test không dùng hay thay đổi bộ dữ liệu chính.

## Mở app và tái tạo bộ chính v1

Repo có sẵn [pipeline v1](artifacts/sentiment_pipeline.joblib), [5 biểu đồ EDA](artifacts/eda), [bảng CV](artifacts/cv_results.csv), [điểm test](artifacts/test_metrics.csv) và [ma trận nhầm lẫn](artifacts/confusion_matrix.png). Sau khi cài dependencies, **không cần tải dữ liệu hoặc train lại để mở demo**:

```powershell
& $python -m streamlit run app.py --server.address 127.0.0.1
```

Mở **Local URL** (mặc định [http://127.0.0.1:8501](http://127.0.0.1:8501)); thêm `--server.port 8502` nếu cổng bị chiếm. Dùng terminal mới không đặt `SENTIMENT_ARTIFACTS` để app nạp mô hình v1. Tab **Đánh giá mô hình** cho biết nguồn và số review trên tập train.

**Để tái huấn luyện:** tệp corpus hiện chứa cả v1 và v2; tùy chọn `--sources kaggle_dduongdev_v1` chỉ giữ 9.599 dòng v1 nên tạo lại đúng 7.679 train / 1.920 test, cùng SHA-256 train `7d9222ef…` và test `b1b90ecf…` như báo cáo. Bỏ tùy chọn này sẽ chia tập trên toàn bộ v2 (9.525 / 2.382). Dùng trực tiếp [`data/raw/shopee_training.jsonl`](data/raw/shopee_training.jsonl) có sẵn sau khi clone. Không cần tải lại Kaggle hoặc chạy `src.build_dataset --public`. Mỗi lượt chạy tạo train/test và artifacts ở thư mục mới để không ghi đè demo đã khóa. Dừng nếu lệnh nào báo lỗi; soát `selection.json` trước khi đánh giá. Xem [Data Card](docs/DATA_CARD.md) để đối chiếu SHA-256 của corpus v1.

```powershell
$split = 'data/processed/reproduce-v1'
$model = 'artifacts/reproduce-v1'
& $python -m src.prepare_data --output-dir $split --sources kaggle_dduongdev_v1
& $python scripts/validate_dataset.py --train "$split/train.csv" --test "$split/test.csv"
& $python -m src.eda --train "$split/train.csv" --output-dir "$model/eda"
& $python -m src.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-main-v1
& $python -m src.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
```

## Bổ sung review tự thu vào cùng bộ dữ liệu

1. Chuẩn bị lô đã rà riêng tư. Chạy `src.label_reviews export` và `combine` theo [hướng dẫn](docs/03_DU_LIEU_VA_GAN_NHAN.md#2-lấy-mẫu-và-gán-nhãn-khi-có-quyền). Lưu `shopee_authorized_labeled.jsonl` và `annotation_summary.json` cạnh nhau; mỗi lô giữ trong thư mục riêng.
2. Khi đã kiểm nhãn, chạy lệnh dưới đây. Lệnh đối chiếu hash và số nhãn của lô, từ chối ID đã nhập, rồi bổ sung vào **chính** `data/raw/shopee_training.jsonl`. Không cần sửa các dòng Kaggle bằng tay.

   ```powershell
   & $python -m src.build_dataset --collected 'data/raw/batch-01/shopee_authorized_labeled.jsonl' --append
   ```

3. Tạo split và artifacts mới để giữ nguyên v1. Đổi `v2` thành phiên bản tiếp theo ở mỗi lần chạy. Sau khi `src.train` xong, soát `selection.json` rồi mới chạy `src.evaluate`.

   ```powershell
   $split = 'data/processed/v2'
   $model = 'artifacts/v2'
   & $python -m src.prepare_data --output-dir $split
   & $python scripts/validate_dataset.py --train "$split/train.csv" --test "$split/test.csv"
   & $python -m src.eda --train "$split/train.csv" --output-dir "$model/eda"
   & $python -m src.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-main-v2
   & $python -m src.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
   $env:SENTIMENT_ARTIFACTS = (Resolve-Path $model).Path
   & $python -m streamlit run app.py --server.address 127.0.0.1
   ```

`split_manifest.json` ghi hash, phân bố nhãn và số review theo nguồn ở từng tập; `selection.json` ghi quyết định chọn mô hình trước khi chấm test. Trong dữ liệu nghiên cứu, Git chỉ theo dõi corpus `data/raw/shopee_training.jsonl`. ZIP/tệp Kaggle gốc, tệp lô và phiếu nhãn, train/test sinh lại, dự đoán từng dòng và lượt chạy nháp để ngoài Git. Chỉ bổ sung vào corpus các review được phép công bố và đã rà thông tin nhận diện. Bundle demo v1 và số liệu tổng hợp được theo dõi trong `artifacts/`.
