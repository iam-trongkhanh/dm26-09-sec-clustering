"""So sánh cấu hình trên dev. SIC chỉ được dùng để đo mức trùng sau khi gán cụm."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import (adjusted_rand_score as ari, davies_bouldin_score,
                             normalized_mutual_info_score as nmi, silhouette_score)
from sklearn.mixture import GaussianMixture

from .prepare import SEED, Transform

METHODS = ("KMeans", "GMM")
PRIMARY = (True, "Standard")
GRID = range(2, 8)
MIN_SHARE = .05


def estimator(method, k):
    if method == "KMeans":
        return KMeans(n_clusters=k, init="k-means++", n_init=30, max_iter=500, random_state=SEED)
    if method == "GMM":
        # Đường chéo: ít tham số hơn ma trận đầy đủ, phù hợp cả nhóm tài chính nhỏ.
        return GaussianMixture(n_components=k, covariance_type="diag", reg_covar=1e-5,
                               n_init=10, max_iter=500, random_state=SEED)
    raise ValueError(method)


def internal(x, labels, k):
    sizes = np.bincount(labels, minlength=k)
    found = np.count_nonzero(sizes)
    ok = 1 < found < len(x)
    return dict(n=len(x), found=found, min_share=sizes.min()/len(x),
                silhouette=silhouette_score(x, labels) if ok else np.nan,
                db=davies_bouldin_score(x, labels) if ok else np.nan)


def external(sic2, labels):
    return dict(ari=ari(sic2, labels), nmi=nmi(sic2, labels))


def fit(train, dev, method, k, winsor=True, scale="Standard"):
    prep = Transform(winsor, scale).fit(train)
    xt, xd = prep.apply(train), prep.apply(dev)
    model = estimator(method, k).fit(xt)
    if not getattr(model, "converged_", True):
        raise RuntimeError("GMM chưa hội tụ.")
    lt, ld = model.predict(xt), model.predict(xd)
    return prep, model, ld, dict(method=method, k=k, winsor=winsor, scale=scale,
                                 train_min=np.bincount(lt, minlength=k).min()/len(lt),
                                 **internal(xd, ld, k))


def tune(train, dev, methods=METHODS):
    # Không đọc SIC hoặc bất kỳ quan sát test nào khi chọn k.
    rows, candidates, chosen = [], {}, {}
    for method in methods:
        for k in GRID:
            prep, model, labels, info = fit(train, dev, method, k, *PRIMARY)
            rows.append(info)
            candidates[method, k] = prep, model, labels
    grid = pd.DataFrame(rows)
    grid["smallest"] = grid[["train_min", "min_share"]].min(axis=1)
    grid["eligible"] = grid.smallest >= MIN_SHARE
    grid["chosen"] = False
    for method, subset in grid.groupby("method"):
        use = subset.loc[subset.eligible]
        # Dự phòng khi mọi k đều có cụm quá nhỏ: tối đa hóa tỷ trọng cụm nhỏ nhất.
        if use.empty:
            use = subset.loc[subset.smallest == subset.smallest.max()]
        best = use.sort_values(["silhouette", "db", "k"], ascending=[False, True, True]).index[0]
        grid.loc[best, "chosen"] = True
        k = int(grid.loc[best, "k"])
        chosen[method] = k, *candidates[method, k]
    return grid, chosen


def sensitivity(train, dev, sic2, chosen):
    """Giữ k, hàng và seed cố định. So phân hoạch với phương án chính bằng ARI."""
    rows = []
    for method, (k, _, _, ref) in chosen.items():
        for winsor in (True, False):
            for scale in ("Standard", "Robust"):
                _, _, labels, metrics = fit(train, dev, method, k, winsor, scale)
                rows.append(dict(**metrics, **external(sic2, labels), ari_ref=ari(ref, labels)))
    return pd.DataFrame(rows)


def stability(train, dev, chosen, repeats=20):
    rows = []
    # Cố định seed khởi tạo để đo riêng độ nhạy với thay đổi mẫu huấn luyện.
    for rep in range(1, repeats + 1):
        sample = train.sample(frac=.8, replace=False, random_state=SEED+rep)
        for method, (k, _, _, ref) in chosen.items():
            _, _, labels, _ = fit(sample, dev, method, k, *PRIMARY)
            rows.append(dict(rep=rep, method=method, k=k, ari_ref=ari(ref, labels)))
    values = pd.DataFrame(rows)
    summary = values.groupby("method").ari_ref.agg(["count", "mean", "std", "median", "min", "max"])
    return values, summary.reset_index()


def evaluate(heldout, sic2, chosen):
    """Chỉ gọi sau khi đã khóa hai cấu hình. Baseline hoán vị giữ đúng cỡ cụm."""
    rows = []
    for method, (k, prep, model, _) in chosen.items():
        x = prep.apply(heldout)
        labels = model.predict(x)
        rng = np.random.default_rng(SEED)
        for kind, y in [("fitted", labels), ("permuted", rng.permutation(labels))]:
            rows.append(dict(method=method, k=k, kind=kind, **internal(x, y, k), **external(sic2, y)))
    return pd.DataFrame(rows)


def industry_table(sic2, labels, k):
    table = pd.crosstab(sic2, labels).reindex(columns=range(1, k+1), fill_value=0)
    table.columns = [f"C{c}" for c in table.columns]
    proportions = table.div(table.sum(axis=1), axis=0)
    # H = 1 khi chia đều cho k cụm, H = 0 khi cùng một cụm. Bỏ qua p = 0.
    entropy = -(proportions * np.log(proportions.where(proportions > 0))).sum(axis=1) / np.log(k)
    table["n"] = table.sum(axis=1)
    table["entropy"] = entropy
    table["rankable"] = table.n >= 30
    return table.reset_index().sort_values(["rankable", "entropy", "n"], ascending=False)
