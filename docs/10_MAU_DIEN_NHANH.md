# 10 — Mẫu để nhóm copy sang repo và điền

[← Về mục lục](README.md)

Các khối bên dưới là khung. Chỉ điền việc đã kiểm chứng, thay nội dung trong `[...]` bằng thông tin thật. Số liệu thống kê lấy từ lần chạy có thể chỉ ra được.

## 1. `docs/DATA_CARD.md`

```markdown
# Nguồn dữ liệu và nhãn
- Bên công bố / URL / phiên bản / ngày tải: [...]
- Tệp gốc và hash nếu có: [...]
- Giấy phép bên công bố, phạm vi sử dụng/chia sẻ: [...]
- Một dòng là gì, thuộc sàn và khoảng thời gian nào: [...]
- Số dòng/cột, kiểu, số thiếu và % thiếu từng cột: [...]
- Hai nhãn theo mô tả nguồn: [...]; quy trình nhóm đọc kiểm: [...]
- Quy tắc loại dòng và số trước/sau: [...]
- Chia train/test: seed [...], train [...], test [...], từng nhãn [...]
- Kiểm trùng ID/khóa text và giới hạn phân tích: [...]
```

## 2. Issue giao việc

```markdown
# [Mã] [Kết quả cần có]
- Phụ trách: [...]; kiểm chéo: [...]; hạn: [...]
- Input: [...]
- Việc làm: [...]
- Đầu ra (đường dẫn/commit): [...]
- Điều kiện đạt, cách chạy kiểm: [...]
- Kết quả kiểm hoặc vướng mắc: [...]
```

## 3. `docs/TEAM_LOG.md`

| Ngày | Người thực hiện | Việc đã làm và quyết định | File/commit/lần chạy | Người kiểm, kết quả |
|---|---|---|---|---|
| [dd/mm] | [họ tên] | [ghi công việc cụ thể và lý do] | [link] | [tên, đạt/vướng] |

Cuối tài liệu thêm bảng phân công **thực tế**: mỗi người đã viết/sửa phần nào, đã chạy/kiểm gì, trình bày phần nào. Không dùng điểm số tự chấm thay bằng chứng.

## 4. `docs/AI_USAGE.md`

| Ngày | Công cụ / tên | Mục đích | Phần dùng và phần nhóm tự làm | Cách nhóm kiểm chứng |
|---|---|---|---|---|
| [dd/mm] | [tên] | [ví dụ gợi ý kế hoạch, giải thích cảnh báo] | [đã áp dụng phần nào, đã tự viết/sửa gì] | [kiểm API, chạy, review chéo...] |

Nếu nhóm dùng tài liệu kế hoạch này, ghi việc dùng Codex để gợi ý kế hoạch dựa trên đề bài là một mục hỗ trợ. Khi dùng thêm AI cho phần khác, ghi đúng phần thực tế và ai kiểm chứng. Không đưa dữ liệu riêng tư vào câu hỏi cho công cụ.

## 5. `reports/evidence/reproduction.md`

```markdown
- Ngày, người chạy, máy/hệ điều hành, phiên bản Python: [...]
- Commit, phiên bản dữ liệu và mã lần chạy: [...]
- Cài mới từ requirements: [lệnh/vướng mắc/kết quả]
- Đọc dữ liệu và chạy chuẩn bị: [lệnh/số dòng/split]
- Chạy CV + test: [lệnh/mô hình được chọn/điểm chính]
- Run app và kiểm CSV: [lệnh/kiểm khớp pipeline]
- Sai khác so với kết quả công bố và nguyên nhân (nếu có): [...]
```
