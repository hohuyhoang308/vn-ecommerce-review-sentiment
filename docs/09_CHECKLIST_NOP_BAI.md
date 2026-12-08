# 09 — Checklist hoàn thành và nộp bài

[← Về mục lục](README.md) · [Yêu cầu Đề tài 10](01_YEU_CAU_DE_TAI_10.md) · [Mẫu ghi bằng chứng](10_MAU_DIEN_NHANH.md)

**Chưa đủ để nộp.** `[x]` xác nhận đúng mốc kỹ thuật ghi trên dòng, không thay xác nhận của giảng viên, đánh giá của thành viên hay nghiệm thu bản nộp. Khi chốt một việc, ghi commit, mã lượt chạy hoặc nơi có bằng chứng nội bộ.

## Đã có — bộ chính v1 và quy trình kỹ thuật

- [x] Chỉ nghiên cứu Shopee Việt Nam. Bộ chính v1 có **9.599 review Kaggle**, nhãn do bên công bố cung cấp; **0 review tự thu**. Có [corpus chính](../data/raw/shopee_training.jsonl), [Data Card](DATA_CARD.md) và SHA-256 đối chiếu; các bản nguồn trùng và split sinh lại không theo dõi trong Git.
- [x] Bản chạy local ghi nhận 7.679 train / 1.920 test; manifest và metadata lưu hash và nguồn. Có lệnh QA kiểm giao ID/text và lệnh tái tạo bộ chính trong [README](../README.md#mở-app-và-tái-tạo-bộ-chính-v1).
- [x] Đã tạo 5 biểu đồ EDA trên train và đầu ra CV/test cho Dummy, baseline TF-IDF + Logistic Regression, LinearSVC và ComplementNB. Có pipeline và ma trận của mô hình đã chốt trên train. Điểm của v1 chỉ mô tả bộ Kaggle, không phải điểm đo trên review tự thu.
- [x] Có app và bundle v1 trong Git, mở được sau khi cài dependencies mà không cần tải dữ liệu hay train lại. Đã kiểm dự đoán câu, xử lý lỗi theo dòng và CSV đầu ra. `pip check`, 41/41 kiểm thử và smoke tích hợp giả lập đều đạt; không dùng số smoke làm kết quả đồ án.
- [x] Có mã gán nhãn độc lập, phân xử và thống kê đồng thuận/kappa để dùng cho lô tự thu sau này; đã kiểm bằng dữ liệu giả lập, chưa thực hiện trên review tự thu thật.
- [x] Có [báo cáo Word 40 trang](../reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.docx) và [slide PowerPoint 14 trang](../reports/Thuyet_trinh_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pptx) của nhóm CT07PM, thay thế hai bản nháp cũ.
- [x] **Chốt bản nộp là v1.** Corpus trong Git đã có thêm 2.308 review v2 (nhãn quy đổi từ số sao), nên `src.prepare_data --sources kaggle_dduongdev_v1` được thêm để tái tạo đúng bộ v1. Lượt tái chạy từ clone mới ngày 08/12/2026 (Linux, Python 3.13) cho train/test có SHA-256 `7d9222ef…`/`b1b90ecf…`, chọn lại M1, bảng điểm test và ma trận nhầm lẫn trùng `artifacts/`; 12 lỗi E01–E12 trong báo cáo đều khớp dự đoán của M1. Lượt này do trợ lý AI chạy, chưa thay cho lượt kiểm của thành viên.
- [x] Đã đối chiếu các bảng số trong báo cáo và slide với `artifacts/` v1; sửa số kiểm thử (41), tài liệu tham khảo [1] trỏ tới tag `nop-bai-v1`, ghi chú về v2 và khai báo AI trong báo cáo.

## Còn thiếu để nộp

- [ ] Chốt với giảng viên phương án dùng Kaggle v1, đăng ký đề tài, mẫu/BM06 nếu có, deadline, demo và nơi nộp. Nếu đã có xác nhận qua kênh riêng, chỉ bổ sung bằng chứng đúng chỗ, không đưa MSSV hoặc ảnh trao đổi lên Git.
- [ ] Các thành viên rà mẫu nhãn Kaggle, câu gần trùng và giới hạn đại diện; ghi rõ bên cấp nhãn, không tuyên bố nhóm tự gán hoặc mẫu phủ toàn sàn. Kiểm quyền chia sẻ trước khi trích dẫn ví dụ.
- [ ] Đối chiếu từng số trên báo cáo/slide với đúng hash và artifacts v1; viết nhận xét dưới đủ 5 hình, so sánh baseline và hai mô hình, đọc 10–20 lỗi thật đã ẩn nhận diện. Dùng số mẫu trước/sau lọc đúng chỗ và báo precision/recall/F1/support từng lớp.
- [ ] Người khác tái tạo bản chạy từ clone mới hoặc máy thứ hai theo README, đối chiếu EDA, CV/test và giao diện; thử nhập câu/rỗng, CSV hợp lệ/lỗi và tải xuống. Lưu biên bản/ảnh được phép chia sẻ.
- [ ] Mở báo cáo bằng Word, cập nhật mục lục (chuột phải vào mục lục → Update Field → Update entire table) rồi xuất PDF nếu nộp PDF.
- [ ] Rà vị trí trả lời đủ 13 câu, mở báo cáo/slide đã hoàn thiện để soát nội dung và bố cục. Ghi đóng góp thực tế, review chéo, cập nhật [khai báo AI](AI_USAGE.md) và luyện vấn đáp; không ghi việc chưa thực hiện.
- [ ] Khóa commit/tag hoặc ZIP đúng yêu cầu, kiểm quyền đọc, loại cache/venv/dữ liệu riêng tư, mở đúng bản sẽ nộp và lưu xác nhận nộp.

## Chỉ áp dụng nếu bổ sung review tự thu

- [ ] Có kênh/tệp được phép và giới hạn sử dụng được lưu riêng. Rà nhận diện, hai người gán độc lập, phân xử khi cần; ghi đồng thuận, kappa và số mẫu bị loại.
- [ ] Thêm lô đã chốt vào cùng corpus qua `src.build_dataset --collected … --append`; giữ được nguồn gốc từng dòng. Tạo split/artifacts mới, báo số mẫu theo nguồn, kiểm trùng lại và không ghi đè kết quả v1.
