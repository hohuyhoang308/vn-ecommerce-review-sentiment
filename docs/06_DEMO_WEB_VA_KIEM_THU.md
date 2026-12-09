# 06 — Demo React + FastAPI và kiểm thử

[← Về mục lục](README.md) · [Tiếp: báo cáo và bảo vệ →](07_BAO_CAO_SLIDE_VA_BAO_VE.md)

**Chủ trì:** Trần Trung Nguyên. **Đã có:** giao diện React, API FastAPI, CSV tự viết và mô hình demo-v3 kèm bảng điểm và ma trận trong Git; không cần tải dữ liệu để mở demo. Tab đánh giá cho biết phiên bản và số dòng theo nguồn trên train nếu có metadata; không đồng nhất số train với tổng corpus. **Còn thiếu:** nghiệm thu độc lập, lưu bằng chứng và ảnh của bản sẽ nộp.

Cài Python và Node.js theo [README](../README.md#cài-và-kiểm-thử). Mở hai terminal: chạy `python -m uvicorn reviewscope.api.main:app --host 127.0.0.1 --port 8000` từ thư mục gốc bằng Python của `.venv`; chạy `npm ci` rồi `npm run dev` trong `frontend/`. Giao diện ở [localhost:5173](http://localhost:5173), tài liệu API ở [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). Vite chuyển các yêu cầu `/api` sang backend.

API mặc định đọc mô hình và kết quả trong `artifacts/demo-v3/`. Đặt `SENTIMENT_ARTIFACTS=artifacts` để trình diễn đúng bundle v1 của báo cáo. Để thử lượt chạy khác, đặt `SENTIMENT_ARTIFACTS` trỏ đến thư mục có pipeline, metadata và kết quả của cùng lượt, rồi khởi động lại API. Khi thiếu pipeline, vẫn tải được CSV mẫu và API báo không thể dự đoán; khi chỉ thiếu kết quả đánh giá, dự đoán vẫn chạy được.

## 1. Các chức năng cần nghiệm thu

1. **Tổng quan gọn:** nêu mục đích “Phân tích cảm xúc review Shopee Việt Nam”; ghi hai nhãn, dữ liệu huấn luyện và giới hạn đối với câu trung tính, trộn ý hoặc khác nhóm sản phẩm được lấy mẫu. Đặt mã phiên bản/mô hình đang chạy trong phần thông tin.
2. **Một review:** Nhập nội dung, bấm Phân tích, hiện “Tích cực”/“Tiêu cực”. Khi người dùng sửa câu, kết quả cũ cần được xóa hoặc ghi rõ đó là kết quả của lần chạy trước. Dùng ví dụ tự viết có dấu, không dấu và phủ định.
3. **CSV:** tải file UTF-8 hoặc UTF-8 BOM, bắt buộc cột `text`; có thể giữ thêm `review_id` nếu có. Giữ thứ tự hàng. Dòng rỗng nhận `status=error` và `error_reason`, vẫn phân tích các dòng còn lại. Hiện số hợp lệ/lỗi, thống kê nhãn trong các dòng hợp lệ và nút tải CSV kết quả.
4. **Mô hình và giới hạn:** mở màn hình đánh giá để xem bảng điểm và ma trận đã lưu. Macro-F1 và confusion matrix lấy từ artifacts test, không tính từ CSV thiếu nhãn thật.

## 2. Hợp đồng kỹ thuật và mẫu demo

- FastAPI nạp pipeline một lần lúc khởi động. Chỉ nạp `.joblib` do nhóm tạo; không cho người dùng tải mô hình lên. Nếu đổi bundle, khởi động lại API và kiểm tra `/api/health`.
- `predict(texts)` phải trả cùng số nhãn và đúng thứ tự, đọc thứ tự nhãn từ metadata để kiểm. App không fit lại model. Với `LinearSVC`, không có `predict_proba` mặc định; demo chỉ cần nhãn. Kể cả khi có score, không gọi đó là phần trăm chắc chắn nếu chưa hiệu chuẩn và đánh giá.
- Giới hạn: 2 MB, tối đa 2.000 hàng dữ liệu/CSV (không tính hàng tiêu đề), tối đa 5.000 ký tự/review. Thông báo lỗi tệp rỗng, thiếu cột, sai encoding hoặc model thiếu bằng tiếng Việt; không tạo nhãn giả. Khi xử lý CSV có dấu phẩy trong review, đọc/ghi bằng pandas hoặc thư viện CSV; không `split(',')` thủ công.

Dùng [CSV tự viết trong repo](../data/samples/reviews_sample.csv). Cấu trúc minh họa:

```csv
review_id,text
A01,"Đóng gói cẩn thận, hàng đúng mô tả."
A02,"Sản phẩm bị lỗi, shop không hỗ trợ đổi trả."
A03,"Hàng ổn nhưng giao lâu quá."
A04,""
A05,"khong nhu mo ta, that vong"
```

Đầu ra: `review_id` (nếu có), `text`, `predicted_label`, `status`, `error_reason`. Giao diện tải toàn bộ kết quả đã nhận, kể cả khi đang lọc hoặc API tạm gián đoạn. API cũng phục vụ CSV trực tiếp qua `POST /api/predict/batch?format=csv`. CSV xuất theo UTF-8 BOM; ô giống công thức bảng tính được thêm dấu nháy đơn để mở an toàn. Hai câu rõ ý ở đầu dùng để giải thích; nếu model dự đoán sai, dùng làm bài học về giới hạn. Không hard-code nhãn để demo trông đúng.

## 3. Bảng kiểm nghiệm thu có người khác chạy

| Ca | Kết quả kỹ thuật cần kiểm |
|---|---|
| Nhập câu tiếng Việt hợp lệ | Trả 1 nhãn thuộc metadata; cùng câu qua app và `predict()` cho cùng nhãn. |
| Nhập rỗng/chỉ khoảng trắng | Hiện yêu cầu nhập nội dung, không dự đoán. |
| Đổi câu hoặc đổi file | Không nhầm kết quả cũ với dữ liệu mới. |
| CSV mẫu | 5 hàng đầu ra, 4 hợp lệ và 1 lỗi; thứ tự ID giữ nguyên, dấu tiếng Việt đọc lại được. |
| CSV thiếu `text`, tệp hỏng, quá giới hạn | Có thông báo cụ thể, app vẫn dùng tiếp được sau khi sửa. |
| Upload CSV có dấu phẩy/dòng xuống trong trường được trích dẫn | Parser không làm tăng sai số hàng; hiển thị/ghi được nội dung. |
| Thả nhiều CSV cùng lúc | Báo chỉ nhận một tệp; vẫn có thể chọn lại tệp hợp lệ. |
| Số liệu đánh giá thiếu hoặc lệch ma trận | Báo chưa có kết quả, cho tải lại; dự đoán vẫn hoạt động. |
| Pipeline thiếu hoặc không tải được | Thông báo cách tạo/nạp model theo README, không hiện kết quả giả. |
| Chạy máy khác | Cài theo requirements, nạp cùng pipeline, chạy demo local, tải CSV được. |

Lưu `reports/evidence/demo_check.md` (ngày, người chạy, máy/Python, ca và kết quả), ảnh nhập một câu, CSV và đánh giá.

**Kiểm thử tự động:** chạy `python -m unittest discover -s tests -p test_api.py -v` từ thư mục gốc bằng Python của `.venv`. Playwright dùng cổng riêng cho API và Vite. Từ `frontend/`, chạy `npx playwright install chromium`, đặt biến `PYTHON` đến tệp thực thi Python trong `.venv` rồi chạy `npm run test:e2e`. Xem [lệnh đầy đủ trong README](../README.md#mở-app-và-tái-tạo-bộ-chính-v1).

**Kịch bản bảo vệ 2–3 phút:** Phân tích hai review trái chiều → thử câu pha trộn và nói vì sao model có thể sai → tải CSV mẫu, chỉ một dòng lỗi và tải kết quả → mở confusion matrix, đọc một kiểu nhầm. Dự phòng ảnh/chụp màn hình nếu máy trình chiếu gặp lỗi; vẫn luyện demo trực tiếp bằng máy nhóm đã kiểm.
