"""Chạy từ gốc dự án với python -m src.analysis.pipeline."""
import argparse

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits

from .models import METHODS, evaluate, external, industry_table, sensitivity, stability, tune
from .prepare import AMOUNTS, FIN, MAIN, OUT, flag_outliers, read_companies, save, select


def quality(d, sample, train, prep):
    count = d[AMOUNTS].notna().sum(axis=1)
    save(count.value_counts().sort_index().rename_axis("n_items").reset_index(name="n"),
         "item_counts.csv")
    save(pd.DataFrame({"item": AMOUNTS, "observed": d[AMOUNTS].count().values,
                       "coverage": d[AMOUNTS].notna().mean().values}), "item_coverage.csv")
    stats = train.describe().T
    stats["missing"] = len(train) - stats["count"]
    stats["p01"], stats["p99"] = prep.lo, prep.hi
    stats["clipped"] = ((train < prep.lo) | (train > prep.hi)).sum()
    stats["winsor_std"] = prep.clean(train).std()
    save(stats.rename_axis("ratio").reset_index(), "ratio_quality_train.csv")
    save(train.corr(method="spearman").rename_axis("ratio").reset_index(), "correlation_train.csv")
    save(sample.groupby(["split", "available"]).size().reset_index(name="n"), "completeness.csv")
    denominators = []
    for col in ("revenue", "equity", "liabilities_current"):
        stats = sample[col]
        # Chi tiết tách riêng các mẫu số bằng 0, âm và không khai báo.
        denominators.append({"denominator": col, "zero": stats.eq(0).sum(), "negative": stats.lt(0).sum(),
               "missing": stats.isna().sum(), "positive": stats.gt(0).sum()})
    save(pd.DataFrame(denominators), "denominators.csv")


def pca_train(x, cols):
    # PCA chỉ phục vụ hình minh họa. Mô hình dùng toàn bộ tỷ số.
    pca = PCA(svd_solver="full").fit(x)
    table = pd.DataFrame(pca.components_, columns=cols)
    table.insert(0, "component", np.arange(1, len(table)+1))
    table.insert(1, "explained", pca.explained_variance_ratio_)
    table.insert(2, "cumulative", np.cumsum(pca.explained_variance_ratio_))
    save(table, "pca_train.csv")
    return pca.transform(x), table


def describe_clusters(a, cols, chosen, prefix):
    output = a[["cik", "adsh", "name", "sic", "sic2", "period", "split", "available"] + cols].copy()
    scores, profiles, examples = [], [], []
    for method, (k, prep, model, _) in chosen.items():
        x = prep.apply(a[cols])
        # Đánh số theo ROA trung vị trên train, từ thấp tới cao, không đổi phân hoạch.
        raw = pd.Series(model.predict(x), index=a.index)
        ordering = a.loc[a.split == "train"].groupby(raw).roa.median().sort_values().index
        mapping = {old: i+1 for i, old in enumerate(ordering)}
        labels = raw.map(mapping).astype(int)
        output[method] = labels
        save(industry_table(a.sic2, labels, k), f"{prefix}sic_{method}.csv")
        scores.append(dict(method=method, k=k, n=len(a), **external(a.sic2, labels)))
        for cluster, group in a.groupby(labels):
            # Trung vị tính từ tỷ số đo được. Không lấy giá trị điền thay làm quan sát.
            row = dict(method=method, cluster=cluster, n=len(group), share=len(group)/len(a))
            profiles.append(dict(**row, **group[cols].median().to_dict()))
            if method == "KMeans":
                distance = model.transform(prep.apply(group[cols]))
                nearest = group.iloc[distance[:, int(raw.loc[group.index[0]])].argmin()]
                examples.append(dict(cluster=cluster, **nearest[["name", "cik", "sic2"] + cols].to_dict()))
    save(output, f"{prefix}assignments.csv")
    save(pd.DataFrame(scores), f"{prefix}all_scores.csv")
    save(pd.DataFrame(profiles), f"{prefix}profiles.csv")
    save(pd.DataFrame(examples), f"{prefix}examples.csv")
    return output


def run_group(data, financial, development_only):
    cols, prefix = (FIN, "fin_") if financial else (MAIN, "")
    a, flow = select(data, financial)
    save(flow, f"{prefix}flow.csv")
    save(a.split.value_counts().rename_axis("split").reset_index(name="n"), f"{prefix}split.csv")
    train, dev, test = [a.loc[a.split == s] for s in ("train", "dev", "test")]
    grid, chosen = tune(train[cols], dev[cols], ("KMeans",) if financial else METHODS)
    save(grid, f"{prefix}selection_dev.csv")
    print(prefix or "main", grid.loc[grid.chosen, ["method", "k", "silhouette", "db", "smallest"]])
    if not financial:
        prep = chosen["KMeans"][1]
        quality(data, a, train[cols], prep)
        coordinates, pca = pca_train(prep.apply(train[cols]), cols)
        save(sensitivity(train[cols], dev[cols], dev.sic2, chosen), "sensitivity_dev.csv")
        values, summary = stability(train[cols], dev[cols], chosen)
        save(values, "stability_runs.csv")
        save(summary, "stability_dev.csv")
    if development_only:
        return
    scores = evaluate(test[cols], test.sic2, chosen)
    save(scores, f"{prefix}test.csv")
    output = describe_clusters(a, cols, chosen, prefix)
    if not financial:
        return data, train, output, prep, coordinates, pca, grid


def main(development_only=False):
    data = read_companies()
    flag_outliers(select(data)[0])
    with threadpool_limits(limits=1):
        figures = run_group(data, False, development_only)
        run_group(data, True, development_only)
        if not development_only:
            from .charts import draw
            draw(*figures)
    print("Đã ghi", OUT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev-only", action="store_true", help="Dừng trước đánh giá test")
    main(parser.parse_args().dev_only)
