# 05 — Huấn luyện, tuning, đánh giá và phân tích lỗi

[← Về mục lục](README.md) · [Tiếp: demo →](06_DEMO_WEB_VA_KIEM_THU.md)

**Chủ trì:** Nguyễn Hoàng Anh Khoa. **Đầu vào:** split đã khóa và hợp đồng `text` → `label`. **Bàn giao:** code chạy lại được; `artifacts/` lưu bảng CV/test, pipeline, metadata và ma trận v1. Dự đoán từng dòng và tệp phân tích lỗi được tạo ở thư mục chạy lại local.

## 1. Chạy theo thứ tự để có bộ số liệu đáng tin

| Mã | Pipeline | Cấu hình đầu và mục đích |
|---|---|---|
| B0 | `DummyClassifier(strategy='most_frequent')` | Luôn đoán lớp nhiều nhất trong train của từng fold. Giúp phát hiện khi accuracy đánh lừa. |
| B1 | TF-IDF + `LogisticRegression` | **Baseline riêng của Đề tài 10.** Giữ cố định một cấu hình: word unigram, `min_df=2`, `C=1`, `max_iter=2000`; ghi `random_state=42` nếu bộ giải dùng seed. Phải có kết quả riêng, kể cả khi dùng nó cho app. |
| M1 | TF-IDF + `LinearSVC` | Hợp cho vector thưa, nhiều chiều. Thử `C ∈ {0.1, 1, 10}`, `class_weight ∈ {None, 'balanced'}` và word unigram/bigram. |
| M2 | TF-IDF + `ComplementNB` | Đối chứng đơn giản, phù hợp đặc trưng TF-IDF không âm. Thử `alpha ∈ {0.1, 0.5, 1}` và word unigram/bigram; không áp scaler làm đặc trưng âm. |

1. **Chạy nhỏ trên train:** đọc CSV, `X=train['text']`, `y=train['label']`, kiểm dtype/nhãn. Chạy B0/B1 trước để xác nhận mã chạy được. Mọi so sánh dùng cùng split, cùng thứ tự nhãn.
2. **CV:** dùng `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`. Chạy `cross_validate` cho baseline và `GridSearchCV` cho M1/M2 với cùng cách chia. Truyền nguyên pipeline, dùng `scoring='f1_macro'` hoặc `scoring` nhiều độ đo và `refit='f1_macro'`. Tên tham số dựa trên tên bước, ví dụ `tfidf__ngram_range` và `model__C`. Lưu CSV kết quả từng cấu hình, mean/std, config tốt nhất. CV dùng để chọn; điểm CV sau tuning vẫn có thiên lệch do tìm cấu hình, không thay cho test.
3. **Thử nghiệm có kiểm soát:** với cùng model và các cấu hình khác giữ nguyên, so `(1,1)` với `(1,2)` trên cùng fold để trả lời câu hỏi nghiên cứu. Nếu thử char n-gram, làm riêng trên train. Ghi thời gian và khác biệt quan sát; không kết luận chỉ vì chênh lệch rất nhỏ.
4. **Chốt trước khi xem test:** ưu tiên macro-F1 CV cao nhất trong các pipeline thực sự dùng văn bản, gồm B1, M1, M2. Nếu chênh dưới 0,005 (quy ước đề xuất viết trước), ưu tiên cấu hình đơn giản hơn và ghi lý do; B0 chỉ để đối chứng. Ghi `selection.json` gồm seed, tập, cấu hình, quy tắc, lý do trước khi đo test.
5. **Đánh giá test:** fit lại các pipeline với cấu hình đã chốt trên toàn train (hoặc dùng kết quả `refit`); đánh giá B0/B1/M1/M2 trên test khóa trong cùng lượt. Việc model khác tốt hơn tình cờ trên test không phải lý do đổi model demo. Lưu bài học và đề xuất kiểm tra lại bằng tập giữ riêng mới nếu nghiên cứu tiếp.

### Chạy khung Python sau khi chốt phạm vi và split

Từ thư mục gốc, trong môi trường Python đã tạo theo [hướng dẫn cài đặt](../README.md#cài-và-kiểm-thử), cài dependencies và kiểm tra như sau:

```powershell
python -m pip install -r requirements.txt
python -m pip check
$split = 'data/processed/reproduce-v1'
$model = 'artifacts/reproduce-v1'
python -m reviewscope.dataset.prepare_data --output-dir $split --sources kaggle_dduongdev_v1
python -m reviewscope.dataset.validate_dataset --train "$split/train.csv" --test "$split/test.csv"
python -m reviewscope.ml.train --train "$split/train.csv" --manifest "$split/split_manifest.json" --output-dir $model --dataset shopee-vn-main-v1
```

`reviewscope.ml.train` chỉ đọc train và hash trong manifest; không mở CSV test. Khi dùng manifest, đánh giá từ chối tệp test không khớp ngay từ lần đầu. Trong `artifacts/cv_results.csv`, hai hàng B1 dùng cùng cấu hình ngoại trừ n-gram: unigram là baseline dùng để chọn, unigram + bigram chỉ để trả lời câu hỏi nghiên cứu. Dừng nếu một lệnh báo lỗi và chọn `$split`, `$model` mới nếu đã chạy trước đó. Sau khi xem `$model/selection.json`, chạy:

```powershell
python -m reviewscope.ml.evaluate --train "$split/train.csv" --test "$split/test.csv" --output-dir $model
```

Chỉ nạp pipeline `.joblib` do nhóm tạo. Giữ kết quả chạy lại trong thư mục local; không commit dự đoán từng dòng hoặc tệp chứa dữ liệu review.

Luồng v1 chạy trên [bộ chính Kaggle](../README.md#mở-app-và-tái-tạo-bộ-chính-v1). Khi điền bảng, đối chiếu `selection.json`, `test_metrics.csv` và hash manifest của đúng lượt chạy; không dùng điểm smoke hoặc suy rằng điểm v1 là điểm trên review tự thu.

## 2. Độ đo phải hiểu để trả lời khi bảo vệ

- **Accuracy:** số đúng chia cho tổng; dễ bị lớp nhiều mẫu chi phối. Chẳng hạn, nếu 60% tập test là tiêu cực, đoán toàn lớp tiêu cực đạt 60% accuracy nhưng không nhận ra đánh giá tích cực nào. Đây là ví dụ, không phải tỷ lệ của dữ liệu nghiên cứu.
- **Precision lớp tiêu cực:** trong số review bị gắn cờ tiêu cực, bao nhiêu thực sự có nhãn tiêu cực. Thấp → đội xử lý xem nhiều cảnh báo sai.
- **Recall lớp tiêu cực:** trong toàn bộ review tham chiếu tiêu cực, bắt được bao nhiêu. Thấp → bỏ sót phàn nàn.
- **Macro-F1:** tính F1 từng lớp rồi lấy trung bình đều để cả hai nhãn có trọng số như nhau. Báo `precision`, `recall`, `F1`, `support` từng lớp và ghi cách xử lý lớp không được dự đoán (`zero_division=0`).
- **Ma trận nhầm lẫn:** hàng là nhãn thật, cột là nhãn dự đoán, thứ tự `negative`, `positive`. Ô hàng `negative` cột `positive` là phàn nàn bị bỏ sót nếu coi `negative` là lớp cần phát hiện. Khi nói FP/FN, nêu rõ lớp quan tâm là gì.

| Pipeline | CV macro-F1 (mean ± std) | Test macro-F1 | Test accuracy | Precision tiêu cực | Recall tiêu cực |
|---|---|---|---|---|---|
| Dummy | Điền sau khi chạy | | | | |
| TF-IDF + Logistic Regression | | | | | |
| TF-IDF + LinearSVC | | | | | |
| TF-IDF + ComplementNB | | | | | |

Dùng điểm nhất quán; ví dụ 0,05 chênh lệch F1 = 5 điểm phần trăm khi biểu diễn trên thang 0–100. `std` giữa các fold không phải khoảng tin cậy.

## 3. Đọc lỗi trước khi sửa tiếp

- Dùng `test_predictions.csv` và danh sách ID trong `error_analysis.md` để đối chiếu với test local. Không công bố ID hoặc văn bản chưa được phép. Đếm từng hướng nhầm trước.
- Chọn khoảng **10–20 lỗi thật** theo quy tắc có thể lặp (chẳng hạn tối đa 5 mỗi hướng và thêm nhóm đặc biệt nếu thấy). Lập bảng `ID`, trích đoạn đã ẩn thông tin, nhãn thật, nhãn đoán, nhóm lỗi, lý giải và cách thử cải thiện.
- Nhóm lỗi gợi ý: câu phủ định (“không đáng tiền”), mỉa mai (“đóng gói rất có tâm, mở ra vỡ hết”), đánh giá nhiều khía cạnh (“hàng tốt nhưng giao trễ”), teencode/không dấu, câu quá ngắn, lệch nhãn. Các ví dụ trong ngoặc là ví dụ minh họa, không ghi như mẫu sai thật.
- Ghi hạn chế của nhãn, review trùng gần và giới hạn khi suy rộng từ những shop/ngành hàng được phép lấy dữ liệu. Không đánh giá độ chính xác trên batch không có nhãn thật; tỷ lệ nhãn dự đoán chỉ là thống kê đầu ra.

## 4. Tệp phải bàn giao cho Nguyên

| Tệp | Nội dung tối thiểu |
|---|---|
| `artifacts/sentiment_pipeline.joblib` | Cả quy trình tiền xử lý và mô hình, nhận danh sách `str`, trả nhãn. |
| `artifacts/metadata.json` | `model_name`, `labels`, `input_column`, nguồn/train split, seed, phiên bản, cấu hình; tham chiếu bộ kết quả đã công bố. |
| `artifacts/{cv_results.csv,selection.json,test_metrics.csv,confusion_matrix.png,test_predictions.csv,error_analysis.md}` | Số liệu CV, quyết định chọn, bảng/ảnh test, dự đoán và phân tích lỗi. |
| README hoặc notebook chạy từ đầu | Thứ tự chuẩn bị dữ liệu → huấn luyện → đánh giá. Dùng các lệnh đã có trong [README](../README.md). |

**Đủ để bàn giao:** người khác có thể đọc cùng dữ liệu và tái tạo gần đúng số liệu, biết pipeline nào được chọn trước test, nạp pipeline trong một tiến trình Python mới và dự đoán được ít nhất một câu.
