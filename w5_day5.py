"""W5 Day 5：汇总三种特征方案 × 两种预处理，产出对比表与对比图。

产出：
  data/feature_comparison.csv   6 行（3 方案 × 2 预处理）的 5 折 CV 结果
  data/feature_comparison.png   对比图（*.png 已在 .gitignore 中，不入库）

口径说明：
  - 所有指标来自训练集内的 5 折 CV，test 集不参与本脚本
  - 折法、模型、alpha 与 Day 3 完全一致（alpha=10 由 Day 3 自测的训练集扫描确定）
  - 同时输出每折分数，供配对 t 检验使用
"""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from aidd.descriptors import build_descriptors
from aidd.features import build_features

ALPHA = 10.0

train = pd.read_csv("data/esol_train.csv")
Xf, y = build_features(train)
Xd, _ = build_descriptors(train)
MATRICES = {
    "A_fp": Xf,
    "B_desc": Xd,
    "C_both": np.hstack([Xf, Xd]),
}
kf = KFold(n_splits=5, shuffle=True, random_state=42)


def per_fold_rmse(est, X):
    """返回 5 折各自的 RMSE（正数数组），供统计与配对检验使用。"""
    cv = cross_validate(est, X, y, cv=kf, scoring="neg_root_mean_squared_error")
    return -cv["test_score"]


rows = []
fold_scores = {}    # "方案|预处理" -> 5 折 RMSE 数组

# ---------- TODO 1 ----------
for feat, Xm in MATRICES.items():
    for prep, est in [
        ("scaled", make_pipeline(StandardScaler(), Ridge(alpha=ALPHA))),
        ("raw", Ridge(alpha=ALPHA)),
    ]:
        scores = per_fold_rmse(est, Xm)          # (5,) 正 RMSE
        fold_scores[f"{feat}|{prep}"] = scores
        rows.append({
            "scheme": feat,
            "dim": Xm.shape[1],
            "prep": prep,
            "rmse_mean": scores.mean(),
            "rmse_std": scores.std(),
        })


# ---------- TODO 2 ----------
df_table = pd.DataFrame(rows)
print(df_table.to_string(index=False))
df_table.to_csv("data/feature_comparison.csv", index=False)

# ---------- 与基线做配对 t 检验 ----------
BASE = "C_both|raw"
print(f"\n--- 配对 t 检验：各自 vs 基线 {BASE}（df=4，临界值 {stats.t.ppf(0.975, 4):.3f}）---")
# ---------- TODO 3 ----------
for name, s in fold_scores.items():
    if name == BASE:
        continue
    res = stats.ttest_rel(s, fold_scores[BASE])   # 配对：同一折索引对应同一数据切分
    print(f"{name:<14} t={res.statistic:+.3f}  p={res.pvalue:.4f}")

# ---------- 对比图（已写好，不要改） ----------
df_plot = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=(7, 3.8))
labels = [f'{s} / {p}' for s, p in zip(df_plot["scheme"], df_plot["prep"])]
colors = ["#4C72B0" if p == "raw" else "#DD8452" for p in df_plot["prep"]]
ax.barh(labels[::-1], df_plot["rmse_mean"][::-1],
        xerr=df_plot["rmse_std"][::-1], color=colors[::-1], alpha=0.85)
ax.axvline(df_plot["rmse_mean"].min(), ls="--", lw=1, color="gray")
ax.set_xlabel("CV RMSE (5-fold, lower is better)")
ax.set_title("Feature scheme vs preprocessing")
fig.tight_layout()
fig.savefig("data/feature_comparison.png", dpi=150)
print("\n已保存 data/feature_comparison.png")
