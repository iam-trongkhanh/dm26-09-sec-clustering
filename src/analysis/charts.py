"""Biểu đồ tiếng Việt. Đơn vị tỷ số theo phần trăm chỉ ở trục có dấu %."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter, FuncFormatter

from .prepare import AMOUNTS, FORMULAS, MAIN, OUT

INK, SECOND, GRID = "#102F46", "#4B6373", "#DDE6EA"
BLUE, RED, LIGHT = "#047870", "#BF4A22", "#6C99AA"
LABELS = [FORMULAS[key][2] for key in MAIN]
ITEMS = ["Tổng tài sản", "Nợ phải trả", "Vốn chủ sở hữu", "Doanh thu", "Lợi nhuận ròng",
         "Tài sản ngắn hạn", "Nợ ngắn hạn", "Tiền và tương đương", "Lãi từ hoạt động",
         "Dòng tiền kinh doanh", "Tồn kho", "TSCĐ hữu hình", "Phải thu", "Lợi nhuận gộp",
         "Giá vốn", "Chi đầu tư", "LN giữ lại", "Chi phí lãi vay"]


def num(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",").replace("-", "−")


def finish(fig, key, title, note, top=.84, bottom=.17):
    fig.suptitle(title, fontsize=16, color=INK, weight="bold", y=.982)
    fig.text(.5, .033, note, color=SECOND, ha="center", fontsize=10)
    fig.tight_layout(rect=(.01, bottom-.06, .99, top+.085))
    fig.savefig(OUT / "figures" / f"{key}.png", dpi=180)
    plt.close(fig)


def grid(ax, axis="x"):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, lw=.8)
    ax.tick_params(length=0, pad=7)
    ax.spines[:].set_visible(False)


def bar_chart(ax, data, limit, threshold):
    ax.barh(data.index, data, color=[BLUE if v >= threshold else LIGHT for v in data], height=.63)
    for i, v in enumerate(data):
        ax.text(v+.015, i, num(100*v)+"%", va="center", fontsize=10)
    ax.set_xlim(0, limit)
    ax.set_xticks([])
    grid(ax)
    ax.invert_yaxis()


def coverage(d, train):
    s = pd.Series(d[AMOUNTS].notna().mean().values, index=ITEMS).sort_values(ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.3))
    for ax, part in zip(axes, (s.iloc[:9], s.iloc[9:])):
        bar_chart(ax, part, 1.26, .8)
    finish(fig, "01_coverage", "Tỷ lệ doanh nghiệp có số liệu cho từng chỉ tiêu",
           f"Mẫu gốc gồm {len(d):,} hồ sơ 10-K   •   Màu đậm đánh dấu tỷ lệ từ 80% trở lên".replace(",", "."))
    missing = train[MAIN].isna().sum()
    missing.index = LABELS
    missing = missing.sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(9.8, 5))
    ax.barh(missing.index, missing, color=[RED if v/len(train) > .1 else BLUE for v in missing], height=.61)
    for i, v in enumerate(missing):
        ax.text(v+9, i, f"{v}   ({num(v*100/len(train))}%)", va="center", fontsize=10)
    ax.set_xlim(0, max(missing.max()*1.3, 10))
    ax.set_xticks([])
    grid(ax)
    ax.invert_yaxis()
    finish(fig, "02_missing", "Số doanh nghiệp thiếu từng tỷ số trước khi điền trung vị",
           f"Tập huấn luyện phi tài chính, n = {len(train)}   •   Màu cam đánh dấu tỷ lệ thiếu trên 10%")


def tails(train, prep):
    # Trục đối xứng dạng log biểu diễn đồng thời phần đuôi âm và các giá trị gần 0.
    keys = ["margin", "roe", "roa", "cfo_share"]
    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    ax.set_xscale("symlog", linthresh=1)
    ax.axvline(0, c=SECOND, lw=.8)
    for y, key in enumerate(keys):
        s = train[key].dropna()
        low, high = prep.lo[key], prep.hi[key]
        ax.plot([s.min(), s.max()], [y, y], color=LIGHT, lw=2)
        ax.plot([low, high], [y, y], color=BLUE, lw=7, solid_capstyle="round")
        ax.scatter([s.min(), s.max()], [y, y], s=34, color=RED, zorder=3)
        for v in [s.min(), s.max()]:
            ax.annotate(num(v, 2), (v, y), xytext=(0, 9), textcoords="offset points",
                        color=RED, ha="center", size=10, weight="bold")
    ax.set_yticks(range(len(keys)), [FORMULAS[k][2] for k in keys])
    ax.set_ylim(len(keys)-.7, -.65)
    ax.set_xticks([-10000, -1000, -100, -10, -1, 0, 1, 10, 100])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x, 0)))
    ax.margins(x=.08)
    grid(ax)
    finish(fig, "03_tails", "Khoảng giá trị trước và sau khi chặn hai đuôi",
           "Tập huấn luyện   •   Tỷ số dạng thập phân, trục log đối xứng   •   Cam là cực trị gốc, xanh đậm là P1–P99")


def sector(train):
    biggest = train.sic2.value_counts().head(8)
    grouped = [train.loc[train.sic2 == code, "roa"].dropna() for code in biggest.index]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.boxplot(grouped, orientation="horizontal", patch_artist=True, widths=.58, showfliers=False,
               boxprops={"facecolor": "#D1EBE9", "edgecolor": BLUE},
               whiskerprops={"color": BLUE}, capprops={"color": BLUE},
               medianprops={"color": RED, "linewidth": 2.7})
    ax.set_yticks(range(1, 9), [f"SIC {i:02}   (n = {n})" for i, n in biggest.items()])
    ax.axvline(0, color=SECOND, lw=.9, ls="--")
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left, right = ax.get_xlim()
    ax.set_xlim(left, right+.17*(right-left))
    for i, values in enumerate(grouped, 1):
        ax.text(right+.016*(right-left), i, num(values.median()*100, 2)+"%",
                weight="bold", va="center", color=RED)
    grid(ax)
    ax.invert_yaxis()
    finish(fig, "04_sector", "ROA của tám nhóm SIC đông nhất trên tập huấn luyện",
           "Số bên phải là trung vị   •   Hộp chứa 50% quan sát ở giữa, râu giới hạn trong 1,5 IQR   •   Ẩn các điểm ngoài râu")


def correlation(train):
    corr = train[MAIN].corr(method="spearman").values
    fig, ax = plt.subplots(figsize=(10.3, 6.4))
    cmap = LinearSegmentedColormap.from_list("signed", [RED, "#F7F9F9", BLUE])
    ax.imshow(corr, cmap=cmap, vmin=-1, vmax=1, aspect="auto")
    for (i, j), v in np.ndenumerate(corr):
        ax.text(j, i, num(v, 2), va="center", ha="center", fontsize=9,
                color="white" if abs(v) > .63 else INK)
    ax.set_xticks(range(len(MAIN)), LABELS, rotation=30, ha="right")
    ax.set_yticks(range(len(MAIN)), LABELS)
    ax.tick_params(length=0, pad=5)
    ax.spines[:].set_visible(False)
    finish(fig, "05_correlation", "Tương quan hạng Spearman giữa các tỷ số",
           "Tập huấn luyện, dùng từng cặp quan sát có đủ dữ liệu   •   Xanh là tương quan dương, cam là tương quan âm", top=.86)


def components(x, pca, labels):
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    ax.bar(pca.component, pca.explained, color=[BLUE]*2+[LIGHT]*(len(pca)-2), width=.62)
    ax.set_xticks(pca.component, [f"PC{i}" for i in pca.component])
    ax.set_yticks([])
    ax.set_ylim(0, pca.explained.max()*1.17)
    for i, v in zip(pca.component, pca.explained):
        ax.text(i, v+.008, num(100*v)+"%", ha="center", color=INK, size=10.5)
    grid(ax, "y")
    finish(fig, "06_pca", "Tỷ lệ phương sai giải thích bởi từng thành phần chính",
           "Tập huấn luyện sau chặn đuôi và chuẩn hóa   •   PC1 và PC2 cộng lại giải thích "
           +num(100*pca.cumulative.iloc[1], 2)+"% phương sai")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, color in zip(sorted(labels.unique()), [RED, BLUE, LIGHT, INK, "#CAA53E", "#6C548E", "#8CA64F"]):
        mask = labels.to_numpy() == i
        ax.scatter(*x[mask, :2].T, s=20, c=color, linewidths=0, alpha=.68, label=f"C{i}  (n = {mask.sum()})")
    for j, setter in enumerate([ax.set_xlabel, ax.set_ylabel]):
        setter(f"PC{j+1}  ({num(100*pca.explained.iloc[j])}%)")
    ax.legend(loc="upper right", frameon=True, edgecolor="white", markerscale=1.8)
    grid(ax, "both")
    finish(fig, "07_clusters", "Phân hoạch K-means trên mặt phẳng hai thành phần chính",
           "Mỗi điểm là một doanh nghiệp huấn luyện   •   K-means sử dụng cả 10 tỷ số")


def selection(table):
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    for (method, d), color in zip(table.groupby("method"), [RED, BLUE]):
        ax.plot(d.k, d.silhouette, "-o", lw=2, color=color, ms=7, label=method.replace("KMeans","K-means"))
        for row in d.itertuples():
            if not row.eligible:
                ax.scatter(row.k, row.silhouette, s=90, facecolor="white", edgecolor=color, linewidth=2, zorder=4)
            ax.annotate(num(row.silhouette, 3), (row.k, row.silhouette), xytext=(0, 12),
                        textcoords="offset points", ha="center", color=color, fontsize=10)
    ax.set_ylim(min(0, table.silhouette.min()-.04), table.silhouette.max()+.085)
    ax.set_xticks(sorted(table.k.unique()), [f"k = {k}" for k in sorted(table.k.unique())])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x)))
    ax.legend(ncols=2, loc="upper right", frameon=False)
    grid(ax, "y")
    finish(fig, "08_selection", "Silhouette trên tập xác thực theo số cụm",
           "Điểm rỗng đánh dấu phương án có cụm dưới 5% trên tập huấn luyện hoặc xác thực")


def sic():
    s = pd.read_csv(OUT / "sic_KMeans.csv").nlargest(10, "n").sort_values("entropy", ascending=False)
    fig, ax = plt.subplots(figsize=(9.8, 5.4))
    ax.barh(range(len(s)), s.C1/s.n, color=RED, height=.71)
    ax.barh(range(len(s)), s.C2/s.n, left=s.C1/s.n, color=BLUE, height=.71)
    for i, row in enumerate(s.itertuples()):
        pos = row.C1 / row.n
        if pos > .045:
            ax.text(pos/2, i, row.C1, va="center", ha="center", color="white", weight="bold")
        elif row.C1 > 0:
            ax.text(-.01, i, row.C1, va="center", ha="right", color=RED, weight="bold")
        ax.text((pos+1)/2, i, row.C2, va="center", ha="center", color="white", weight="bold")
    ax.set_yticks(range(len(s)), [f"SIC {i:02}" for i in s.sic2])
    ax.invert_yaxis()
    ax.set_xlim(-.045, 1)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    grid(ax)
    finish(fig, "09_sic", "Hai cụm K-means trong mười ngành có nhiều doanh nghiệp nhất",
           "Toàn mẫu phi tài chính   •   Cam là C1, xanh là C2   •   Độ dài biểu thị tỷ trọng, con số là số doanh nghiệp")


def profiles():
    p = pd.read_csv(OUT / "profiles.csv").query("method == 'KMeans'")
    keys = ["roa", "cfo_share", "cash_share", "leverage", "ppe_share"]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    y = np.arange(len(keys))
    ax.hlines(y, p[keys].min().values, p[keys].max().values, color=GRID, lw=4)
    for (_, row), color in zip(p.iterrows(), [RED, BLUE]):
        ax.scatter(row[keys].values, y, s=85, color=color, zorder=3)
        for i, k in enumerate(keys):
            side = 1 if row[k] == p[k].max() else -1
            ax.text(row[k]+side*.026, i, num(row[k]*100)+"%", color=color, weight="bold",
                    ha="left" if side>0 else "right", va="center")
    ax.set_yticks(y, [FORMULAS[k][2] for k in keys])
    ax.axvline(0, color=SECOND, lw=.8, ls="--")
    ax.margins(x=.16, y=.17)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    grid(ax)
    finish(fig, "10_profiles", "Trung vị năm tỷ số theo cụm K-means",
           f"Cam là C1 (n = {p.n.iloc[0]}), xanh là C2 (n = {p.n.iloc[1]})   •   Chỉ dùng tỷ số quan sát được trên toàn mẫu phi tài chính")


def draw(data, train, output, prep, coordinates, pca, selection_table):
    (OUT / "figures").mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "font.size": 11,
                         "xtick.color": SECOND, "ytick.color": SECOND, "axes.labelcolor": INK})
    coverage(data, train)
    tails(train, prep)
    sector(train)
    correlation(train)
    components(coordinates, pca, output.loc[train.index, "KMeans"])
    selection(selection_table)
    if output.KMeans.nunique() == 2:
        sic()
        profiles()
