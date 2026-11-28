# 06 — Demo Streamlit và kiểm thử

[← Về mục lục](README.md) · [Tiếp: báo cáo và bảo vệ →](07_BAO_CAO_SLIDE_VA_BAO_VE.md)

**Chủ trì:** Trần Trung Nguyên. **Đã có:** app, CSV tự viết và mô hình bộ chính v1 kèm bảng điểm và ma trận đã có trong Git; không cần tải dữ liệu để mở demo. Tab đánh giá cho biết phiên bản và số dòng theo nguồn trên train nếu có metadata; không đồng nhất số train với tổng corpus. **Còn thiếu:** nghiệm thu độc lập, lưu bằng chứng và ảnh của bản sẽ nộp.

Chạy `python -m streamlit run app.py` từ thư mục gốc. Mặc định đọc mô hình/kết quả từ `artifacts/`; `SENTIMENT_ARTIFACTS` chọn thư mục riêng cho lượt chạy mới; giữ cùng metadata và kết quả của lượt đó. Chỉ nạp tệp do nhóm tạo. Nếu chưa có pipeline, app vẫn mở, cho tải CSV mẫu và báo chưa thể dự đoán.

## 1. Các chức năng cần nghiệm thu

1. **Tổng quan gọn:** nêu mục đích “Phân tích cảm xúc review Shopee Việt Nam”; ghi hai nhãn, dữ liệu huấn luyện và giới hạn đối với câu trung tính, trộn ý hoặc khác nhóm sản phẩm được lấy mẫu. Đặt mã phiên bản/mô hình đang chạy trong phần thông tin.
2. **Một review:** `st.text_area`, nút Phân tích, hiện “Tích cực”/“Tiêu cực”. Khi người dùng sửa câu, kết quả cũ cần được xóa hoặc ghi rõ đó là kết quả của lần chạy trước. Dùng ví dụ tự viết có dấu, không dấu và phủ định.
3. **CSV:** tải file UTF-8 hoặc UTF-8 BOM, bắt buộc cột `text`; có thể giữ thêm `review_id` nếu có. Giữ thứ tự hàng. Dòng rỗng nhận `status=error` và `error_reason`, vẫn phân tích các dòng còn lại. Hiện số hợp lệ/lỗi, thống kê nhãn trong các dòng hợp lệ và nút tải CSV kết quả.
4. **Mô hình và giới hạn:** có thể để một khối cuối trang hoặc tab `Đánh giá` hiển thị bảng/ảnh đã lưu. Macro-F1 và confusion matrix lấy từ artifacts test, không tính từ CSV thiếu nhãn thật. Không cần thiết kế nhiều trang.

## 2. Hợp đồng kỹ thuật và mẫu demo

- Nạp cả pipeline từ đường dẫn tương đối theo repo (xác định từ vị trí file), dùng `st.cache_resource` hoặc cơ chế tương đương. Chỉ nạp `.joblib` do nhóm tạo; không cho người dùng upload model. Khi đưa model mới, restart app hoặc đổi khóa cache theo phiên bản.
- `predict(texts)` phải trả cùng số nhãn và đúng thứ tự, đọc thứ tự nhãn từ metadata để kiểm. App không fit lại model. Với `LinearSVC`, không có `predict_proba` mặc định; demo chỉ cần nhãn. Kể cả khi có score, không gọi đó là phần trăm chắc chắn nếu chưa hiệu chuẩn và đánh giá.
- Giới hạn đề xuất: 2 MB, tối đa 2.000 hàng/CSV, tối đa 5.000 ký tự/review. Code và hướng dẫn dùng cùng giới hạn. Thông báo lỗi tệp rỗng, thiếu cột, sai encoding hoặc model thiếu bằng tiếng Việt; không tạo nhãn giả. Khi xử lý CSV có dấu phẩy trong review, đọc/ghi bằng pandas hoặc thư viện CSV; không `split(',')` thủ công.

Dùng [CSV tự viết trong repo](../data/samples/reviews_sample.csv). Cấu trúc minh họa:

```csv
review_id,text
A01,"Đóng gói cẩn thận, hàng đúng mô tả."
A02,"Sản phẩm bị lỗi, shop không hỗ trợ đổi trả."
A03,"Hàng ổn nhưng giao lâu quá."
A04,""
A05,"khong nhu mo ta, that vong"
```

Đầu ra: `review_id` (nếu có), `text`, `predicted_label`, `status`, `error_reason`. CSV xuất theo UTF-8 BOM; ô giống công thức bảng tính được thêm dấu nháy đơn để mở an toàn. Hai câu rõ ý ở đầu dùng để giải thích; nếu model dự đoán sai, dùng làm bài học về giới hạn. Không hard-code nhãn để demo trông đúng.

## 3. Bảng kiểm nghiệm thu có người khác chạy

| Ca | Kết quả kỹ thuật cần kiểm |
|---|---|
| Nhập câu tiếng Việt hợp lệ | Trả 1 nhãn thuộc metadata; cùng câu qua app và `predict()` cho cùng nhãn. |
| Nhập rỗng/chỉ khoảng trắng | Hiện yêu cầu nhập nội dung, không dự đoán. |
| Đổi câu hoặc đổi file | Không nhầm kết quả cũ với dữ liệu mới. |
| CSV mẫu | 5 hàng đầu ra, 4 hợp lệ và 1 lỗi; thứ tự ID giữ nguyên, dấu tiếng Việt đọc lại được. |
| CSV thiếu `text`, tệp hỏng, quá giới hạn | Có thông báo cụ thể, app vẫn dùng tiếp được sau khi sửa. |
| Upload CSV có dấu phẩy/dòng xuống trong trường được trích dẫn | Parser không làm tăng sai số hàng; hiển thị/ghi được nội dung. |
| Pipeline thiếu hoặc không tải được | Thông báo cách tạo/nạp model theo README, không hiện kết quả giả. |
| Chạy máy khác | Cài theo requirements, nạp cùng pipeline, chạy demo local, tải CSV được. |

Lưu `reports/evidence/demo_check.md` (ngày, người chạy, máy/Python, ca và kết quả), ảnh nhập một câu, CSV và đánh giá. Lệnh chạy demo trên Windows:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Kịch bản bảo vệ 2–3 phút:** Phân tích hai review trái chiều → thử câu pha trộn và nói vì sao model có thể sai → tải CSV mẫu, chỉ một dòng lỗi và tải kết quả → mở confusion matrix, đọc một kiểu nhầm. Dự phòng ảnh/chụp màn hình nếu máy trình chiếu gặp lỗi; vẫn luyện demo trực tiếp bằng máy nhóm đã kiểm.
