# 04 — Khám phá dữ liệu và biểu diễn văn bản tiếng Việt

[← Về mục lục](README.md) · [Tiếp: huấn luyện →](05_HUAN_LUYEN_VA_DANH_GIA.md)

**Chủ trì:** Trần Tuấn Anh (EDA), Nguyễn Hoàng Anh Khoa (pipeline). **Đầu vào:** `train.csv`, Data Card, log làm sạch. **Bàn giao:** `src/eda.py`, `artifacts/eda/` và mã tiền xử lý dùng chung.

**Trạng thái:** đã có module và đã xuất đủ 5 hình trên bộ Shopee Kaggle. Chỉ dùng EDA khớp split của bản được chốt; nhóm cần đối chiếu số và tự viết nhận xét.

## 1. Vẽ từng hình và ghi nhận xét ngay

| Hình | Cách tính trên tập train | Cần viết gì dưới hình |
|---|---|---|
| 01 — Phân bố nhãn | `label.value_counts()`; cột số review, ghi cả tỷ lệ % với mẫu số là số review train. | Lớp nào nhiều hơn, chênh lệch bao nhiêu; vì sao dùng macro-F1 thêm vào accuracy. |
| 02 — Độ dài review theo nhãn | Tính số ký tự sau chuẩn hóa; vẽ boxplot tách lớp hoặc histogram với cùng bins. Nếu thu hẹp dải hiển thị, nói rõ phần đuôi còn lại. | Trung vị và phân vị, lớp nào có nhiều câu ngắn; câu ngắn dễ mơ hồ vì sao. |
| 03 — Phân bố số sao | Biểu đồ cột 1–5 sao, có nhóm thiếu/sai nếu có; ghi số mẫu có sao hợp lệ. | Sao nào xuất hiện nhiều nhất; dữ liệu có thể không đại diện toàn bộ sàn. |
| 04 — Số sao và nhãn | Bảng chéo `rating × label`; vẽ heatmap hoặc cột chồng theo % **trong từng mức sao**, kèm số lượng. | Tỷ lệ tích cực trong 1 sao/tiêu cực trong 5 sao; số sao và nhãn không đồng nhất. Không suy ra nhãn nào đúng chỉ từ sự không khớp. |
| 05 — Cụm từ theo lớp | Đếm **số review chứa** cụm, chia cho số review lớp đó; lấy top n cụm 2 tiếng khác biệt, áp ngưỡng tối thiểu số review để tránh nhiễu. Lưu cả hai tỷ lệ từng cụm. | Chỉ ra 1–2 cụm nổi bật mỗi lớp, có số liệu; giải thích tương quan với nhãn, không khẳng định nguyên nhân. |

Thêm bảng chất lượng dữ liệu (giá trị thiếu/sai, trùng, loại theo bước), có thể làm thêm biểu đồ nếu hữu ích. Mỗi hình phải có tiêu đề tiếng Việt, nhãn trục/đơn vị, chú giải nếu có nhiều nhóm và ghi rõ tập dữ liệu. Lưu PNG và CSV số liệu tương ứng, ví dụ `03_rating.png` và `03_rating.csv`. Dùng `summary.md` làm số liệu đối chiếu, sau đó tự viết nhận xét cho báo cáo, không để ảnh tự nói.

**Mẫu câu để điền sau khi chạy:** “Trong [N] review train, lớp [tên] chiếm [x]%. Khoảng cách [y] điểm phần trăm giữa hai lớp cho thấy accuracy riêng lẻ có thể che khuất lỗi của lớp ít mẫu.” Không dùng tổng 9.599 dòng của tệp nguồn thay cho số train sau làm sạch.

Chạy `python -m src.eda` sau khi chuẩn bị train. Module chỉ đọc `data/processed/train.csv`, tạo 5 ảnh, 5 CSV và `summary.md` trong `artifacts/eda/`. Cụm hai tiếng cần tối thiểu 5 review; không công bố cụm có thông tin nhận diện dù vượt ngưỡng.

## 2. Tiền xử lý tiếng Việt: làm gọn và đo tác động

| Tình huống | Xử lý ban đầu | Lý do |
|---|---|---|
| `“  Sản   phẩm TỐT! ”` | Unicode NFC, gộp khoảng trắng; TF-IDF có thể đổi chữ thường. | Hai cách mã hóa dấu tương đương có thể khác chuỗi; giữ độ ổn định. |
| `“không hài lòng”, “chẳng đáng tiền”` | Giữ từ phủ định; thử `word 1–2 gram` và xem lỗi thật. | Xóa “không”, “chẳng”, “chưa” có thể đảo nghĩa; bigram giúp giữ một phần ngữ cảnh. |
| `“chất lượng”, “hài lòng”` | Mô tả rõ tokenizer mặc định theo ranh giới ký tự/tiếng; khoảng trắng tiếng Việt thường tách tiếng, không đảm bảo tách đúng từ ghép. | Bigram giữ một số cụm, không thay được tách từ ngôn ngữ học. Nếu thử bộ tách từ, lưu phiên bản và chạy đúng cả trong app. |
| `“khong tot”, “ko tot”, “giao nhanhhhh”` | Giữ dấu ở đầu vào mặc định, không tự bỏ dấu hàng loạt; thử `char_wb` n-gram ở nhánh mở rộng để xem độ bền với biến thể. | Bỏ dấu làm mất nghĩa; char n-gram có thể bớt phụ thuộc tách từ nhưng không chữa được mọi lỗi. |
| `“😡”, “ok 👍”, dấu !` | Đừng vội xóa khỏi dữ liệu; nêu rằng word tokenizer mặc định có thể bỏ emoji/dấu câu và các token một ký tự. | Có thể thử đặc trưng ký tự hoặc quy tắc emoji; nếu tín hiệu chưa được mô hình dùng, ghi trong giới hạn. |

Không tự sửa toàn bộ teencode hoặc dùng stopword list trước khi có phép so sánh; có thể làm mất phủ định. Tách việc lọc dòng lỗi (chuẩn bị dataset) với bộ biến đổi `text` dùng lúc dự đoán. Chuẩn hóa từng câu bằng quy tắc cố định thì không học từ dữ liệu; đặt quy tắc dùng để tạo đặc trưng trong pipeline để train và app nhận cùng cách xử lý.

## 3. Tạo pipeline và kiểm trước khi giao

1. Viết hàm chuẩn hóa tại cấp module (ví dụ `src/text_utils.py`, không dùng lambda hoặc định nghĩa chỉ trong notebook nếu cần lưu joblib). Kiểm bằng câu có dấu, không dấu, phủ định và khoảng trắng.
2. Tạo `Pipeline`: chuẩn hóa → `TfidfVectorizer` → model. Có thể đặt hàm chuẩn hóa qua `FunctionTransformer` nhận một danh sách chuỗi. Nếu dùng preprocessor tùy chỉnh trực tiếp trong TF-IDF, kiểm cả chữ thường vì custom preprocessor sẽ thay xử lý mặc định đó. Với Dummy có thể dùng cùng TF-IDF để tái sử dụng giao diện thí nghiệm, nhưng Dummy dự đoán theo nhãn lớp phổ biến, không học từ từ vựng.
3. **TF-IDF** tăng trọng số từ/cụm xuất hiện trong một review, giảm trọng số từ quá phổ biến trong corpus. Vocabulary và IDF phải học lại trong mỗi fold train: đưa cả pipeline vào CV/GridSearch, không vector hóa trước toàn bộ dữ liệu.
4. Giữ ma trận đặc trưng ở dạng sparse; không `.toarray()` cho cả tập. Ghi các lựa chọn `ngram_range`, `min_df`, tiền xử lý và chiều đặc trưng của pipeline đã fit.
5. Kiểm pipeline nhận `list[str]`, dự đoán được sau khi lưu/nạp ở tiến trình khác, và một từ chỉ thấy trong test không lọt vào từ vựng train. Test text rỗng được từ chối ở tầng nhập liệu.

**Đủ để bàn giao:** có ≥5 hình có nhận xét và bảng nguồn, giải thích được khác biệt tiếng Việt, pipeline dùng chung từ train đến demo và không dùng `rating` làm đầu vào.
