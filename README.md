# Phân tích cảm xúc đánh giá sản phẩm tiếng Việt

Đề tài 10 · Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224)

## Thành viên và đánh giá đóng góp (CT07PM)

Mức độ đóng góp được đánh giá riêng cho từng thành viên trên thang 0–100%, dựa trên phần việc đã bàn giao và mức ảnh hưởng đến dự án.

| Thành viên | MSSV | Mức độ đóng góp vào công việc nhóm | Công việc và đánh giá |
|---|---|---|---|
| **Hồ Huy Hoàng** (`hohuyhoang308`) | `2305CT0393` | `[====================]` **100%** | Xây quy trình chuẩn bị và chia tập dữ liệu, phân tích dữ liệu (EDA), huấn luyện và đánh giá mô hình. Triển khai demo Streamlit ban đầu và chuyển sang React + FastAPI; bổ sung kiểm thử, CI, đóng gói và tích hợp `demo-v3`. Phần bàn giao bao phủ các khâu chính của dự án. |
| **Nguyễn Hoàng Anh Khoa** (`edacall199`) | `2305CT0458` | `[================----]` **80%** | Bổ sung 5.369 đánh giá công khai cho v2 và v3; cập nhật mã nhập và chuẩn bị dữ liệu, kiểm thử nguồn v2, Data Card và tên nguồn v3 trên web. Phần dữ liệu bổ sung được dùng để huấn luyện `demo-v3`. |
| **Trần Trung Nguyên** (`nguyenoder`) | `2305CT0351` | `[==============------]` **70%** | Bàn giao báo cáo DOCX và slide PPTX CT07PM; cập nhật README, hướng dẫn bảo vệ và checklist nộp bài. Phần bàn giao phục vụ trực tiếp bản nộp. Được phân công phụ trách demo và kiểm thử web. |
| **Trần Tuấn Anh** | `2305CT0418` | `[==========----------]` **50%** | Rà soát bản nộp với hỗ trợ của Claude (`e3547ee`): bổ sung tùy chọn tái tạo đúng tập v1, thêm kiểm thử và đồng bộ báo cáo, slide với kết quả v1. Được phân công đối chiếu nguồn, rà nhãn và thông tin riêng tư, soát tài liệu dữ liệu và EDA. Phụ trách thuyết trình. |
| **Nguyễn Thanh Trường** | `2305CT2081` | `[=======-------------]` **35%** | Phụ thuyết trình. |

## Tổng quan dự án

**ReviewScope** phân loại đánh giá **Shopee Việt Nam** thành **tích cực** hoặc **tiêu cực**. Mô hình chỉ dùng nội dung đánh giá. Giao diện hỗ trợ phân tích từng câu, xử lý tệp CSV và xem kết quả kiểm thử mô hình.

| Thư mục | Vai trò |
|---|---|
| [`frontend/`](frontend/) | Giao diện React + TypeScript, chạy bằng Vite. |
| [`reviewscope/`](reviewscope/) | Mã Python: `api/` phục vụ HTTP, `dataset/` chuẩn bị và kiểm dữ liệu, `ml/` chứa EDA, huấn luyện, đánh giá và suy luận. |
| [`tests/`](tests/) · [`frontend/e2e/`](frontend/e2e/) | Kiểm thử Python, smoke test cả pipeline và Playwright. |
| [`data/`](data/) · [`artifacts/`](artifacts/) | Corpus, CSV mẫu, bundle v1 của báo cáo và bundle `demo-v3` của web. |
| [`docs/`](docs/) · [`reports/`](reports/) | Hướng dẫn, báo cáo và slide của đồ án. |

`src/` chỉ giữ đường dẫn tương thích để nạp bundle joblib v1 cũ; toàn bộ logic nằm trong `reviewscope/`.

[Xem cách mở ứng dụng](#mở-app-và-tái-tạo-bộ-chính-v1) · [Kiểm thử demo](docs/06_DEMO_WEB_VA_KIEM_THU.md)

## Trạng thái dữ liệu

| Hạng mục | Hiện trạng |
|---|---|
| **Bản nộp chính thức** | **v1**: 9.599 review `kaggle_dduongdev_v1` (nhãn do bên công bố cung cấp), 7.679 train / 1.920 test, LinearSVC đạt Macro-F1 `0.9378` trên test. Báo cáo, slide và bundle gốc trong `artifacts/` dùng bộ này. v2 là hướng mở rộng: nhãn của 2.308 review bổ sung được quy đổi từ số sao, nên không dùng làm kết quả chính. |
| Corpus trong repo | [`data/raw/shopee_training.jsonl`](data/raw/shopee_training.jsonl): **14.968 review công khai (9.599 `kaggle_dduongdev_v1` + 2.308 `kaggle_khuongxuandinh_v1` + 3.061 `github_nhtlongcs_v1`), 0 review nhóm tự thu**. Nguồn 1: [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment) (`dduongdev`, nhãn có sẵn). Nguồn 2: [Shopee and tiki reviews _ vietnamese version](https://www.kaggle.com/datasets/khngxuninh/shopee-and-tiki-reviews-vietnamese-version) (Khương Xuân Đinh, nhãn quy đổi từ 1–2 / 4–5 sao). Nguồn 3: [nhtlongcs/shopee-reviews-sentiment-analysis](https://github.com/nhtlongcs/shopee-reviews-sentiment-analysis) (`v3.csv`, nhãn quy đổi từ 1–2 / 4–5 sao). |
| Kết quả có sẵn trong Git | [v1](artifacts/test_metrics.csv): 7.679 train / 1.920 test, Macro-F1 `0.9378`. [`demo-v3`](artifacts/demo-v3/test_metrics.csv): 11.280 review huấn luyện công khai + 192 câu tổng hợp / 2.994 review test công khai, Macro-F1 `0.9422`. Các lượt thí nghiệm v2 và v3 trước đó không có bundle trong bản clone. |
| Dữ liệu sẽ bổ sung | Review nhóm tự thu cần được phép sử dụng, rà riêng tư, gán nhãn và phân xử trước khi thêm vào cùng tệp. `source` giữ nguồn của từng dòng; mã review tự thu phải ổn định và không trùng lô trước. |
| Bộ nộp | [Báo cáo PDF 40 trang](reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pdf) · [Word chỉnh sửa](reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.docx) · [Slide PowerPoint 15 slide](reports/Thuyet_trinh_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pptx). Báo cáo và slide dùng ảnh ReviewScope chạy với v1; web mặc định nạp `demo-v3`. |

[Checklist nộp bài](docs/09_CHECKLIST_NOP_BAI.md) · [Data Card](docs/DATA_CARD.md) · [Quy trình thu thập và gán nhãn](docs/03_DU_LIEU_VA_GAN_NHAN.md)

## Cài và kiểm thử

Cần Python **3.12 trở lên** (khuyên dùng 3.14) và Node.js **22.12 trở lên** (khuyên dùng 24 LTS). Từ thư mục gốc, dùng PowerShell:

```powershell
py -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements-dev.txt
& $python -m pip check
& $python -m unittest discover -s tests -v
& $python -m tests.smoke_test
```

macOS/Linux: dùng `python3 -m venv .venv` rồi thay `& $python` trong các lệnh bằng `.venv/bin/python`. Smoke test không dùng hay thay đổi bộ dữ liệu chính.

## Mở app và tái tạo bộ chính v1

Web mặc định dùng [bundle demo-v3](artifacts/demo-v3/metadata.json): LinearSVC với TF-IDF từ và ký tự, huấn luyện trên 11.280 review công khai và 192 câu đối chứng phủ định tổng hợp. Các câu tổng hợp chỉ dùng lúc train; dự đoán dùng trực tiếp mô hình. Macro-F1 là 94,22% trên 2.994 review giữ riêng của corpus mở rộng; trên cùng 1.920 review test v1, demo-v3 đạt 93,73% và v1 đạt 93,78%. Sau khi cài dependencies, **không cần tải dữ liệu hoặc train lại để mở demo**:

**Terminal 1 — API (từ thư mục gốc):**

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -m uvicorn reviewscope.api.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — giao diện (từ thư mục gốc):**

```powershell
cd frontend
npm ci
npm run dev
```

Mở [giao diện React](http://localhost:5173) để phân tích một review, xử lý CSV hoặc xem kết quả đánh giá mô hình. Vite proxy các yêu cầu `/api` đến FastAPI; xem [tài liệu API](http://127.0.0.1:8000/docs) hoặc [trạng thái nạp mô hình](http://127.0.0.1:8000/api/health). Để tái hiện bản v1 trong báo cáo, đặt `$env:SENTIMENT_ARTIFACTS = 'artifacts'` trước khi chạy API. Để tái huấn luyện demo-v3, chạy `python -m reviewscope.ml.train_demo --output-dir artifacts/reproduce-demo-v3` từ thư mục gốc repo.

**Kiểm tra bản build:** giữ API chạy, mở terminal trong `frontend/`, chạy `npm run build` rồi `npm run preview`. Mở URL Vite in ra (mặc định [http://localhost:4173](http://localhost:4173)). Preview cũng dùng proxy `/api` và chỉ dùng để kiểm tra bản build cục bộ. Khi triển khai, máy chủ web phục vụ `frontend/dist/` và chuyển nguyên đường dẫn `/api/*` tới Uvicorn trên cùng tên miền.

**Kiểm thử trình duyệt:** Playwright tự khởi động API và Vite trên cổng riêng (8100 và 5174). Từ `frontend/`, chạy:

```powershell
npx playwright install chromium
$env:PYTHON = (Resolve-Path '..\.venv\Scripts\python.exe').Path
npm run test:e2e
```

Trên macOS/Linux, dùng `PYTHON="$(pwd)/../.venv/bin/python" npm run test:e2e` sau khi cài Chromium. `PYTHON` là đường dẫn đến **tệp thực thi Python**, không phải thư mục `.venv`. Xem [hướng dẫn nghiệm thu demo](docs/06_DEMO_WEB_VA_KIEM_THU.md) để kiểm tra CSV và đối chiếu số liệu v1.

**Để tái huấn luyện:** tệp corpus hiện chứa cả ba nguồn công khai; tùy chọn `--sources kaggle_dduongdev_v1` chỉ giữ 9.599 dòng v1 nên tạo lại đúng 7.679 train / 1.920 test, cùng SHA-256 train `7d9222ef…` và test `b1b90ecf…` như báo cáo. Bỏ tùy chọn này sẽ chia tập trên toàn bộ corpus v3 (11.974 / 2.994). Dùng trực tiếp [`data/raw/shopee_training.jsonl`](data/raw/shopee_training.jsonl) có sẵn sau khi clone. Không cần tải lại Kaggle hoặc chạy `reviewscope.dataset.build_dataset --public`. Mỗi lượt chạy tạo train/test và artifacts ở thư mục mới để không ghi đè demo đã khóa. Dừng nếu lệnh nào báo lỗi; soát `selection.json` trước khi đánh giá. Xem [Data Card](docs/DATA_CARD.md) để đối chiếu SHA-256 của corpus v1.

```powershell
$split = 'data/processed/reproduce-v1'
$model = 'artifacts/reproduce-v1'
& $python -m reviewscope.dataset.prepare_data --output-dir $split --sources kaggle_dduongdev_v1
& $python -m reviewscope.dataset.validate_dataset --train "$split/train.csv" --test "$split/test.csv"
& $python -m reviewscope.ml.eda --train "$split/train.csv" --output-dir "$model/eda"
& $python -m reviewscope.ml.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-main-v1
& $python -m reviewscope.ml.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
```

## Bổ sung review tự thu vào cùng bộ dữ liệu

1. Chuẩn bị lô đã rà riêng tư. Chạy `reviewscope.dataset.label_reviews export` và `combine` theo [hướng dẫn](docs/03_DU_LIEU_VA_GAN_NHAN.md#2-lấy-mẫu-và-gán-nhãn-khi-có-quyền). Lưu `shopee_authorized_labeled.jsonl` và `annotation_summary.json` cạnh nhau; mỗi lô giữ trong thư mục riêng.
2. Khi đã kiểm nhãn, chạy lệnh dưới đây. Lệnh đối chiếu hash và số nhãn của lô, từ chối ID đã nhập, rồi bổ sung vào **chính** `data/raw/shopee_training.jsonl`. Không cần sửa các dòng Kaggle bằng tay.

   ```powershell
   & $python -m reviewscope.dataset.build_dataset --collected 'data/raw/batch-01/shopee_authorized_labeled.jsonl' --append
   ```

3. Tạo split và artifacts mới để giữ nguyên v1. Đổi `local-run-01` thành tên thư mục mới ở mỗi lần chạy. Sau khi `reviewscope.ml.train` xong, soát `selection.json` rồi mới chạy `reviewscope.ml.evaluate`.

   ```powershell
   $split = 'data/processed/local-run-01'
   $model = 'artifacts/local-run-01'
   & $python -m reviewscope.dataset.prepare_data --output-dir $split
   & $python -m reviewscope.dataset.validate_dataset --train "$split/train.csv" --test "$split/test.csv"
   & $python -m reviewscope.ml.eda --train "$split/train.csv" --output-dir "$model/eda"
   & $python -m reviewscope.ml.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-local-run-01
   & $python -m reviewscope.ml.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
   # Dừng API cũ trước khi khởi động lại với bundle mới.
   $env:SENTIMENT_ARTIFACTS = (Resolve-Path $model).Path
   & $python -m uvicorn reviewscope.api.main:app --host 127.0.0.1 --port 8000
   ```

   API chỉ đọc bundle lúc khởi động. Để quay lại demo-v3 mặc định, bỏ biến `SENTIMENT_ARTIFACTS` (`Remove-Item Env:SENTIMENT_ARTIFACTS` trong PowerShell hoặc `unset SENTIMENT_ARTIFACTS` trong Bash), rồi khởi động lại API.

`split_manifest.json` ghi hash, phân bố nhãn và số review theo nguồn ở từng tập; `selection.json` ghi quyết định chọn mô hình trước khi chấm test. Trong dữ liệu nghiên cứu, Git chỉ theo dõi corpus `data/raw/shopee_training.jsonl`. ZIP/tệp Kaggle gốc, tệp lô và phiếu nhãn, train/test sinh lại, dự đoán từng dòng và lượt chạy nháp để ngoài Git. Chỉ bổ sung vào corpus các review được phép công bố và đã rà thông tin nhận diện. Bundle v1, demo-v3 và số liệu tổng hợp được theo dõi trong `artifacts/`.
