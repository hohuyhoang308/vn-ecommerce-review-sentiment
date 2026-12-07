"""Streamlit demo: one review, a batch CSV, and locked evaluation evidence."""

import csv
import hashlib
import os
from collections import Counter
from pathlib import Path

import streamlit as st

from src.predict import MAX_CHARS, classify_reviews, export_reviews, input_error, load_predictor, read_reviews

ROOT = Path(__file__).resolve().parent
ARTIFACTS = Path(os.environ.get("SENTIMENT_ARTIFACTS", ROOT / "artifacts"))
SAMPLE = ROOT / "data" / "samples" / "reviews_sample.csv"
LABEL_NAMES = {"negative": "Tiêu cực", "positive": "Tích cực"}


@st.cache_resource(show_spinner=False)
def cached_model(directory, stamp):
    return load_predictor(directory)


def artifact_stamp():
    return tuple((path.stat().st_mtime_ns, path.stat().st_size)
                 for path in (ARTIFACTS / "metadata.json", ARTIFACTS / "sentiment_pipeline.joblib"))


def single_view(predictor, stamp):
    st.subheader("Phân tích một đánh giá")
    text = st.text_area("Nội dung đánh giá", placeholder="Ví dụ: Hàng đóng gói cẩn thận, đúng mô tả.",
                        max_chars=MAX_CHARS, height=135, help="Nhập đánh giá tiếng Việt; không cần điểm sao.")
    result_key = (stamp, text)
    if st.session_state.get("single_key") != result_key:
        st.session_state.pop("single_result", None)
    if st.button("Phân tích đánh giá", type="primary", disabled=predictor is None):
        problem = input_error(text)
        if predictor is not None and not problem:
            try:
                st.session_state["single_result"] = predictor.predict([text])[0]
                st.session_state["single_key"] = result_key
            except Exception:
                st.error("Pipeline không dự đoán được. Kiểm tra phiên bản và tệp mô hình.")
        elif problem:
            st.error(problem)
    if (label := st.session_state.get("single_result")) and predictor is not None:
        st.info(f"Nhãn dự đoán: **{LABEL_NAMES[label]}**")
        st.caption("Đây là nhãn dự đoán, không phải xác suất hay đánh giá của con người.")


def batch_view(predictor, stamp):
    st.subheader("Phân tích nhiều đánh giá")
    st.caption("CSV UTF-8 hoặc UTF-8 BOM, cột bắt buộc `text`, tùy chọn `review_id`. Tối đa 2 MB, 2.000 hàng và 5.000 ký tự mỗi review.")
    st.download_button("Tải CSV mẫu", SAMPLE.read_bytes(), "reviews_sample.csv", "text/csv")
    upload = st.file_uploader("Tệp CSV đánh giá", type=["csv"])
    data = upload.getvalue() if upload is not None else None
    result_key = (stamp, hashlib.sha256(data).hexdigest()) if data is not None else None
    if st.session_state.get("batch_key") != result_key:
        st.session_state.pop("batch_result", None)
    if st.button("Phân tích CSV", type="primary", disabled=predictor is None or upload is None):
        if predictor is not None and data is not None:
            try:
                reviews = read_reviews(data)
            except ValueError as error:
                st.error(str(error))
            else:
                try:
                    with st.spinner("Đang phân tích…"):
                        st.session_state["batch_result"] = classify_reviews(predictor, reviews)
                    st.session_state["batch_key"] = result_key
                except Exception:
                    st.error("Pipeline không dự đoán được. Kiểm tra phiên bản và tệp mô hình.")
    if (rows := st.session_state.get("batch_result")) and predictor is not None:
        labels = Counter(row["predicted_label"] for row in rows if row["status"] == "ok")
        valid, errors = labels.total(), len(rows) - labels.total()
        st.write(f"**{valid} hợp lệ** · **{errors} lỗi** · {labels['positive']} tích cực · {labels['negative']} tiêu cực")
        st.dataframe(rows, hide_index=True)
        st.download_button("Tải CSV kết quả", export_reviews(rows), "sentiment_results.csv", "text/csv")
        st.caption("Số lượng trên là thống kê dự đoán, không phải độ chính xác của tệp tải lên.")


def evaluation_view(predictor):
    st.subheader("Mô hình và đánh giá")
    if predictor is None:
        st.info("Chưa có mô hình để hiển thị kết quả đánh giá.")
        return
    st.write(f"**{predictor.metadata.get('model_name', 'Mô hình')}**")
    st.caption(f"Dữ liệu huấn luyện: {predictor.metadata.get('dataset', 'chưa ghi nguồn')}")
    counts = predictor.metadata.get("split_lock", {}).get("train_source_counts", {})
    if any(source in counts for source in ("kaggle_dduongdev_v1", "kaggle_khuongxuandinh_v1", "shopee_vn_collected")):
        parts = [f"Kaggle — dduongdev v1: {counts.get('kaggle_dduongdev_v1', 0):,}"]
        if counts.get("kaggle_khuongxuandinh_v1"):
            parts.append(f"Kaggle — Khương Xuân Đinh: {counts['kaggle_khuongxuandinh_v1']:,}")
        parts.append(f"Nhóm tự thu: {counts.get('shopee_vn_collected', 0):,}")
        st.caption(f"Nguồn trên tập train: {' · '.join(parts)}.")
    if not predictor.metadata.get("evaluation"):
        st.info("Chưa có kết quả test đã lưu cho pipeline này.")
        return
    metrics, matrix = ARTIFACTS / "test_metrics.csv", ARTIFACTS / "confusion_matrix.png"
    try:
        with metrics.open(encoding="utf-8", newline="") as stream:
            rows = [{"Mô hình": row["model_name"], "Macro-F1": float(row["f1_macro"]),
                     "Accuracy": float(row["accuracy"]), "Recall tiêu cực": float(row["recall_negative"])}
                    for row in csv.DictReader(stream)]
        picture = matrix.read_bytes()
        with (ARTIFACTS / "confusion_matrix.csv").open(encoding="utf-8", newline="") as stream:
            matrix_rows = list(csv.DictReader(stream))
    except (OSError, ValueError, KeyError):
        st.warning("Thiếu hoặc không đọc được kết quả test đã lưu.")
        return
    st.dataframe(rows, hide_index=True)
    st.image(picture, caption="Ma trận nhầm lẫn của pipeline được chọn: hàng là nhãn thật, cột là nhãn dự đoán.")
    with st.expander("Đọc ma trận nhầm lẫn dưới dạng bảng"):
        st.table(matrix_rows)


def main():
    st.set_page_config(page_title="Cảm xúc review Shopee", layout="centered")
    st.title("Phân tích cảm xúc review Shopee")
    st.write("Phân loại đánh giá tiếng Việt thành **tích cực** hoặc **tiêu cực** chỉ từ nội dung.")
    st.caption("Mô hình không có lớp trung tính; câu phủ định, mỉa mai hoặc khen chê lẫn nhau có thể bị nhầm. Không dùng để kết luận về sàn khác.")
    predictor, stamp = None, None
    try:
        stamp = artifact_stamp()
        predictor = cached_model(ARTIFACTS, stamp)
    except FileNotFoundError:
        st.warning("Chưa có pipeline. Tạo mô hình theo README rồi tải lại trang; ứng dụng không tạo nhãn giả.")
    except Exception:
        st.error("Không nạp được pipeline tin cậy hoặc metadata không khớp. Kiểm tra artifacts và dependencies.")

    single, batch, evaluation = st.tabs(["Một review", "Tệp CSV", "Đánh giá mô hình"])
    with single:
        single_view(predictor, stamp)
    with batch:
        batch_view(predictor, stamp)
    with evaluation:
        evaluation_view(predictor)


if __name__ == "__main__":
    main()
