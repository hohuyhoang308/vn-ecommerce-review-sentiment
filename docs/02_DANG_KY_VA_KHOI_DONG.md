# 02 — Đăng ký đề tài và xác nhận phạm vi

[← Về mục lục](README.md) · [Tiếp: dữ liệu →](03_DU_LIEU_VA_GAN_NHAN.md)

**Đầu mối:** Hồ Huy Hoàng. **Trạng thái:** phạm vi chỉ Shopee Việt Nam; bộ chính v1 có 9.599 review Kaggle và 0 tự thu. Chưa ghi nhận xác nhận phương án hoặc lịch nộp từ giảng viên. PDF yêu cầu nêu nguồn và ít nhất ba mục tiêu/câu hỏi (tr. 1, mục 2); năm câu riêng ở tr. 5 vẫn phải trả lời trong báo cáo và vấn đáp.

## Bản nháp để Hoàng duyệt và gửi giảng viên

**Tiêu đề:** Đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm (04224)

> Kính chào Thầy/Cô, em là Hồ Huy Hoàng, lớp CT07PM. Nhóm em gồm Hồ Huy Hoàng, Trần Tuấn Anh, Nguyễn Hoàng Anh Khoa và Trần Trung Nguyên. Nhóm xin đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm.
>
> Nhóm đề xuất phân loại cảm xúc chung của một đánh giá tiếng Việt trên **Shopee Việt Nam** thành tích cực hoặc tiêu cực, chỉ dựa vào nội dung. Bộ chính v1 gồm 9.599 đánh giá từ [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), giữ nguyên nhãn do bên công bố cung cấp. Hiện chưa có review tự thu; nếu có kênh được phép, nhóm sẽ rà riêng tư, gán nhãn độc lập và bổ sung vào cùng corpus với nguồn riêng từng dòng. Điểm sao không dùng để gán lại nhãn hoặc làm đầu vào.
>
> 1. Sau khi làm sạch, tỷ lệ nhãn và độ dài review khác nhau thế nào giữa hai lớp?
> 2. Trên cùng cách chia và cùng độ đo macro-F1, TF-IDF + LinearSVC và TF-IDF + Complement Naive Bayes đạt kết quả ra sao so với baseline TF-IDF + Logistic Regression?
> 3. Mô hình bỏ sót bao nhiêu review tiêu cực? Những lỗi nào liên quan đến câu phủ định, mỉa mai hoặc lẫn nhiều ý?
> 4. Thêm cụm hai tiếng vào TF-IDF có cải thiện macro-F1 so với chỉ dùng từng tiếng không?
>
> Nhóm xin Thầy/Cô xác nhận còn suất Đề tài 10 và phương án chỉ Shopee Việt Nam, hai nhãn, dùng bộ công khai có nhãn làm bản v1 có phù hợp không. Nhờ Thầy/Cô cho nhóm xin mốc nộp, mẫu báo cáo hoặc BM06 (nếu có), yêu cầu demo và hình thức nộp. Em cảm ơn Thầy/Cô.

**Trước khi gửi:** Hoàng kiểm mốc đăng ký và điền MSSV trực tiếp trong kênh riêng nếu cần. Không đưa MSSV, ảnh trao đổi hoặc thông tin liên hệ riêng lên repo. Xem [nguồn và quy trình bổ sung review](03_DU_LIEU_VA_GAN_NHAN.md).

## Phạm vi đề xuất và cách kiểm chứng

**Phạm vi nhóm chốt:** chỉ Shopee Việt Nam, hai nhãn cho toàn đánh giá. Giữ nhãn Kaggle và rà mẫu để hiểu giới hạn. Chỉ với lô tự thu, hai người gán độc lập và phân xử nếu cần. Không lấy sao làm nhãn cảm xúc.

| Câu | Bằng chứng cần có để Hoàng tổng hợp |
|---|---|
| 1 — Dữ liệu | Bảng số trước/sau từng bước lọc, phân bố hai nhãn và biểu đồ độ dài tách lớp trên train. Dùng thống kê tệp gốc cho mô tả nguồn, không thay số sau lọc. |
| 2 — So sánh | Bảng CV và test báo riêng Logistic Regression cùng LinearSVC, ComplementNB và Dummy đối chứng. Dùng macro-F1 để hai lớp có trọng số ngang nhau; báo accuracy phụ và độ đo theo lớp. Chốt mô hình bằng CV trên train, không đổi theo điểm test. Không cam kết mô hình phức tạp hơn sẽ thắng. |
| 3 — Đọc lỗi | Ô nhãn thật `negative`, dự đoán `positive` trong ma trận là số phàn nàn bị bỏ sót; đọc kèm recall và tổng số mẫu `negative`. Dùng lỗi thật đã ẩn thông tin; nếu không thấy ca mỉa mai rõ ràng, ghi chưa quan sát thay vì lấy ví dụ tự viết làm lỗi test. |
| 4 — Tiếng Việt | So sánh word 1-gram với word 1–2 gram trong cùng pipeline Logistic Regression, cùng fold, giữ các lựa chọn khác cố định. Giữ dấu và từ phủ định; giải thích mặc định tách theo tiếng hoặc cụm chứ chưa phải tách từ tiếng Việt, và không suy từ điểm tổng rằng mô hình đã hiểu phủ định. |

**Xác nhận học phần:** Hoàng duyệt và gửi theo lịch giảng viên. Ghi phản hồi thực tế về nguồn, phạm vi, hạn và đầu ra theo [08](08_PHAN_CONG_VA_TIEN_DO.md). Việc đã chạy kỹ thuật với bộ Kaggle không đồng nghĩa phương án đã được giảng viên duyệt hoặc bài đã nộp.

Xem [khai báo hỗ trợ AI](AI_USAGE.md) và phần Hoàng cần tự kiểm trước khi gửi.

## Việc làm sau khi có phản hồi

- Ghi xác nhận đề tài/nguồn, hạn và cách nộp ở nơi nhóm có thể đối chiếu. Chỉ bổ sung thông tin cá nhân vào bản gửi riêng.
- Đối chiếu mục kênh thu ở [checklist](09_CHECKLIST_NOP_BAI.md). Chỉ chạy chính thức khi có nguồn được phép và phạm vi đã rõ.
- Cài và chạy theo [README dự án](../README.md); không cần tạo lại repo hay sao chép cấu trúc thư mục từ tài liệu này.
