# 02 — Đăng ký đề tài, phạm vi và dựng repo

[← Về mục lục](README.md) · [Tiếp: dữ liệu →](03_DU_LIEU_VA_GAN_NHAN.md)

**Đầu mối:** Hồ Huy Hoàng. **Trạng thái:** đã đối chiếu đề gốc và đọc được nguồn Shopee v1; chưa có xác nhận đăng ký được ghi trong repo. PDF yêu cầu nêu nguồn và ít nhất ba mục tiêu/câu hỏi trước khi triển khai (tr. 1, mục 2); năm câu hướng dẫn riêng của Đề tài 10 ở tr. 5 vẫn phải trả lời trong báo cáo và vấn đáp.

## Bản nháp để Hoàng duyệt và gửi giảng viên

**Tiêu đề:** Đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm (04224)

> Kính chào Thầy/Cô, em là Hồ Huy Hoàng, lớp CT07PM. Nhóm em gồm Hồ Huy Hoàng, Trần Tuấn Anh, Nguyễn Hoàng Anh Khoa và Trần Trung Nguyên. Nhóm xin đăng ký Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm.
>
> Nhóm đề xuất phân loại cảm xúc chung của một review tiếng Việt trên Shopee thành tích cực hoặc tiêu cực, chỉ dựa trên nội dung review. Nguồn dự kiến là [Shopee Vietnamese Product Reviews Sentiment – Kaggle](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment). Nhóm đã kiểm tra khả năng đọc tệp gốc: 9.599 review, gồm 5.965 nhãn tiêu cực và 3.634 nhãn tích cực do bộ dữ liệu cung cấp. Nhóm không lấy điểm sao làm đầu vào hay dùng điểm sao để gán lại nhãn.
>
> 1. Sau khi làm sạch, tỷ lệ nhãn và độ dài review khác nhau thế nào giữa hai lớp?
> 2. Trên cùng cách chia và cùng độ đo macro-F1, TF-IDF + LinearSVC và TF-IDF + Complement Naive Bayes đạt kết quả ra sao so với baseline TF-IDF + Logistic Regression?
> 3. Mô hình bỏ sót bao nhiêu review tiêu cực? Những lỗi nào liên quan đến câu phủ định, mỉa mai hoặc lẫn nhiều ý?
> 4. Thêm cụm hai tiếng vào TF-IDF có cải thiện macro-F1 so với chỉ dùng từng tiếng không?
>
> Nhóm xin Thầy/Cô xác nhận còn suất đăng ký Đề tài 10 không và phạm vi một sàn, hai nhãn có sẵn, một nhãn chung cho mỗi review có phù hợp không. Nếu học phần yêu cầu nhãn trung tính, tự gán nhãn, nhiều sàn hoặc phân tích theo khía cạnh, nhóm xin biết trước để điều chỉnh. Nhờ Thầy/Cô cho nhóm xin mốc nộp, mẫu báo cáo hoặc BM06 (nếu có), yêu cầu demo và hình thức nộp. Em cảm ơn Thầy/Cô.

Hoàng bổ sung MSSV trực tiếp trong kênh đăng ký nếu được yêu cầu; không đưa MSSV, ảnh trao đổi hay thông tin liên hệ riêng vào repo công khai. Số liệu trong tin nhắn là [kiểm tra tệp gốc](03_DU_LIEU_VA_GAN_NHAN.md#kết-quả-kiểm-tra-tệp-gốc), không phải số sau làm sạch.

## Phạm vi đề xuất và cách kiểm chứng

**Khuyến nghị:** Một sàn, hai nhãn, phân loại toàn review. Shopee v1 đã đọc được và có nhãn tham chiếu sẵn; giữ bài toán này để đủ thời gian đo baseline và đọc lỗi. Một review có thể vừa khen vừa chê; hai nhãn không đồng nghĩa mọi review đều rõ ràng. Chưa có bằng chứng để gọi nhãn nguồn là nhãn gán tay. Không tự xếp review 3 sao vào lớp trung tính. Nếu được yêu cầu thêm sàn, ưu tiên đánh giá riêng trên Tiki sau khi chốt mô hình Shopee; nếu bắt buộc ba nhãn hoặc nhãn theo khía cạnh, chốt lại nguồn và quy tắc nhãn trước khi chia tập.

| Câu | Bằng chứng cần có để Hoàng tổng hợp |
|---|---|
| 1 — Dữ liệu | Bảng số trước/sau từng bước lọc, phân bố hai nhãn và biểu đồ độ dài tách lớp trên train. Dùng thống kê tệp gốc cho mô tả nguồn, không thay số sau lọc. |
| 2 — So sánh | Bảng CV và test báo riêng Logistic Regression cùng LinearSVC, ComplementNB và Dummy đối chứng. Dùng macro-F1 để hai lớp có trọng số ngang nhau; báo accuracy phụ và độ đo theo lớp. Chốt mô hình bằng CV trên train, không đổi theo điểm test. Không cam kết mô hình phức tạp hơn sẽ thắng. |
| 3 — Đọc lỗi | Ô nhãn thật `negative`, dự đoán `positive` trong ma trận là số phàn nàn bị bỏ sót; đọc kèm recall và tổng số mẫu `negative`. Dùng lỗi thật đã ẩn thông tin; nếu không thấy ca mỉa mai rõ ràng, ghi chưa quan sát thay vì lấy ví dụ tự viết làm lỗi test. |
| 4 — Tiếng Việt | So sánh word 1-gram với word 1–2 gram trong cùng pipeline Logistic Regression, cùng fold, giữ các lựa chọn khác cố định. Giữ dấu và từ phủ định; giải thích mặc định tách theo tiếng hoặc cụm chứ chưa phải tách từ tiếng Việt, và không suy từ điểm tổng rằng mô hình đã hiểu phủ định. |

**Trước xác nhận:** Hoàng duyệt tin nhắn và gửi theo tuần giảng viên quy định; nhóm có thể kiểm tra nguồn hoặc thử môi trường bằng dữ liệu tự tạo. **Sau xác nhận:** Hoàng ghi lại phạm vi, hạn, đầu ra và phân công theo [08](08_PHAN_CONG_VA_TIEN_DO.md), rồi mới khóa split, chạy EDA/thí nghiệm chính thức và lấy số cho [báo cáo](07_BAO_CAO_SLIDE_VA_BAO_VE.md). Không ghi đăng ký thành công thay cho phản hồi thực tế.

**Khai báo hỗ trợ AI ở mốc này:** Codex hỗ trợ đối chiếu PDF, kiểm tra số tổng hợp trong ZIP và soạn bản nháp đề cương. Hoàng cần rà lại đề gốc, tự đối chiếu số liệu nguồn và duyệt nội dung trước khi gửi; chưa ghi nhận đã có người kiểm chéo.

## Tạo repo và môi trường

Dùng repo `vn-ecommerce-review-sentiment` của nhóm. README gốc và bộ hướng dẫn trong `docs/` đã có; các tệp mã nguồn và kết quả bên dưới là **đầu ra cần tạo khi triển khai**. Đưa bốn thành viên vào repo, có nhánh `main`, mỗi người làm nhánh riêng; trước khi gộp có một thành viên khác đọc thử, chạy lại được càng tốt. Ghi phiên bản Python chung sau khi cả nhóm cài được (đề xuất 3.11 hoặc 3.12 nếu máy có sẵn; dùng bản khác nếu thư viện tương thích).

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
  notebooks/01_eda.ipynb
  src/{prepare_data,train,evaluate,predict}.py
  artifacts/                        # Pipeline, metadata, bảng/ảnh đánh giá
  reports/                          # Báo cáo, slide, bằng chứng phù hợp quyền sử dụng
  tests/                            # Các ca quan trọng nếu viết test tự động
  docs/
    README.md                       # Mục lục bộ hướng dẫn
    01_*.md … 10_*.md               # Các tài liệu triển khai đã có
    {DATA_CARD,TEAM_LOG,AI_USAGE}.md # Nhóm bổ sung sau khi làm
```

Cài nhanh trên Windows PowerShell từ repo mới (không cần đổi execution policy):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas pyarrow scikit-learn matplotlib seaborn streamlit joblib jupyter
.\.venv\Scripts\python.exe -m pip check
```

Khi môi trường đã chạy ổn, ghi lại `python --version`, lưu phiên bản đã dùng trong `requirements.txt` và thử `pip install -r requirements.txt` trên máy thứ hai. Trước khi merge code, cập nhật README nếu đổi tên cột, đường dẫn hoặc cách chạy. Đặt hai quy ước chung ngay đầu: ID là `review_id`, thứ tự nhãn trong mọi bảng là `negative`, `positive`.
