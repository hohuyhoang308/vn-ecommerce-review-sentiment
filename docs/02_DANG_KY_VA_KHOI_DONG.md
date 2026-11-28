# 02 — Đăng ký đề tài, phạm vi và dựng repo

[← Về mục lục](README.md) · [Tiếp: dữ liệu →](03_DU_LIEU_VA_GAN_NHAN.md)

## Đề cương có thể dùng để đăng ký

| Mục | Nội dung dự kiến |
|---|---|
| Tên | Đề tài 10 — Phân tích cảm xúc bình luận, đánh giá sản phẩm. |
| Thành viên | Hồ Huy Hoàng, Trần Tuấn Anh, Nguyễn Hoàng Anh Khoa, Trần Trung Nguyên. Bổ sung MSSV, lớp, giảng viên theo mẫu. |
| Bài toán | Cho một đánh giá sản phẩm tiếng Việt trên sàn TMĐT, dự đoán **một nhãn chung**: `negative` (tiêu cực) hoặc `positive` (tích cực). Làm đầy đủ trên Shopee Việt Nam trước, thử Tiki nếu nhóm chốt phạm vi nhiều sàn. |
| Đầu vào/đầu ra | Văn bản `text` → nhãn cảm xúc dự đoán. Dùng `label` có sẵn làm nhãn tham chiếu; số sao dùng kiểm tra và mô tả dữ liệu. Người dùng demo không cần nhập sao. |
| Nguồn | [Shopee Vietnamese Product Reviews Sentiment trên Kaggle](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment), file gốc `shopee_reviews_dataset.jsonl`; nếu cần sàn thứ hai, khảo sát review sách Tiki theo [03](03_DU_LIEU_VA_GAN_NHAN.md). |
| Phương pháp | Baseline theo đề: TF-IDF + Logistic Regression; dùng thêm Dummy đoán lớp phổ biến. Hai mô hình so sánh: TF-IDF + Linear SVM (`LinearSVC`) và TF-IDF + Complement Naive Bayes (`ComplementNB`). So sánh trên cùng split bằng macro-F1 và các độ đo theo lớp. |
| Sản phẩm | Bộ mã/notebook chạy lại được, kết quả thí nghiệm, demo Streamlit nhập một câu và CSV, báo cáo, slide, hướng dẫn chạy và nhật ký. |
| Tiêu chí thành công do nhóm đề xuất | Đo hai mô hình và hai baseline trên cùng cách chia. Kỳ vọng mô hình chọn vượt Dummy theo macro-F1 CV; đo và báo cáo mức hơn/kém Logistic Regression trên test đã khóa. Nếu không cải thiện, kiểm dữ liệu/phương pháp và giải thích kết quả thực tế. |

**Câu hỏi nghiên cứu** (đăng ký ít nhất ba; nên dùng bốn câu sau):

1. Sau làm sạch, hai nhãn phân bố thế nào và bình luận khác nhau ra sao về độ dài? Trả lời bằng bảng số dòng, tỷ lệ và biểu đồ.
2. Linear SVM và Complement Naive Bayes với TF-IDF chênh bao nhiêu macro-F1 so với hai mốc Dummy và Logistic Regression? Trả lời bằng bảng CV và phép đo test đã định trước.
3. Bao nhiêu review tiêu cực bị đoán thành tích cực? Mô hình hay sai ở các kiểu câu nào? Trả lời bằng ma trận nhầm lẫn và bình luận thực tế đã ẩn thông tin riêng tư.
4. TF-IDF có thêm cụm hai từ (`word 1–2 gram`) có giúp phát hiện cụm như “không tốt” tốt hơn chỉ một từ không? So sánh có kiểm soát trên train CV, cùng mô hình và fold; lưu cả khi không cải thiện.

**Nội dung hỏi giảng viên:** Xác nhận có chấp nhận hai nhãn có sẵn của bộ Shopee không; đề có bắt buộc thêm trung tính, nhiều sàn hoặc cảm xúc theo khía cạnh (sản phẩm, giao hàng...) không; có nguồn/ngôn ngữ bắt buộc không; xin mẫu báo cáo/BM06 nếu có, deadline và yêu cầu demo/nộp bài. Xác nhận nhóm được nhận Đề tài 10 theo danh sách đăng ký; PDF gợi ý mỗi đề tài không quá 1–2 nhóm. Trong lúc đợi, tạo repo và kiểm thử khả năng đọc nguồn để chuẩn bị đăng ký; chỉ triển khai chính thức sau khi giảng viên xác nhận đề tài và phạm vi. Nếu yêu cầu ba nhãn, nhiều sàn, nhãn gán tay hoặc theo khía cạnh, chốt lại phạm vi và nguồn **trước khi khóa tập chia và huấn luyện chính thức**.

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
