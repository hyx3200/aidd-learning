"""W6 Day 2：多参数网格、随机搜索与计算成本。

三个问题：
  1. "是否缩放"能不能直接当成一个网格参数？（能，用 "passthrough"）
  2. 网格大小怎么算？为什么不能对 RF 暴力全扫？
  3. RandomizedSearchCV 和 GridSearchCV 的差别在哪？

纪律：只用训练集，test 不动。所有实验共用同一个 kf。
"""

import time

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from aidd.features import build_matrix

ALPHA_GRID = [0.1, 1.0, 10.0, 100.0, 1000.0]
kf = KFold(n_splits=5, shuffle=True, random_state=42)
SCORING = "neg_root_mean_squared_error"

train = pd.read_csv("data/esol_train.csv")
X, y = build_matrix(train, "both")
print(f"X={X.shape}  y={len(y)}\n")


def report(name, search, seconds, n_candidates):
    """打印最优结果 + 成本，并返回 cv_results_ 表。"""
    print(f"--- {name} ---")
    print(f"候选组数 {n_candidates} | 折数 5 | 拟合次数 {n_candidates * 5}")
    print(f"耗时 {seconds:.1f}s | 单次拟合均时 {seconds / (n_candidates * 5):.2f}s")
    print(f"best_params_ = {search.best_params_}")
    print(f"best CV RMSE = {-search.best_score_:.4f}\n")
    return pd.DataFrame(search.cv_results_)


# ---------- 实验 1：Ridge 二维网格（alpha × 是否缩放）----------
# 关键技巧：把缩放器本身当成一个网格参数。
#   "scaler": [StandardScaler(), "passthrough"]
# "passthrough" 是 sklearn 的特殊字符串，表示"这一步什么都不做"。
# 这样一次搜索就能公平比较"缩放 / 不缩放"，不用写两个脚本。
pipe = make_pipeline(StandardScaler(), Ridge())

# TODO 1：构造 GridSearchCV 并 fit
#   param_grid = {
#       "standardscaler": [StandardScaler(), "passthrough"],
#       "ridge__alpha": ALPHA_GRID,
#   }
#   注意：make_pipeline 的自动步名是 standardscaler / ridge（类名小写）
t0 = time.perf_counter()
grid = GridSearchCV(
    pipe,
    param_grid={
        "standardscaler": [StandardScaler(), "passthrough"],
        "ridge__alpha": ALPHA_GRID,
    },
    cv=kf,
    scoring=SCORING,
    return_train_score=True,
    n_jobs=1,
)
grid.fit(X, y)
grid_seconds = time.perf_counter() - t0

report("Ridge 二维网格（alpha × 缩放）", grid, grid_seconds, 10)

# ---------- 实验 2：cv_results_ 转表，看前 5 名 ----------
# TODO 2：把 grid.cv_results_ 转成 DataFrame，保留
#   param_standardscaler / param_ridge__alpha / mean_test_score / std_test_score /
#   rank_test_score / mean_train_score
#   只把两个 mean_*_score 取负（std 不取负！Day 1 的教训）
#   按 rank_test_score 升序打印前 5 行
cv_df = pd.DataFrame(grid.cv_results_)
cols = ["param_standardscaler", "param_ridge__alpha", "mean_test_score",
        "std_test_score", "rank_test_score", "mean_train_score"]
cv_df = cv_df[cols].copy()
cv_df["mean_test_score"] = -cv_df["mean_test_score"]
cv_df["mean_train_score"] = -cv_df["mean_train_score"]
# std 不取负
cv_df = cv_df.sort_values("rank_test_score")
print(cv_df.head().to_string(index=False))
print()

# ---------- 实验 3：RF 随机搜索 ----------
# param_distributions 里写"候选列表"，随机搜索会从中均匀抽取。
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1)
rf_distributions = {
    "max_depth": [None, 5, 10, 20],
    "min_samples_leaf": [1, 3, 5, 10],
    "max_features": ["sqrt", 0.3, 1.0],
}

# TODO 3：构造 RandomizedSearchCV 并 fit
#   n_iter=10, random_state=42, cv=kf, scoring=SCORING, n_jobs=1
#   同时用 time.perf_counter() 计时
#   提示：RF 慢，n_jobs 保持 1，不要开 -1（内存风险）
t0 = time.perf_counter()
rand = RandomizedSearchCV(
    rf,
    rf_distributions,
    n_iter=10,
    random_state=42,
    cv=kf,
    scoring=SCORING,
    n_jobs=1,
)
rand.fit(X, y)
rf_seconds = time.perf_counter() - t0
report("RF 随机搜索", rand, rf_seconds, 10)

# ---------- 成本对照表（已写好）----------
print("--- 成本对照 ---")
print(f"Ridge 网格：10 组 × 5 折 = 50 次拟合，{grid_seconds:.1f}s")
print(f"RF   随机：10 组 × 5 折 = 50 次拟合，{rf_seconds:.1f}s")
print(f"同样 50 次拟合，RF 是 Ridge 的 {rf_seconds / max(grid_seconds, 1e-9):.0f} 倍")
