"""Generate five aggregate EDA plots from the training CSV only."""

import argparse
import csv
import re
from collections import Counter
from pathlib import Path
from statistics import quantiles

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from .modeling import LABELS, normalize_text, read_split, write_csv

NAMES = {"negative": "Tiêu cực", "positive": "Tích cực"}
COLORS = {"negative": "#AC4728", "positive": "#176A60"}
RATINGS = ("1", "2", "3", "4", "5", "Thiếu/sai")
WORD = re.compile(r"\b\w+\b")
MIN_PHRASE_REVIEWS = 5


def percentage(count, total):
    return 100 * count / total if total else 0.0


def phrase_stats(texts, totals):
    counts = {label: Counter() for label in LABELS}
    for label in LABELS:
        for text in texts[label]:
            tokens = WORD.findall(text)
            counts[label].update({f"{left} {right}" for left, right in zip(tokens, tokens[1:])
                                  if all(len(token) >= 2 and token.isalpha() for token in (left, right))})
    rows = []
    for phrase in counts["negative"].keys() | counts["positive"].keys():
        n, p = (counts[label][phrase] for label in LABELS)
        if n + p < MIN_PHRASE_REVIEWS:
            continue
        n_pct, p_pct = percentage(n, totals["negative"]), percentage(p, totals["positive"])
        rows.append({"phrase": phrase, "negative_count": n, "positive_count": p,
                     "negative_pct": n_pct, "positive_pct": p_pct, "positive_minus_negative_pp": p_pct - n_pct})
    rows.sort(key=lambda row: (row["positive_minus_negative_pp"], row["phrase"]))
    return ([row for row in rows if row["positive_minus_negative_pp"] < 0][:5]
            + [row for row in rows if row["positive_minus_negative_pp"] > 0][-5:])


def chart(title, x_label, y_label, *, size=(8, 4.3)):
    figure = Figure(figsize=size, layout="constrained")
    FigureCanvasAgg(figure)
    ax = figure.subplots()
    ax.set(title=f"{title} · tập train", xlabel=x_label, ylabel=y_label)
    ax.spines[["top", "right"]].set_visible(False)
    return figure, ax


def save(output, name, figure, rows, columns=None):
    figure.savefig(output / f"{name}.png", dpi=145)
    write_csv(output / f"{name}.csv", list(columns or rows[0]), rows)


def plot_labels(output, totals):
    total = sum(totals.values())
    rows = [{"label": label, "count": totals[label], "pct": percentage(totals[label], total)}
            for label in LABELS]
    fig, ax = chart("Phân bố nhãn", "Nhãn tham chiếu", "Số review")
    bars = ax.bar([NAMES[label] for label in LABELS], [row["count"] for row in rows],
                  color=[COLORS[label] for label in LABELS])
    ax.bar_label(bars, labels=[f"{r['count']} ({r['pct']:.1f}%)" for r in rows], padding=3)
    ax.margins(y=0.18)
    save(output, "01_labels", fig, rows)


def plot_lengths(output, texts):
    lengths = [[len(text) for text in texts[label]] for label in LABELS]
    rows = []
    for label, values in zip(LABELS, lengths, strict=True):
        q1, median, q3 = quantiles(values, method="inclusive") if len(values) > 1 else values * 3
        rows.append({"label": label, "count": len(values), "min": min(values), "q1": q1,
                     "median": median, "q3": q3, "max": max(values)})
    fig, ax = chart("Độ dài review theo nhãn", "Nhãn tham chiếu", "Số ký tự sau chuẩn hóa")
    ax.boxplot(lengths, tick_labels=[NAMES[label] for label in LABELS])
    save(output, "02_length", fig, rows)
    return rows


def plot_ratings(output, by_rating):
    rows = [{"rating": rating, "count": by_rating[rating].total()} for rating in RATINGS]
    fig, ax = chart("Phân bố điểm sao", "Điểm sao", "Số review")
    ax.bar(RATINGS, [row["count"] for row in rows], color="#315D9B")
    save(output, "03_rating", fig, rows)

    detail = [{"rating": rating, "label": label, "count": by_rating[rating][label],
               "pct_within_rating": percentage(by_rating[rating][label], by_rating[rating].total())}
              for rating in RATINGS for label in LABELS]
    fig, ax = chart("Nhãn theo từng mức sao", "Điểm sao", "% trong mức sao")
    bottom = [0.0] * len(RATINGS)
    for label in LABELS:
        values = [row["pct_within_rating"] for row in detail if row["label"] == label]
        ax.bar(RATINGS, values, bottom=bottom, color=COLORS[label], label=NAMES[label])
        bottom = [a + b for a, b in zip(bottom, values, strict=True)]
    ax.set_ylim(0, 108)
    ax.yaxis.set_major_formatter(PercentFormatter())
    ax.legend(loc="upper center", ncols=2, frameon=False)
    save(output, "04_rating_by_label", fig, detail)


def plot_phrases(output, texts, totals):
    rows = phrase_stats(texts, totals)
    fig, ax = chart("Cụm hai tiếng khác biệt", "Tỷ lệ tích cực − tiêu cực (điểm %)",
                    "Cụm hai tiếng", size=(8, 5))
    if rows:
        gaps = [row["positive_minus_negative_pp"] for row in rows]
        ax.barh([row["phrase"] for row in rows], gaps,
                color=[COLORS["positive"] if gap > 0 else COLORS["negative"] for gap in gaps])
        ax.axvline(0, color="#64748B", lw=1)
    else:
        ax.text(0.5, 0.5, f"Không có cụm đủ {MIN_PHRASE_REVIEWS} review và có chênh lệch",
                transform=ax.transAxes, ha="center")
        ax.set_yticks([])
    save(output, "05_phrases", fig, rows,
         ("phrase", "negative_count", "positive_count", "negative_pct", "positive_pct", "positive_minus_negative_pp"))
    return rows


def generate(train: Path, output: Path):
    split = read_split(train)
    texts = {label: [] for label in LABELS}
    by_rating = {rating: Counter() for rating in RATINGS}
    for text, label in zip(split.texts, split.labels, strict=True):
        texts[label].append(normalize_text(text))
    with train.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if "rating" not in (reader.fieldnames or []):
            raise ValueError("Thiếu cột rating để tạo biểu đồ EDA")
        for row in reader:
            rating = (row["rating"] or "").strip()
            by_rating[rating if rating in RATINGS[:-1] else RATINGS[-1]][row["label"]] += 1
    output.mkdir(parents=True, exist_ok=True)
    totals = {label: len(texts[label]) for label in LABELS}
    total = sum(totals.values())
    plot_labels(output, totals)
    lengths = plot_lengths(output, texts)
    plot_ratings(output, by_rating)
    phrases = plot_phrases(output, texts, totals)
    most_rated = max(RATINGS[:-1], key=lambda rating: by_rating[rating].total())
    mixed = [(rating, by_rating[rating]["positive"], by_rating[rating].total()) for rating in ("1", "5")]
    summary = ["# Quan sát tự động trên tập train", "",
               f"Tệp: `{train.name}` · SHA-256: `{split.sha256}`. Đây là mô tả tập train, không phải kết quả test.", "",
               f"1. **Nhãn:** {totals['negative']}/{total} tiêu cực ({percentage(totals['negative'], total):.1f}%), "
               f"{totals['positive']}/{total} tích cực ({percentage(totals['positive'], total):.1f}%).",
               "2. **Độ dài trung vị:** " + "; ".join(f"{NAMES[r['label']]}: {r['median']:g} ký tự" for r in lengths) + ".",
               f"3. **Điểm sao:** {total - by_rating[RATINGS[-1]].total()}/{total} review có sao hợp lệ; "
               f"mức có nhiều review nhất trong 1–5 là {most_rated} sao ({by_rating[most_rated].total()} review)."
               if by_rating[most_rated] else "3. **Điểm sao:** không có review với điểm sao hợp lệ.",
               "4. **Nhãn và sao:** " + "; ".join(
                   f"{rating} sao có {count}/{n} review tích cực" if n else f"không có review {rating} sao"
                   for rating, count, n in mixed) + ". Không dùng sao thay nhãn.",
               f"5. **Cụm hai tiếng:** có {len(phrases)} cụm được hiển thị (ít nhất {MIN_PHRASE_REVIEWS} review/cụm). "
               "Chênh lệch tỷ lệ xuất hiện là mô tả tương quan; nhóm cần đọc và diễn giải thủ công."]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=Path("data/processed/train.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/eda"))
    args = parser.parse_args()
    try:
        generate(args.train, args.output_dir)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Không tạo được EDA: {error}\n")
    print(f"Đã lưu 5 biểu đồ, CSV nguồn và summary.md tại {args.output_dir}.")


if __name__ == "__main__":
    from reviewscope.cli import configure_console

    configure_console()
    main()
