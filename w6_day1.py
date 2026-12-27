"""W6 Day 1：调参纪律 + 单参数网格。

目标：用 GridSearchCV 扫 Ridge 的 alpha，复现 W5 的结论（alpha=10, CV ≈ 0.7937）。
要确认的三件事：
  1. GridSearchCV 就是"手工 for 循环 + 记录结果"的封装，没有黑魔法
  2. best_score_ 带 neg_ 前缀，是负数；忘取负会误判
  3. cv_results_ 里能看到每一组参数的逐折分数

纪律：test 集整周不动，全部实验只在训练集内做 CV。
"""

import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, cross_validate

from aidd.features import build_matrix

ALPHA_GRID = [0.1, 1.0, 10.0, 100.0, 1000.0]

kf = KFold(n_splits=5, shuffle=True, random_state=42)

train = pd.read_csv("data/esol_train.csv")
X, y = build_matrix(train, "both")  # C 方案：指纹 + 描述符，不缩放
print(f"X={X.shape}  y={len(y)}\n")

# ---------- 1. GridSearchCV ----------
search = GridSearchCV(
    Ridge(),                      # 注意：传裸 Ridge，所以参数名是 "alpha"
    {"alpha": ALPHA_GRID},
    cv=kf,
    scoring="neg_root_mean_squared_error",
    return_train_score=True,
    n_jobs=1,                     # 本机内存紧张，不开并行
)

# TODO 1：训练 search（一行）
search.fit(X, y)

print(f"best_params_ = {search.best_params_}")
print(f"best_score_  = {search.best_score_:.4f}    <- 这是负数")

# ---------- TODO 2 ----------
best_rmse = -search.best_score_
print(f"best CV RMSE = {best_rmse:.4f}")

# ---------- 2. cv_results_ 转表 ----------
# ---------- TODO 3 ----------
cv_df = pd.DataFrame(search.cv_results_)
cols = ["param_alpha", "mean_test_score", "std_test_score",
        "rank_test_score", "mean_train_score"]
cv_df = cv_df[cols].copy()
# 只有"均值"类分数需要取负；std 是标准差，本来就不是负数，取负反而错了
for c in ["mean_test_score", "mean_train_score"]:
    cv_df[c] = -cv_df[c]
cv_df = cv_df.rename(columns={
    "mean_test_score": "mean_test_rmse",
    "std_test_score": "std_test_rmse",
    "mean_train_score": "mean_train_rmse",
})
cv_df = cv_df.sort_values("rank_test_score")
print(cv_df.head())

# ---------- 3. 与手工循环对照（已写好，不需要改）----------
print("\n--- 手工 cross_validate 对照（应完全一致）---")
for a in ALPHA_GRID:
    cv = cross_validate(
        Ridge(alpha=a), X, y, cv=kf, scoring="neg_root_mean_squared_error"
    )
    s = -cv["test_score"]
    print(f"alpha={a:<8} CV={s.mean():.4f} ± {s.std():.4f}")
