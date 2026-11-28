# 09 — Checklist hoàn thành và nộp bài

[← Về mục lục](README.md) · [Mẫu điền nhanh →](10_MAU_DIEN_NHANH.md)

Chỉ đánh dấu khi đã có file hoặc một người khác kiểm lại được. Dùng hướng dẫn giảng viên để chốt deadline và nơi nộp.

## A. Đăng ký và dữ liệu — Hoàng, Tuấn Anh

- [ ] Có nhóm 4 người, MSSV/lớp và giảng viên; đã đăng ký Đề tài 10 đúng tuần với nguồn và ít nhất 3 câu hỏi, có xác nhận của giảng viên trước khi triển khai chính thức.
- [ ] Chốt phạm vi Shopee, số lớp và cách dùng Tiki nếu có; ghi kết quả trao đổi hoặc quyết định của nhóm.
- [ ] `DATA_CARD.md` ghi URL, phiên bản/ngày tải, điều kiện sử dụng, số dòng/cột, kiểu, tỷ lệ thiếu và định nghĩa nhãn.
- [ ] Có nhật ký xử lý thiếu, sai kiểu, trùng, ngoại lai; số liệu trước/sau lọc khớp. Mẫu báo cáo đã ẩn thông tin nhận diện nếu có.
- [ ] Split ghi seed, số mẫu/tỷ lệ mỗi lớp; train và test không giao ID/khóa text.
- [ ] Ít nhất 5 biểu đồ có tên, trục/chú giải, số nguồn và nhận định; ghi rõ tập dữ liệu.

## B. Mô hình và kết quả — Khoa, Tuấn Anh

- [ ] Có **baseline TF-IDF + Logistic Regression** đo riêng và Dummy đối chứng; có thêm **hai mô hình** so với baseline trên cùng tập.
- [ ] Pipeline chuẩn hóa/TF-IDF chỉ fit trên train của từng fold; `rating`, `review_id` và nhãn không vào X; lưu phiên bản Python/thư viện.
- [ ] CV và tuning có bảng; quy tắc chọn lưu trước khi chạy test; không dùng test để chọn cấu hình.
- [ ] Giải thích macro-F1 và lý do cần precision/recall theo lớp khi mất cân bằng; có kết quả CV/test và ma trận nhầm lẫn đúng thứ tự.
- [ ] Phân tích lỗi thật, có phủ định/mỉa mai nếu tìm thấy; nói rõ đâu là ví dụ thử riêng; có giới hạn và hướng cải tiến.
- [ ] Khi có demo, `.joblib` chứa cả pipeline và nạp lại được; metadata khớp báo cáo. Tiki nếu có là kết quả riêng, công bố cách gán nhãn và quy mô.

## C. Demo, báo cáo và bảo vệ — Nguyên, Hoàng, cả nhóm

- [ ] Demo đã thử câu hợp lệ/rỗng, CSV hợp lệ/lỗi, ký tự có dấu và CSV tải xuống; có bộ mẫu tự viết, ảnh dự phòng. Nếu không làm app, có phương án trình diễn trực tiếp theo thống nhất với giảng viên.
- [ ] Báo cáo PDF hoặc DOCX đọc được, có phần dữ liệu, 5 hình EDA, phương pháp, số liệu, lỗi, liêm chính và trích nguồn; trả lời đủ 5 câu Đề tài 10 và 8 câu chung. Dùng hai bảng ở [01](01_YEU_CAU_DE_TAI_10.md) để ghi số trang hoặc tên mục chứa từng câu trả lời khi duyệt bản cuối.
- [ ] Slide mở được, số liệu khớp báo cáo, từng người có đoạn trình bày và biết demo/đọc kết quả.
- [ ] `TEAM_LOG.md` ghi việc đã làm thực tế, có review chéo; `AI_USAGE.md` ghi tên công cụ, cách dùng và phần nhóm tự làm/kiểm chứng.
- [ ] Bốn người luyện giải thích và sửa mã, kể cả ở ngoài phần được phân công.

## D. Chạy sạch và đóng gói — một người viết, một người kiểm

1. Clone repo vào **thư mục mới** hoặc giải nén ZIP ở máy thứ hai. Tạo venv mới, cài `requirements.txt`, chạy `pip check`; ghi phiên bản Python và người thử.
2. Đi đúng README: tải/đọc dữ liệu → làm sạch/chia tập → chạy notebook/module train và test → mở demo nếu có. Không mượn cache, thư mục venv cũ hay đường dẫn cá nhân. Ghi thời gian, lỗi nếu có, thông số chính và đối chiếu artifacts công bố. Sửa README nếu phải thao tác ngoài hướng dẫn.
3. Kiểm repo/ZIP có README, requirements, mã/notebook, báo cáo, slide, dữ liệu hoặc link/lệnh tải, pipeline nếu demo, file CSV mẫu và bằng chứng phù hợp. Nếu để pipeline ngoài repo do dung lượng, liên kết phải mở được theo quyền được phép hoặc hướng dẫn tái tạo rõ ràng.
4. Bỏ `.venv`, cache, token, file tạm, dữ liệu thô chưa rõ quyền chia sẻ và dữ liệu riêng tư. Xem tên đồ án, tên nhóm, MSSV và quyền truy cập repo từ tài khoản khác nếu nộp link.
5. Lưu bản cuối theo tên giảng viên yêu cầu; nếu chưa quy định, dùng `DeTai10_PhanTichCamXuc_NhomXX.zip` hoặc link Git kèm commit/tag. Mở PDF/slide và chạy nhanh demo từ **bản sẽ nộp**, không chỉ từ thư mục đang sửa.

**Điều kiện chốt:** một người chưa cài dự án làm theo README chạy được; cả bốn thành viên xác nhận báo cáo, slide, pipeline và số liệu cùng một bản; nhóm lưu xác nhận nộp bài theo kênh giảng viên yêu cầu.
