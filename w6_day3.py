"""W6 Day 3：树模型专项 —— 扩大网格、引入 boosting、三族配对检验。

要回答的问题：
  1. Day 2 的 RF 最优落在 max_depth=20 / min_samples_leaf=1 的边界，
     扩大网格后能再降多少？
  2. 换模型族（HistGradientBoosting）能不能继续降？
  3. RF 比 Ridge 好 0.13，这个差距是真实的还是噪声？

纪律：只用训练集，test 不动。三个模型共用同一个 kf，才能做配对检验。
"""

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import (
    GridSearchCV,
    KFold,
    RandomizedSearchCV,
    cross_validate,
)

from aidd.features import build_matrix

kf = KFold(n_splits=5, shuffle=True, random_state=42)
SCORING = "neg_root_mean_squared_error"

train = pd.read_csv("data/esol_train.csv")
X, y = build_matrix(train, "both")
print(f"X={X.shape}  y={len(y)}\n")


def per_fold(est, name):
    """用共享 kf 重跑一次，拿逐折 RMSE（配对检验的原料）。"""
    s = -cross_validate(est, X, y, cv=kf, scoring=SCORING)["test_score"]
    print(f"{name:<28} CV={s.mean():.4f} ± {s.std():.4f}")
    return s


# ---------- 模型 1：Ridge 基线（W5/W6 已确定的 alpha=10，不缩放）----------
ridge_scores = per_fold(Ridge(alpha=10.0), "Ridge(alpha=10)")

print()

# ---------- TODO 1：RF 扩大网格 ----------
rf = RandomForestRegressor(
    n_estimators=100, max_features=0.3, random_state=42, n_jobs=1
)
grid = GridSearchCV(
    rf,
    {
        "max_depth": [10, 20, 30, 40, None],
        "min_samples_leaf": [1, 2, 3, 5],
    },
    cv=kf,
    scoring=SCORING,
    return_train_score=True,
    n_jobs=1,
)
grid.fit(X, y)
print(f"RF  {len(grid.cv_results_['params'])} 组 | best={grid.best_params_}")
print(f"    best CV RMSE = {-grid.best_score_:.4f}")

# 用 best_estimator_，不要手工重建：
# best_params_ 只含搜索维度，构造时写死的 max_features=0.3 不在里面，
# 手工重建会退回默认值 max_features=1.0，静默换成另一个模型。
rf_scores = per_fold(grid.best_estimator_, "RF(best)")


# ---------- TODO 2：HistGradientBoosting ----------
hgb = HistGradientBoostingRegressor(random_state=42, early_stopping=False)
rand = RandomizedSearchCV(
    hgb,
    {
        "learning_rate": [0.03, 0.05, 0.1, 0.2],
        "max_leaf_nodes": [15, 31, 63],
        "l2_regularization": [0.0, 1.0, 10.0],
    },
    n_iter=12,
    random_state=42,
    cv=kf,
    scoring=SCORING,
    n_jobs=1,
)
rand.fit(X, y)
print(f"HistGB  {len(rand.cv_results_['params'])} 组 | best={rand.best_params_}")
print(f"       best CV RMSE = {-rand.best_score_:.4f}")

hgb_scores = per_fold(rand.best_estimator_, "HistGB(best)")


# ---------- TODO 3：三族配对检验 ----------
print("\n--- 三族配对 t 检验（RMSE 越小越好，t>0 表示 a 更差）---")
pairs = [
    ("RF",     "Ridge",  rf_scores,    ridge_scores),
    ("HistGB", "Ridge",  hgb_scores,   ridge_scores),
    ("HistGB", "RF",     hgb_scores,   rf_scores),
]
for name_a, name_b, a, b in pairs:
    res = stats.ttest_rel(a, b)
    d = (a - b).mean()
    print(f"{name_a:>7} - {name_b:<6}: 差={d:+.4f}  t={res.statistic:+.2f}  p={res.pvalue:.4g}")