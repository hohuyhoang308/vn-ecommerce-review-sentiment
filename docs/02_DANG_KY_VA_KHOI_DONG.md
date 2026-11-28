# 02 — Đăng ký đề tài, phạm vi và dựng repo

[← Về mục lục](README.md) · [Tiếp: dữ liệu →](03_DU_LIEU_VA_GAN_NHAN.md)

**Đầu mối:** Hồ Huy Hoàng. **Trạng thái:** đã đối chiếu đề gốc và chốt phạm vi chỉ Shopee Việt Nam; chưa có xác nhận đăng ký hoặc quyền thu thập trực tiếp được ghi trong repo. PDF yêu cầu nêu nguồn và ít nhất ba mục tiêu/câu hỏi trước khi triển khai (tr. 1, mục 2); năm câu hướng dẫn riêng của Đề tài 10 ở tr. 5 vẫn phải trả lời trong báo cáo và vấn đáp.

## Bản nháp để Hoàng duyệt và gửi giảng viên

**Tiêu đề:** Đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm (04224)

> Kính chào Thầy/Cô, em là Hồ Huy Hoàng, lớp CT07PM. Nhóm em gồm Hồ Huy Hoàng, Trần Tuấn Anh, Nguyễn Hoàng Anh Khoa và Trần Trung Nguyên. Nhóm xin đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm.
>
> Nhóm đề xuất phân loại cảm xúc chung của một đánh giá tiếng Việt trên **Shopee Việt Nam** thành tích cực hoặc tiêu cực, chỉ dựa vào nội dung. Nhóm xin thu thập trực tiếp qua kênh được Shopee đồng ý bằng văn bản, sau đó tự gán nhãn theo nội dung và rà thông tin riêng tư. Chưa có bản ghi trực tiếp; điểm sao không dùng để gán nhãn hay làm đầu vào mô hình.
>
> 1. Sau khi làm sạch, tỷ lệ nhãn và độ dài review khác nhau thế nào giữa hai lớp?
> 2. Trên cùng cách chia và cùng độ đo macro-F1, TF-IDF + LinearSVC và TF-IDF + Complement Naive Bayes đạt kết quả ra sao so với baseline TF-IDF + Logistic Regression?
> 3. Mô hình bỏ sót bao nhiêu review tiêu cực? Những lỗi nào liên quan đến câu phủ định, mỉa mai hoặc lẫn nhiều ý?
> 4. Thêm cụm hai tiếng vào TF-IDF có cải thiện macro-F1 so với chỉ dùng từng tiếng không?
>
> Nhóm xin Thầy/Cô xác nhận còn suất Đề tài 10 và thiết kế một sàn Shopee Việt Nam, hai nhãn do nhóm gán cho toàn đánh giá có phù hợp không. Nếu chưa được cấp quyền dữ liệu đúng hạn, nhóm xin báo lại để thống nhất phương án trước khi huấn luyện. Nhờ Thầy/Cô cho nhóm xin mốc nộp, mẫu báo cáo hoặc BM06 (nếu có), yêu cầu demo và hình thức nộp. Em cảm ơn Thầy/Cô.

**Trước khi gửi:** Hoàng kiểm mốc đăng ký và điền MSSV trực tiếp trong kênh riêng nếu cần. Không đưa MSSV, ảnh trao đổi hoặc thông tin liên hệ riêng lên repo. Xem [kế hoạch xin phép thu thập](03_DU_LIEU_VA_GAN_NHAN.md).

## Phạm vi đề xuất và cách kiểm chứng

**Phạm vi nhóm chốt:** chỉ Shopee Việt Nam, hai nhãn cho toàn đánh giá. Hai người đọc độc lập mẫu chung; các trường hợp chưa rõ hoặc khen/chê ngang nhau được đọc lại và có thể loại với lý do ghi trước. Không tự xếp 3 sao vào nhãn trung tính hoặc lấy sao làm nhãn cảm xúc.

| Câu | Bằng chứng cần có để Hoàng tổng hợp |
|---|---|
| 1 — Dữ liệu | Bảng số trước/sau từng bước lọc, phân bố hai nhãn và biểu đồ độ dài tách lớp trên train. Dùng thống kê tệp gốc cho mô tả nguồn, không thay số sau lọc. |
| 2 — So sánh | Bảng CV và test báo riêng Logistic Regression cùng LinearSVC, ComplementNB và Dummy đối chứng. Dùng macro-F1 để hai lớp có trọng số ngang nhau; báo accuracy phụ và độ đo theo lớp. Chốt mô hình bằng CV trên train, không đổi theo điểm test. Không cam kết mô hình phức tạp hơn sẽ thắng. |
| 3 — Đọc lỗi | Ô nhãn thật `negative`, dự đoán `positive` trong ma trận là số phàn nàn bị bỏ sót; đọc kèm recall và tổng số mẫu `negative`. Dùng lỗi thật đã ẩn thông tin; nếu không thấy ca mỉa mai rõ ràng, ghi chưa quan sát thay vì lấy ví dụ tự viết làm lỗi test. |
| 4 — Tiếng Việt | So sánh word 1-gram với word 1–2 gram trong cùng pipeline Logistic Regression, cùng fold, giữ các lựa chọn khác cố định. Giữ dấu và từ phủ định; giải thích mặc định tách theo tiếng hoặc cụm chứ chưa phải tách từ tiếng Việt, và không suy từ điểm tổng rằng mô hình đã hiểu phủ định. |

**Trước xác nhận:** Hoàng duyệt tin nhắn và gửi theo tuần giảng viên quy định; nhóm có thể xin quyền và thử môi trường bằng dữ liệu tự tạo. **Sau xác nhận:** Hoàng ghi lại phạm vi, hạn, đầu ra và phân công theo [08](08_PHAN_CONG_VA_TIEN_DO.md), đợi nguồn được phép cùng nhãn đã rà, rồi mới khóa split, chạy EDA/thí nghiệm chính thức và lấy số cho [báo cáo](07_BAO_CAO_SLIDE_VA_BAO_VE.md). Không ghi đăng ký thành công thay cho phản hồi thực tế.

Xem [khai báo hỗ trợ AI](AI_USAGE.md) và phần Hoàng cần tự kiểm trước khi gửi.

## Tạo repo và môi trường

Dùng repo `vn-ecommerce-review-sentiment` của nhóm. Mã và hướng dẫn đã có trong repo; tệp dữ liệu, artifacts và kết quả thật được tạo ở lần chạy của nhóm sau xác nhận. Đưa bốn thành viên vào repo, có nhánh `main`, mỗi người làm nhánh riêng; trước khi gộp có một thành viên khác đọc thử, chạy lại được càng tốt. Ghi phiên bản Python chung sau khi cả nhóm cài được (đề xuất 3.11 hoặc 3.12 nếu máy có sẵn; dùng bản khác nếu thư viện tương thích).

```text
vn-ecommerce-review-sentiment/
  README.md                         # Cài đặt, dữ liệu, train, demo và tái lập
  requirements.txt                  # Phiên bản đã dùng, có thể cài trên máy khác
  .gitignore                        # .venv, cache, dữ liệu thô nếu không chia sẻ được
  app.py                            # Demo Streamlit
  data/
    raw/                            # Dữ liệu gốc hoặc lệnh tải trong README
    processed/                      # Bản đã lọc và chia train/test, có manifest
    samples/reviews_sample.csv      # Tự viết, dùng cho demo
  src/{prepare_data,eda,train,evaluate,predict}.py
  scripts/{validate_dataset,smoke_test}.py
  artifacts/                        # Kết quả local: pipeline, metadata, bảng/ảnh
  reports/                          # Bản nháp báo cáo và slide chỉnh sửa được
  tests/                            # Các ca quan trọng nếu viết test tự động
  docs/
    README.md                       # Mục lục bộ hướng dẫn
    01_*.md … 10_*.md               # Các tài liệu triển khai đã có
    {DATA_CARD,TEAM_LOG,AI_USAGE}.md # Nhóm bổ sung sau khi làm
```

Cài nhanh trên Windows PowerShell từ repo mới (không cần đổi execution policy):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Khi môi trường đã chạy ổn, ghi lại `python --version`, thử `pip install -r requirements.txt` trên máy thứ hai và so khớp các phiên bản trong metadata lần chạy. Trước khi merge code, cập nhật README nếu đổi tên cột, đường dẫn hoặc cách chạy. Đặt hai quy ước chung ngay đầu: ID là `review_id`, thứ tự nhãn trong mọi bảng là `negative`, `positive`.
