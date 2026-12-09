# 03 — Thu thập, gán nhãn và chia tập dữ liệu Shopee Việt Nam

[← Về mục lục](README.md) · [Tiếp: EDA →](04_EDA_VA_TIEN_XU_LY.md)

**Phạm vi:** đánh giá tiếng Việt trên Shopee Việt Nam, không giới hạn trước ngành hàng, nhưng corpus không đại diện mặc nhiên cho toàn sàn. **Corpus hiện tại:** 14.968 review công khai từ ba nguồn, gồm 9.599 review có nhãn gốc dùng cho v1, 2.308 review bổ sung từ Kaggle và 3.061 review bổ sung từ GitHub có nhãn quy đổi từ sao. Nhóm chưa có review tự thu. Dùng một corpus chính, giữ nguồn mỗi dòng và chỉ bổ sung mẫu tự thu đã gán nhãn khi có kênh được phép. Xem [Data Card](DATA_CARD.md).

## 1. Bộ chính v1 và kênh bổ sung

### Kết quả kiểm tra tệp gốc Kaggle

Bộ chính v1 dùng [Shopee Vietnamese Product Reviews Sentiment v1](https://www.kaggle.com/datasets/dduongdev/shopee-vietnamese-product-reviews-sentiment) do Duong Nguyen (`dduongdev`) công bố trên Kaggle. Tệp `shopee_reviews_dataset.jsonl` có **9.599** dòng, gồm **5.965** `negative` và **3.634** `positive`; giữ nhãn do nguồn cung cấp, không gọi là nhóm tự gán. SHA-256 của JSONL gốc: `9e9c1c19b68c9d758ad5b006ae65777f97fce0f6b8ed8bbd75fe368321c11270`.

Khi clone, dùng ngay [`data/raw/shopee_training.jsonl`](../data/raw/shopee_training.jsonl) theo [README](../README.md#mở-app-và-tái-tạo-bộ-chính-v1). Mỗi dòng v1 mang nguồn `kaggle_dduongdev_v1` và ID có tiền tố `kaggle:`. Chỉ khi cần khởi tạo lại từ nguồn mới tải ZIP Kaggle, giải nén `shopee_reviews_dataset.jsonl` (không dùng bản tăng cường) vào `data/raw/shopee_public_reference/v1/`, rồi chạy `python -m reviewscope.dataset.build_dataset --public` để kiểm hash và tạo corpus còn thiếu. Lệnh không ghi đè corpus có sẵn. ZIP và JSONL nguồn giữ ngoài Git.

### Kênh bổ sung review tự thu

- [Điều khoản Dịch vụ Shopee, mục 3.1](https://help.shopee.vn/portal/4/article/77243) yêu cầu đồng ý trước bằng văn bản để thu thập hoặc sao chép nội dung, tự động hay thủ công. `robots.txt`, sitemap hoặc trang mở được không thay thế sự đồng ý này. Chỉ chạy thu thập theo kênh và giới hạn đã được cấp; không dùng API nội bộ hoặc vượt chặn.
- Hỏi Shopee về **kênh được phép** (tệp xuất hoặc tích hợp chính thức) và phạm vi shop/sản phẩm/thời gian được cấp. Nếu dùng [Shopee Open Platform](https://open.shopee.com/), phải xác nhận tính sẵn có tại Việt Nam, quyền lấy đánh giá và điều kiện dùng cho nghiên cứu; việc một shop đồng ý không thay cho quyền cần có từ Shopee. Không cam kết có endpoint hay quyền truy cập nếu chưa xác nhận.
- Lưu văn bản cho phép và thông tin nguồn nội bộ. Xác nhận riêng quyền lưu, dùng để huấn luyện, trích ngắn và chia sẻ; không đưa bản ghi, ID nguồn, thông tin tài khoản hay bí mật API lên Git. Chỉ công bố số liệu tổng hợp nếu quyền cho phép.

**Mẫu liên hệ nếu cần xác nhận kênh/phạm vi** (mẫu tham khảo, không phải bằng chứng đã gửi): “Nhóm em thực hiện đồ án phân loại cảm xúc đánh giá sản phẩm tiếng Việt trên Shopee Việt Nam. Nhóm xin Shopee hướng dẫn và đồng ý bằng văn bản cho việc nhận nội dung đánh giá và điểm sao qua kênh được hỗ trợ, chỉ trong phạm vi sản phẩm/shop và thời gian Shopee cho phép. Nhóm không cần tên tài khoản, ảnh, thông tin đơn hàng hay thông tin liên hệ; dữ liệu được dùng nội bộ và chỉ công bố kết quả tổng hợp nếu được phép. Xin Shopee cho biết kênh lấy dữ liệu, giới hạn và điều kiện sử dụng.”

**Thử truy cập ngày 28/11/2026:** gửi một yêu cầu tới một trang sản phẩm từ sitemap công khai. Trang trả HTTP 200, không cung cấp văn bản review trong HTML và có dấu hiệu CAPTCHA. Dừng sau lần thử, không gọi API nội bộ; thu được **0 review**. Một lần thử không đại diện cho mọi sản phẩm. Sitemap liệt kê URL, không phải nguồn tập review hay bảo đảm bao phủ toàn sàn.

## 2. Lấy mẫu và gán nhãn khi có quyền

1. Chốt ngành hàng, khoảng thời gian, danh sách sản phẩm đủ điều kiện và cách chọn mẫu trước khi lấy. Chọn nhiều sản phẩm trong phạm vi được phép; đừng chỉ lấy review nổi bật hoặc ưu tiên hai cực sao. Ghi số mẫu trước/sau lọc, mức thiếu, tiêu chí văn bản tiếng Việt và giới hạn đại diện.
2. Giữ nội dung đã rà và ẩn thông tin nhận diện, một ID nội bộ ổn định để nhận ra bản ghi trùng, và điểm sao nếu có. Không giữ tên, ảnh, đường dẫn hồ sơ, điện thoại, địa chỉ hay mã đơn. Trường ngành hàng hoặc thời gian thô chỉ giữ nội bộ nếu thực sự cần và được phép.
3. Lưu tệp `data/raw/shopee_authorized_unlabeled.jsonl` dạng JSONL UTF-8, mỗi dòng có `id` (chuỗi ID nội bộ), `review` (nội dung đã rà) và `rating` (số nguyên 1–5 hoặc `null`). Chạy `python -m reviewscope.dataset.label_reviews export` để tạo hai phiếu CSV trong `data/raw/annotation/`. Hai người gán độc lập trên cùng tập; phiếu không hiển thị sao. Gán `positive` nếu nội dung nhìn chung hài lòng, `negative` nếu nhìn chung không hài lòng, `neutral` nếu trung tính rõ, hoặc `unclear` nếu mơ hồ/khen chê ngang nhau.
4. Chạy `python -m reviewscope.dataset.label_reviews combine`. Nếu tạo `adjudication.csv`, người thứ ba phân xử rồi chạy lại. Các dòng còn `neutral` hoặc `unclear` không vào bài toán hai lớp. Không sửa nhãn vì mô hình đoán khác. Kết quả gồm `data/raw/shopee_authorized_labeled.jsonl` (thêm `label`) và `data/raw/annotation_summary.json` (mức đồng thuận, Cohen's kappa, số bỏ và hash). Ghi quy trình và số liệu tổng hợp vào Data Card; không đưa phiếu có review thật lên Git.

Nếu kênh được phép xuất CSV, có thể chuẩn hóa thành CSV UTF-8/BOM có cột `id,review,rating` (bỏ trống sao nếu thiếu), rồi truyền `--input data/raw/shopee_authorized_unlabeled.csv` **trước** `export` và `combine`. Các lệnh chỉ xử lý tệp cục bộ, không lấy dữ liệu trên mạng.

5. Khi đã kiểm lô, lưu tệp nhãn và `annotation_summary.json` cạnh nhau; chạy `python -m reviewscope.dataset.build_dataset --collected data/raw/batch-01/shopee_authorized_labeled.jsonl --append`. Lệnh đối chiếu hash và số nhãn, từ chối ID đã nhập và thêm dòng vào **cùng corpus chính**, với `source=shopee_vn_collected` và tiền tố `collected:`. Giữ ID nội bộ ổn định qua các lô. Sau mỗi lần bổ sung, dùng thư mục split/artifacts mới theo [README](../README.md#bổ-sung-review-tự-thu-vào-cùng-bộ-dữ-liệu); không thay số hoặc hiện vật của v1.

## 3. Chuẩn hóa và làm sạch theo thứ tự

Schema đầu ra: `review_id` (đổi tên từ `id`, giữ string), `text` (từ `review`), `label`, `source` (`kaggle_dduongdev_v1`, `kaggle_khuongxuandinh_v1`, `github_nhtlongcs_v1` hoặc `shopee_vn_collected` cho dữ liệu tự thu sau này), `rating` (chỉ dùng EDA; có thể rỗng). **X chỉ gồm `text`**, y = `label`. Không để ID, tên sàn, rating hoặc đường dẫn lọt vào X. Không đổi Shopee 3 sao thành `neutral`; bộ này chỉ có nhãn dương/âm.

| Kiểm tra | Cách xử lý và ghi lại |
|---|---|
| Thiếu, sai kiểu, rỗng | Kiểm giá trị thiếu và kiểu trước khi chuẩn hóa; không biến giá trị thiếu thành chuỗi. Kiểm nội dung, ID và nhãn theo quy tắc đã chốt. Không bỏ chỉ vì thiếu sao nếu text và nhãn vẫn hợp lệ. |
| Nhãn | Chuẩn hóa khoảng trắng và chữ thường, xác nhận chỉ `negative`/`positive`. Nếu gặp nhãn khác, đếm và tra định nghĩa; không tự gom về một lớp. |
| Trùng | Tạo khóa từ text Unicode NFC, chữ thường/casefold, gộp khoảng trắng. Nếu nội dung trùng cùng nhãn, giữ một dòng theo thứ tự cố định. Nếu ID hoặc text giống nhưng nhãn xung đột, tách nhóm để kiểm; mặc định loại nhóm xung đột khỏi thí nghiệm và ghi số lượng. |
| Cực ngắn/dài | Thống kê phân vị và đọc mẫu. Giữ câu ngắn có nghĩa như “tệ”, “ổn”, emoji nếu phù hợp. Nếu loại rác hoặc đặt giới hạn độ dài, ghi lý do và số dòng. |
| Câu gần trùng | Rà các mẫu phổ biến kiểu “sản phẩm rất tốt, giao hàng nhanh” và biến thể; nếu nhận diện được nhóm biến thể, giữ cùng tập hoặc bỏ bản sao. Không tuyên bố đã loại sạch mọi câu gần trùng. |

Mỗi bước ghi `bước`, `điều kiện`, `số dòng trước`, `số bị loại`, `số còn lại`, `lý do`. Bảng tổng phải cộng khớp. Không ghi nguyên văn nội dung nhạy cảm vào log.

## 4. Chia tập và khóa test

- Mặc định **80% train / 20% test**, stratify theo nhãn, `random_state=42`, sau khi lọc trùng. Khoa dùng **5-fold StratifiedKFold trên train** để tuning; không cần thêm validation ngoài CV. CSV giữ ID từng tập; manifest lưu seed, quy tắc lọc, hash tệp và số dòng theo nhãn/nguồn. Chia phân tầng theo nhãn, không cam kết cùng tỷ lệ nguồn nếu lô mới quá nhỏ.
- Kiểm không giao nhau cả theo `review_id` và khóa văn bản đã chuẩn hóa; cả hai nhãn phải có mặt ở mỗi tập. Nếu giữ nhiều biến thể cùng nguồn gốc, chia theo nhóm cả ở test và CV, kiểm tỷ lệ lớp và số nhóm. Nếu sau này có `product_id` đáng tin và mục tiêu là sản phẩm chưa thấy, có thể làm thí nghiệm chia theo sản phẩm riêng.
- Dùng train để vẽ EDA, fit từ điển TF-IDF và chọn mô hình. Giữ test ngoài quá trình phát triển; chạy phép đánh giá sau khi chốt lựa chọn. Nếu xem biểu đồ phân bố nhãn của split để kiểm tra chia tầng, chỉ dùng nó xác nhận kỹ thuật.

Sau khi khởi tạo corpus chính, chạy `python -m reviewscope.dataset.prepare_data` từ thư mục gốc. Module tạo `train.csv`, `test.csv`, `cleaning_log.csv` và `split_manifest.json` trong `data/processed/`; không ghi đè kết quả đã có. Điểm sao không hợp lệ giữ trống và được đếm trong manifest; log loại dòng không chứa nội dung review. Sau đó chạy `python -m reviewscope.dataset.validate_dataset`. Lệnh kiểm tra schema, nhãn, số mẫu tối thiểu cho CV và trùng ID/nội dung trong hoặc giữa hai tập; chỉ in số lượng và số dòng, không in review. Lệnh không thay cho kiểm chất lượng nhãn hay câu gần trùng.

**Đủ để bàn giao:** quyền và nguồn được ghi rõ, nhãn có định nghĩa, `X` chỉ có text, nhật ký có số dòng, train/test đã khóa và không giao nhau.
