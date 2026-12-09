# 09 — Checklist hoàn thành và nộp bài

[← Về mục lục](README.md) · [Yêu cầu Đề tài 10](01_YEU_CAU_DE_TAI_10.md) · [Mẫu ghi bằng chứng](#mẫu-ghi-bằng-chứng)

**Theo dõi nghiệm thu và thủ tục nộp.** `[x]` xác nhận đúng mốc ghi trên dòng; các mục xác nhận của giảng viên và kiểm tra của thành viên cần bằng chứng riêng. Khi chốt một việc, ghi commit, mã lượt chạy hoặc nơi có bằng chứng nội bộ.

## Đã có — bộ chính v1 và quy trình kỹ thuật

- [x] Chỉ nghiên cứu Shopee Việt Nam. Bộ chính v1 có **9.599 review Kaggle**, nhãn do bên công bố cung cấp; **0 review tự thu**. Có [corpus chính](../data/raw/shopee_training.jsonl), [Data Card](DATA_CARD.md) và SHA-256 đối chiếu; các bản nguồn trùng và split sinh lại không theo dõi trong Git.
- [x] Bản chạy local ghi nhận 7.679 train / 1.920 test; manifest và metadata lưu hash và nguồn. Có lệnh QA kiểm giao ID/text và lệnh tái tạo bộ chính trong [README](../README.md#mở-app-và-tái-tạo-bộ-chính-v1).
- [x] Đã tạo 5 biểu đồ EDA trên train và đầu ra CV/test cho Dummy, baseline TF-IDF + Logistic Regression, LinearSVC và ComplementNB. Có pipeline và ma trận của mô hình đã chốt trên train. Điểm của v1 chỉ mô tả bộ Kaggle, không phải điểm đo trên review tự thu.
- [x] Có giao diện React, API FastAPI và hai bundle trong Git: v1 của báo cáo và `demo-v3` mặc định của web. Chạy demo không cần tải dữ liệu hoặc huấn luyện lại. Đã chạy 55 kiểm thử Python, 7 kiểm thử Playwright, smoke test với dữ liệu giả lập và build React.
- [x] Có mã gán nhãn độc lập, phân xử và thống kê đồng thuận/kappa để dùng cho lô tự thu sau này; đã kiểm bằng dữ liệu giả lập, chưa thực hiện trên review tự thu thật.
- [x] Có [báo cáo PDF 40 trang](../reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pdf), [Word chỉnh sửa](../reports/Bao_cao_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.docx) và [slide PowerPoint 15 slide](../reports/Thuyet_trinh_Phan_tich_cam_xuc_danh_gia_Shopee_CT07PM.pptx). Bản PDF đã cập nhật mục lục và được kiểm các trang chứa ảnh demo React.
- [x] **Chốt bản nộp là v1.** Corpus trong Git có 14.968 review từ ba nguồn, gồm 5.369 review bổ sung có nhãn quy đổi từ sao, nên `reviewscope.dataset.prepare_data --sources kaggle_dduongdev_v1` được thêm để tái tạo đúng bộ v1. Lượt tái chạy từ clone mới ngày 08/12/2026 (Linux, Python 3.13) cho train/test có SHA-256 `7d9222ef…`/`b1b90ecf…`, chọn lại M1, bảng điểm test và ma trận nhầm lẫn trùng `artifacts/`; 12 lỗi E01–E12 trong báo cáo đều khớp dự đoán của M1. Lượt này do trợ lý AI chạy, chưa thay cho lượt kiểm của thành viên.
- [x] Đã đối chiếu các bảng số trong báo cáo và slide với `artifacts/` v1; cập nhật phần triển khai theo React + FastAPI, phân biệt `demo-v3` mặc định với kết quả nghiên cứu v1 và giữ khai báo AI trong báo cáo.

## Còn thiếu để nộp

- [ ] Chốt với giảng viên phương án dùng Kaggle v1, đăng ký đề tài, mẫu/BM06 nếu có, deadline, demo và nơi nộp. Nếu đã có xác nhận qua kênh riêng, chỉ bổ sung bằng chứng đúng chỗ, không đưa MSSV hoặc ảnh trao đổi lên Git.
- [ ] Các thành viên rà mẫu nhãn Kaggle, câu gần trùng và giới hạn đại diện; ghi rõ bên cấp nhãn, không tuyên bố nhóm tự gán hoặc mẫu phủ toàn sàn. Kiểm quyền chia sẻ trước khi trích dẫn ví dụ.
- [ ] Đối chiếu từng số trên báo cáo/slide với đúng hash và artifacts v1; viết nhận xét dưới đủ 5 hình, so sánh baseline và hai mô hình, đọc 10–20 lỗi thật đã ẩn nhận diện. Dùng số mẫu trước/sau lọc đúng chỗ và báo precision/recall/F1/support từng lớp.
- [ ] Người khác tái tạo bản chạy từ clone mới hoặc máy thứ hai theo README, đối chiếu EDA, CV/test và giao diện; thử nhập câu/rỗng, CSV hợp lệ/lỗi và tải xuống. Lưu biên bản/ảnh được phép chia sẻ.
- [ ] Rà vị trí trả lời đủ 13 câu, mở báo cáo/slide đã hoàn thiện để soát nội dung và bố cục. Ghi đóng góp thực tế, review chéo, cập nhật [khai báo AI](AI_USAGE.md) và luyện vấn đáp; không ghi việc chưa thực hiện.
- [ ] Khóa commit/tag hoặc ZIP đúng yêu cầu, kiểm quyền đọc, loại cache/venv/dữ liệu riêng tư, mở đúng bản sẽ nộp và lưu xác nhận nộp.

## Phân công và bàn giao

Đây là **đầu mối đề xuất** để không bỏ sót việc, không phải bảng công lao đã hoàn thành. Các thành viên có thể nhận chéo phần. Hạn và tình trạng thực tế cần xác nhận với giảng viên.

| Đầu mối | Bàn giao | Kiểm chéo |
|---|---|---|
| Hồ Huy Hoàng | Xác nhận đề tài/nguồn, chốt phạm vi, gom báo cáo và slide, kiểm bản nộp. | Cả nhóm đối chiếu số liệu và yêu cầu môn học. |
| Trần Tuấn Anh | Đối chiếu nguồn Kaggle, rà nhãn và thông tin riêng tư, soát Data Card, log, split và EDA; xác nhận kênh nếu bổ sung dữ liệu tự thu; phụ trách thuyết trình. | Khoa kiểm schema, split và số lớp. |
| Nguyễn Hoàng Anh Khoa | Chốt trước test, báo baseline/CV/test, giải thích lỗi và bàn giao pipeline đúng phiên bản. | Tuấn Anh kiểm chống rò rỉ; Nguyên nạp pipeline. |
| Trần Trung Nguyên | Demo, ca nhập câu/CSV, ảnh minh chứng và kiểm clone sạch/máy khác. | Hoàng hoặc người không viết phần cài đặt chạy theo README. |
| Nguyễn Thanh Trường | Phụ thuyết trình. | Phối hợp với Trần Tuấn Anh. |
| Cả nhóm | Viết diễn giải, ghi đóng góp thực và luyện bảo vệ; khi có lô tự thu, chọn hai người gán nhãn độc lập và một người phân xử. | Người phân xử khác hai người gán; cả bốn duyệt bản cuối. |

Khi bàn giao, ghi `đã làm → đường dẫn/commit → cách kiểm → vướng mắc/người nhận`. Nếu đổi nguồn, nhãn hoặc schema sau khi chia tập, ghi lý do và tạo phiên bản dữ liệu mới; không dùng lại số cũ cho phiên bản mới. Dùng [mẫu ghi nhanh](#mẫu-ghi-bằng-chứng) khi bắt đầu có việc thật để ghi.

## Chỉ áp dụng nếu bổ sung review tự thu

- [ ] Có kênh/tệp được phép và giới hạn sử dụng được lưu riêng. Rà nhận diện, hai người gán độc lập, phân xử khi cần; ghi đồng thuận, kappa và số mẫu bị loại.
- [ ] Thêm lô đã chốt vào cùng corpus qua `reviewscope.dataset.build_dataset --collected … --append`; giữ được nguồn gốc từng dòng. Tạo split/artifacts mới, báo số mẫu theo nguồn, kiểm trùng lại và không ghi đè kết quả v1.

## Mẫu ghi bằng chứng

### Nhật ký đóng góp và kiểm chéo

| Ngày | Người thực hiện | Việc đã làm / quyết định | File, commit hoặc mã lượt chạy | Người kiểm và kết quả |
|---|---|---|---|---|
| [ngày] | [người] | [đã làm gì, vì sao] | [đường dẫn hoặc bằng chứng nội bộ] | [đạt / vướng] |

Khi tổng hợp để nộp, ghi mỗi người đã viết/sửa, đã kiểm và sẽ trình bày phần nào. Không ghi việc được giao nhưng chưa làm như một đóng góp đã có.

### Biên bản chạy lại bản nộp

- Ngày, người chạy, máy/hệ điều hành, phiên bản Python: `[...]`
- Commit, phiên bản dữ liệu, hash manifest, số mẫu theo nguồn và mã lượt chạy: `[...]`
- Cài mới và `pip check`; chuẩn bị, QA và split: `[lệnh/kết quả]`
- CV, mô hình chọn trước test, macro-F1 và chỉ số đối chiếu: `[...]`
- Demo nhập câu/CSV và file tải xuống: `[ca/kết quả]`
- Sai khác, nguyên nhân và cách kiểm lại (nếu có): `[...]`

Biên bản public không kèm review thô, phiếu nhãn, tệp dự đoán theo dòng hay thông tin đăng nhập.

Xem [bảng mức độ đóng góp của từng thành viên](07_BAO_CAO_SLIDE_VA_BAO_VE.md#mức-độ-đóng-góp-vào-công-việc-nhóm).
