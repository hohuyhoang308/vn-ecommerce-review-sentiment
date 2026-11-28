# 07 — Báo cáo, slide và luyện bảo vệ

[← Về mục lục](README.md) · [Tiếp: phân công →](08_PHAN_CONG_VA_TIEN_DO.md)

**Chủ trì:** Hồ Huy Hoàng tổng hợp. Mỗi người tự viết phần mình làm, đưa số liệu/bằng chứng cho Hoàng, đọc chéo một phần của người khác. Dùng mẫu giảng viên nếu có; đề không ấn định số trang tại mục hướng dẫn chung.

## Bản nháp chỉnh sửa được

- [Báo cáo DOCX](../reports/Bao_cao_nhap.docx) đã có phần giới thiệu, tình trạng nguồn, phương pháp, bảng trống cho kết quả và mục đối chiếu năm hình. Mở bằng Word để điền số từ cùng một lần chạy và viết nhận xét của nhóm.
- [Slide PPTX](../reports/Slide_bao_ve_nhap.pptx) có 10 slide: bài toán, nguồn, EDA, phương pháp, đánh giá, đọc lỗi, demo, kết luận và nguồn tham khảo. Chèn số/hình sau khi có kết quả thật.

Hai tệp đều là **bản nháp**, chưa đủ để nộp. Dùng artifacts của bộ chính đã đối chiếu; ghi v1 có 9.599 review Kaggle, nhãn do bên công bố cấp và 0 tự thu. Không dùng điểm smoke hoặc suy rộng điểm v1 sang mẫu tự thu. Chỉ ghi đóng góp đã thực hiện; thêm MSSV vào bản gửi riêng nếu cần.

## 1. Dàn ý bám cấu trúc mục 7 trong PDF

| Phần | Nội dung cụ thể và hình/bảng nên có | Người viết chính |
|---|---|---|
| 1. Bìa | Điền thông tin theo mẫu giảng viên ở bản gửi riêng; không công khai MSSV trên repo. | Hoàng |
| 2. Giới thiệu | Bài toán phân lớp văn bản, ví dụ đầu vào/đầu ra, mục tiêu và câu hỏi nghiên cứu; phạm vi Shopee và kết quả kỳ vọng. | Hoàng |
| 3. Dữ liệu và làm sạch | Kênh thu được phép, cách chọn mẫu, cách nhóm gán nhãn theo nội dung, vấn đề riêng tư, bảng cột, số dòng và tỷ lệ thiếu; nhật ký lọc, chia tập và chống trùng. | Tuấn Anh |
| 4. EDA | Ít nhất 5 hình có tên, nhãn trục, số liệu và diễn giải. Nói rõ hình nào từ train, mẫu số nào được dùng. | Tuấn Anh |
| 5. Phương pháp | Giải thích xử lý dấu/tách từ, TF-IDF, pipeline, B0/B1/M1/M2, split, CV, tuning và tại sao macro-F1. Sơ đồ `text → tiền xử lý → TF-IDF → model → nhãn`. | Khoa + Tuấn Anh |
| 6. Kết quả | Bảng CV và test; kết quả TF-IDF + Logistic Regression tách riêng; cấu hình chọn trước test; ma trận nhầm lẫn, precision/recall/F1/support từng lớp. | Khoa |
| 7. Lỗi và giới hạn | Ví dụ sai đã ẩn dữ liệu nhận diện; phủ định, mỉa mai, teencode, trái sao, review lẫn hai ý. Nêu giới hạn khung lấy mẫu trong Shopee Việt Nam. | Khoa + Nguyên |
| 8. Triển khai (nếu làm) | App nhận text/CSV, load pipeline, 2–3 ảnh demo và bảng thử máy khác. | Nguyên |
| 9. Kết luận | Trả lời lần lượt câu hỏi nghiên cứu bằng số thật, ghi phạm vi và hướng mở rộng. | Hoàng |
| 10. Phân công, nguồn, phụ lục nếu cần | Đóng góp thực theo người, tên công cụ AI/cách dùng, link nguồn và thư viện; hướng dẫn tái lập hoặc mục lục file bằng chứng. | Cả nhóm |

**Quy tắc khóa số liệu:** bảng EDA lấy CSV EDA; kết quả lấy từ artifacts của lần chạy đã chọn; slide và app dùng cùng phiên bản. Hoàng đối chiếu từng số chính, nhất là N, macro-F1, recall tiêu cực và các ô ma trận. Phân biệt mẫu diễn giải minh họa với câu sai thật. Không ghi gán nhãn tay nếu nhóm chỉ dùng nhãn do bên khác cung cấp.

## 2. Slide và lời thoại

Gợi ý **10–12 slide** tùy thời gian giảng viên: (1) tên đề tài và nhóm, (2) bài toán/câu hỏi, (3) dữ liệu/nhãn, (4) hai hình EDA quan trọng, (5) tiền xử lý tiếng Việt và TF-IDF, (6) split/CV/chống leakage, (7) mô hình và baseline, (8) bảng kết quả + ma trận, (9) lỗi điển hình, (10) demo, (11) giới hạn/kết luận, (12) đóng góp và nguồn nếu cần. Báo cáo vẫn có đủ 5 hình EDA. Dùng bảng gọn, chữ đọc được; không chụp màn hình code dài thành slide.

| Người | Đoạn trình bày chính | Việc tự luyện trên máy |
|---|---|---|
| Hồ Huy Hoàng | Bài toán, câu hỏi, phạm vi, tiêu chí và kết luận. | Tìm một số trong báo cáo rồi chỉ file/thí nghiệm gốc sinh số đó. |
| Trần Tuấn Anh | Nguồn, nhãn, làm sạch, biểu đồ và khác biệt tiếng Việt. | Mở notebook, tính lại số dòng/thiếu hoặc vẽ lại một hình; giải thích một quy tắc lọc. |
| Nguyễn Hoàng Anh Khoa | Baseline LR, TF-IDF, split/CV/tuning, macro-F1 và lỗi. | Sửa một cấu hình trên train, chạy thử, nêu tác động và vì sao không xem test. |
| Trần Trung Nguyên | Demo, kiểm thử và lỗi thực tế/giới hạn. | Chạy app, thử CSV lỗi, sửa một thông báo và kiểm lại. |

## 3. Câu hỏi cần luyện, ai cũng phải trả lời được

- **Bài toán này là gì?** Phân lớp có giám sát một văn bản; đầu ra là nhãn trên cả review, không tách cảm xúc cho từng sản phẩm/dịch vụ trong câu.
- **Dữ liệu/mẫu/nhãn từ đâu?** Nêu chính xác file, số trước/sau lọc, cách tác giả mô tả nhãn, tỷ lệ thiếu và một quyết định nhóm đã tự kiểm.
- **Vì sao không dùng số sao làm X?** Người dùng có thể không cung cấp sao, sao gần mục tiêu và làm sai phạm vi đánh giá; nhóm nghiên cứu tín hiệu từ chữ.
- **TF-IDF làm gì? Tách từ tiếng Việt khác gì?** Nêu cách trọng số và ví dụ “không hài lòng”; khoảng trắng tách tiếng, không hẳn tách từ ghép. Giải thích giữ dấu và biến thể không dấu.
- **Baseline TF-IDF + Logistic Regression được bao nhiêu, hơn/kém model nào?** Trả lời bằng số đã chạy; tách Dummy khỏi baseline cụ thể của đề và nêu kết quả CV/test đúng chỗ.
- **Chống rò rỉ ra sao?** Lọc trùng trước khi chia, fit TF-IDF trong mỗi fold, không dùng test chọn mô hình, chỉ load pipeline khi demo.
- **Vì sao macro-F1?** Cân hai nhãn; chỉ ra ô ma trận là review tiêu cực bị bỏ sót và nêu thêm recall của lớp đó.
- **Câu nào mô hình hay nhầm và khi nào kết quả không đáng tin?** Dẫn ít nhất một lỗi thật; phân biệt không đọc được mỉa mai, dữ liệu khác miền và nhãn phản ánh không hoàn hảo.
- **Nhóm dùng AI thế nào và từng người tự làm gì?** Dùng nhật ký, commit và ví dụ bản thân thay đổi/kiểm chứng được. Không trình bày kế hoạch dự kiến như việc đã hoàn thành.

Khi duyệt báo cáo, một người dùng bảng 5 câu riêng và 8 câu chung ở [01](01_YEU_CAU_DE_TAI_10.md) để ghi số trang trả lời từng câu. Khi luyện bảo vệ, đổi người hỏi/người trả lời để ai cũng giải thích được toàn bộ bài. Không để một nội dung chỉ có trên slide mà thiếu trong báo cáo.

Buổi luyện cuối: mỗi người trả lời hai câu ngoài phần mình, một người chạy lại từ README, cả nhóm ghi các câu chưa trả lời được rồi sửa slide và báo cáo trước khi khóa bản nộp.
