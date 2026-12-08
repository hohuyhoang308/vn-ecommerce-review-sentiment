# 01 — Yêu cầu chính thức của Đề tài 10

[← Về mục lục](README.md) · [Tiếp: dữ liệu và gán nhãn →](03_DU_LIEU_VA_GAN_NHAN.md)

**Nguồn chính:** `Huong_Dan_Do_An_CuoiKy.pdf` (bản local), học phần Lập trình cho Trí tuệ nhân tạo và Khoa học dữ liệu (04224). Phần A và câu hỏi chung ở trang 1–3; câu hỏi Đề tài 10 ở trang 5. Lịch chính thức và thang điểm chi tiết BM06 theo giảng viên.

Hai bảng dưới đây là bản đồ nội dung, không xác nhận báo cáo đã có kết quả. Theo dõi đầu ra còn thiếu ở [checklist](09_CHECKLIST_NOP_BAI.md).

## 1. Năm câu hỏi Đề tài 10 phải trả lời trong báo cáo và khi vấn đáp

| Câu hỏi trong hướng dẫn (trang 5) | Nhóm trả lời bằng gì? | Đầu mối |
|---|---|---|
| Dữ liệu bình luận/đánh giá lấy từ đâu; nhãn cảm xúc có sẵn hay nhóm tự gán? | Data card: nguồn Shopee Việt Nam, tên tệp gốc, số dòng, định nghĩa hai nhãn, nhãn do Kaggle cung cấp cho v1; chỉ ghi quy trình tự gán và đồng thuận khi có lô tự thu. | Tuấn Anh |
| Văn bản được biểu diễn bằng gì? Baseline TF-IDF + Logistic Regression cho kết quả ra sao? | Giải thích TF-IDF, lưu kết quả riêng của pipeline Logistic Regression trên CV và test. Đo thêm Dummy để thấy mức tối thiểu, rồi đối chiếu LinearSVC và ComplementNB. | Khoa |
| Nếu dùng tiếng Việt, tách từ và xử lý dấu có gì khác? | Ví dụ “không hài lòng”, “chất lượng”, “khong tot”; giải thích giữ dấu, khoảng trắng giữa các tiếng, word 1–2 gram và/hoặc char n-gram. Ghi rõ có dùng bộ tách từ tiếng Việt hay chưa. | Tuấn Anh + Khoa |
| Những mẫu nào mô hình hay nhầm (câu mỉa mai, câu phủ định)? | Confusion matrix và bảng lỗi thật đã ẩn thông tin riêng tư, có dự đoán và giải thích dự kiến. Nếu tập test không có mỉa mai rõ ràng, dùng ví dụ thử riêng và ghi là ngoài tập test. | Khoa + Nguyên |
| Nếu các lớp cảm xúc mất cân bằng thì dùng độ đo nào? | Tỷ lệ từng lớp; macro-F1, precision/recall/F1 theo lớp, support và accuracy phụ. Giải thích vì sao accuracy cao chưa chắc tìm được lớp yếu. | Khoa + Hoàng |

## 2. Tám câu hỏi chung phải trả lời ngoài năm câu của Đề tài 10

| Câu hỏi chung (trang 3) | Chỗ trả lời trong bài | Bằng chứng cần điền |
|---|---|---|
| 1. Đây là bài toán gì và biến mục tiêu là gì? | Giới thiệu | Phân loại văn bản có giám sát; đầu vào là nội dung đánh giá, mục tiêu là nhãn `negative`/`positive`. |
| 2. Tiêu chí thành công và baseline là gì? | Giới thiệu và Phương pháp | Macro-F1 để so sánh trên cùng tập; giải thích hai mốc Dummy và TF-IDF + Logistic Regression. |
| 3. Dữ liệu từ đâu, có hợp pháp/kiểm được không, bao nhiêu mẫu/đặc trưng, thiếu bao nhiêu? | Dữ liệu | URL, tệp/phiên bản, quyền sử dụng, số dòng/cột, kiểu và tỷ lệ thiếu; phân biệt một cột văn bản đầu vào với số chiều TF-IDF sau khi fit. |
| 4. Gặp vấn đề làm sạch gì và xử lý thế nào? | Dữ liệu và làm sạch | Bảng thiếu, sai kiểu, trùng, ngoại lai; số trước/sau và lý do từng bước. Nếu loại lỗi không xảy ra, ghi đã kiểm và kết quả bằng 0. |
| 5. Phòng tránh rò rỉ thế nào? | Phương pháp | Kiểm không giao ID/nội dung giữa tập, không dùng `rating` làm X, fit TF-IDF trong từng fold train, không tuning trên test. |
| 6. Chọn độ đo nào, vì sao? | Phương pháp và Kết quả | Tỷ lệ lớp, macro-F1 và precision/recall theo lớp; giải thích chi phí bỏ sót phàn nàn và gắn cờ nhầm. |
| 7. So với baseline hơn ở đâu, mẫu sai điển hình là gì? | Kết quả và Phân tích lỗi | Mức hơn/kém thực tế theo cùng độ đo; ma trận và ví dụ sai có nhãn thật/nhãn dự đoán. |
| 8. Giới hạn và cải tiến? | Phân tích lỗi và Kết luận | Chất lượng nhãn, phạm vi Shopee, câu trộn cảm xúc/mỉa mai, thử mở rộng và cách kiểm lại. |

Dùng hai bảng trên làm danh sách 13 mục khi duyệt báo cáo. Mỗi câu cần có chỗ trả lời, số liệu hoặc ví dụ phù hợp, và mỗi thành viên phải tự giải thích được khi vấn đáp. [07](07_BAO_CAO_SLIDE_VA_BAO_VE.md) có kịch bản luyện.

## 3. Đối chiếu đủ 10 bước và sản phẩm nộp

| Vị trí trong PDF | Việc phải chuẩn bị | Bằng chứng nhóm dự kiến tạo |
|---|---|---|
| Tr. 1, mục 1–2 — Mục tiêu và đăng ký | Vận dụng quy trình học phần từ dữ liệu đến trình bày (CLO1–CLO5). Chọn một đề tài, nhóm 3–5 người, nêu nguồn và ít nhất 3 mục tiêu/câu hỏi để giảng viên xác nhận trước khi triển khai. PDF gợi ý mỗi đề tài không quá 1–2 nhóm theo sắp xếp của giảng viên. | Nhóm 4 người, phạm vi ở mục 4 bên dưới; xác nhận học phần và phân công theo [checklist](09_CHECKLIST_NOP_BAI.md). |
| Tr. 1, bước 1 — Xác định bài toán | Nêu loại bài toán, nhãn, tiêu chí thành công và baseline. | Phạm vi ở mục 4 bên dưới và phần Giới thiệu của báo cáo. |
| Tr. 1, bước 2 — Thu thập, tìm hiểu | Nguồn hợp pháp và kiểm chứng được; số dòng/cột, kiểu và tỷ lệ thiếu theo cột. | Data Card và bảng thống kê gốc trong [03](03_DU_LIEU_VA_GAN_NHAN.md). |
| Tr. 1, bước 3 — Làm sạch | Kiểm tra thiếu, sai kiểu, trùng, ngoại lai; ghi từng quyết định và lý do. | `cleaning_log.csv` và tổng số dòng trước/sau, theo [03](03_DU_LIEU_VA_GAN_NHAN.md). |
| Tr. 1, bước 4 — EDA | Ít nhất **5 biểu đồ** đủ nhãn, mỗi hình có nhận định. | Notebook, hình và dữ liệu nguồn theo [04](04_EDA_VA_TIEN_XU_LY.md). |
| Tr. 1, bước 5; tr. 2, mục 5 — Đặc trưng | Đặt tiền xử lý trong pipeline; chỉ fit train, chỉ transform ở các tập ngoài train. | Pipeline chuẩn hóa và TF-IDF; kiểm chống rò rỉ theo [04](04_EDA_VA_TIEN_XU_LY.md). |
| Tr. 1, bước 6; tr. 5, đề 10 — Huấn luyện | Chia train/test đúng; ít nhất **2 mô hình so với baseline**. Trả lời kết quả riêng của TF-IDF + Logistic Regression. | Split manifest, B0/B1/M1/M2 và bảng kết quả theo [05](05_HUAN_LUYEN_VA_DANH_GIA.md). |
| Tr. 1, bước 7; tr. 2, mục 5 — Đánh giá | Giải thích độ đo phù hợp, có ma trận nhầm lẫn, CV và tuning trong pipeline. Cố định seed, ghi phiên bản. | Bảng CV/test, cấu hình đã chọn, phiên bản và confusion matrix theo [05](05_HUAN_LUYEN_VA_DANH_GIA.md). |
| Tr. 1, bước 8 — Phân tích lỗi | Xem mẫu sai, hạn chế và hướng cải tiến. | `error_analysis.md` có ví dụ thật, nhóm lỗi và đề xuất. |
| Tr. 1, bước 9; tr. 2, mục 4, 8 — Demo | Xây Streamlit/FastAPI là tùy chọn; nếu có, lưu cả pipeline bằng joblib. Mục chấm trình bày có demo trực tiếp; khuyến nghị chuẩn bị demo local. Link công khai được khuyến khích. | [06](06_DEMO_WEB_VA_KIEM_THU.md), app, model, CSV mẫu, kiểm trên máy khác. |
| Tr. 2, bước 10; mục 7–9 — Viết và bảo vệ | Viết báo cáo, chuẩn bị trình bày, demo, vấn đáp; từng người bảo vệ phần đóng góp và hiểu toàn bài. Mốc cụ thể theo lịch giảng viên. | [07](07_BAO_CAO_SLIDE_VA_BAO_VE.md), báo cáo, slide, [phân công và bàn giao](09_CHECKLIST_NOP_BAI.md#phân-công-và-bàn-giao). |
| Tr. 2, mục 4 — Gói nộp | Báo cáo PDF **hoặc** DOCX, slide; notebook **hoặc** module chạy từ đầu đến cuối, `requirements.txt`, `README.md`, dữ liệu **hoặc** link; nộp Git **hoặc** ZIP và chạy trên môi trường sạch. Mô hình đã lưu nếu có demo. | [09](09_CHECKLIST_NOP_BAI.md) và nhật ký chạy sạch. |
| Tr. 2, mục 6 — Liêm chính | Ghi công cụ AI và cách dùng; không nộp bài có mã nguồn hoặc phân tích do AI làm toàn bộ; từng người giải thích và sửa mã. Dữ liệu hợp pháp, tôn trọng quyền riêng tư, ghi nguồn. | `docs/AI_USAGE.md`, `docs/TEAM_LOG.md`, trích nguồn, review và luyện sửa mã. |

**Điểm theo PDF:** Câu 1 (4 điểm): dữ liệu, làm sạch, EDA, đặc trưng và tái lập. Câu 2 (4 điểm): mô hình, độ đo, tuning, phân tích lỗi. Câu 3 (2 điểm): trình bày, demo, vấn đáp. Việc chọn và giải thích độ đo được chấm ngang phần viết mã; hãy dành thời gian luyện cách đọc số và nói ý nghĩa nghiệp vụ.

## 4. Các lựa chọn do nhóm đề xuất

- **Phạm vi:** Shopee Việt Nam, hai nhãn `negative`/`positive`. Không mở rộng sang nền tảng khác; bộ Kaggle v1 làm nguồn hiện tại; dữ liệu nhóm tự thu được phép có thể bổ sung ở phiên bản sau. PDF ở phần Đề tài 10 không ấn định nền tảng, số nhãn, số trang hay bắt buộc mạng nơ-ron.
- **Cách đo:** macro-F1, split 80/20, seed 42, 5-fold trên train. Đây là phương án kỹ thuật có thể thay trước khi bắt đầu thí nghiệm nếu có lý do rõ.
- **Triển khai:** chạy React + FastAPI cục bộ, nhập một câu hoặc xử lý CSV. Không cần tài khoản, cơ sở dữ liệu hay thuê hosting để bảo vệ.
- **Ưu tiên khi thiếu thời gian:** làm đúng dữ liệu, Logistic Regression, hai mô hình so sánh và phân tích lỗi; cắt tính năng mở rộng. Chốt deadline, mẫu và đầu ra nộp với giảng viên.
