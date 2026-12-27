"""W6 Day 4：嵌套 CV + 学习曲线。

三个问题：
  1. HistGB 最优参数贴着网格边界，扩一格还能不能更低？
  2. 0.6419 这个数字有多少是"调参挑出来的乐观"？（嵌套 CV）
  3. 加数据还有没有用？（学习曲线）

纪律：
  - test 集全程不读
  - 嵌套 CV 的外层和内层必须是两个不同的切分器
"""

import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import GridSearchCV, KFold, learning_curve

from aidd.features import build_matrix

S = "neg_root_mean_squared_error"
kf = KFold(n_splits=5, shuffle=True, random_state=42)

train = pd.read_csv("data/esol_train.csv")
X, y = build_matrix(train, "both")
print(f"训练集 {X.shape}\n")

hgb = HistGradientBoostingRegressor(random_state=42, early_stopping=False)

# Day 3 的最优贴在两个边界：learning_rate=0.2(最大)、max_leaf_nodes=15(最小)
# 这里往两个方向各扩一格，l2 固定在 Day 3 的最优 1.0
GRID = {
    "learning_rate": [0.2, 0.3, 0.5],
    "max_leaf_nodes": [7, 10, 15],
}
N_COMBOS = 3 * 3

print("=" * 58)
print("任务 1：扩参网格")
print("=" * 58)

t0 = time.perf_counter()
grid = GridSearchCV(
    hgb, {**GRID, "l2_regularization": [1.0]},
    cv=kf, scoring=S, n_jobs=1,
)
grid.fit(X, y)
t_grid = time.perf_counter() - t0
inner_best = -grid.best_score_
print(f"{N_COMBOS} 组 x 5 折 = {N_COMBOS * 5} 次拟合，耗时 {t_grid:.1f}s")
print(f"best_params_ = {grid.best_params_}")
print(f"内层 CV RMSE = {inner_best:.4f}\n")

print("=" * 58)
print("任务 2：嵌套 CV（内层调参，外层评估）")
print("=" * 58)

outer = KFold(n_splits=5, shuffle=True, random_state=0)   # 与内层不同的 seed
inner = KFold(n_splits=4, shuffle=True, random_state=1)

nested = []
t0 = time.perf_counter()
for i, (tr, te) in enumerate(outer.split(X), 1):
    g = GridSearchCV(
        hgb, {**GRID, "l2_regularization": [1.0]},
        cv=inner, scoring=S, n_jobs=1,
    )
    g.fit(X[tr], y[tr])                  # ← 只在"外层训练折"上调参
    pred = g.predict(X[te])              # ← 用最优模型预测"外层测试折"
    score = root_mean_squared_error(y[te], pred)
    nested.append(score)
    print(f"  外层第 {i} 折：内层最优 {g.best_params_}  外层 RMSE={score:.4f}")

nested = np.array(nested)
print(f"耗时 {time.perf_counter() - t0:.1f}s")
print(f"外层 5 折: {np.round(nested, 4)}")
print(f"嵌套 CV 均值 = {nested.mean():.4f} +- {nested.std():.4f}")
print(f"与内层最优的偏差 = {nested.mean() - inner_best:+.4f}  （正数 = 内层偏乐观）\n")

print("=" * 58)
print("任务 3：学习曲线")
print("=" * 58)

# 固定用任务 1 找到的最优参数，避免"每个规模各自调参"带来的额外变量
best = grid.best_estimator_

sizes, tr_scores, va_scores = learning_curve(
    best, X, y,
    train_sizes=np.linspace(0.2, 1.0, 5),
    cv=kf, scoring=S, n_jobs=1,
    shuffle=True, random_state=42,
)

tr_m = -tr_scores.mean(axis=1)
tr_s = tr_scores.std(axis=1)            # std 不取负（std(-x)=std(x)）
va_m = -va_scores.mean(axis=1)
va_s = va_scores.std(axis=1)

for n, a, b in zip(sizes, tr_m, va_m):
    print(f"  训练 {n:>3} 条 | train={a:.4f}  val={b:.4f}  gap={b - a:+.4f}")

delta = va_m[-2] - va_m[-1]             # 最后一段验证 RMSE 的下降幅度
print(f"\n最后一段 val 下降 = {delta:.4f}")

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(sizes, tr_m, "o-", label="train")
ax.fill_between(sizes, tr_m - tr_s, tr_m + tr_s, alpha=0.15)
ax.plot(sizes, va_m, "s-", label="validation")
ax.fill_between(sizes, va_m - va_s, va_m + va_s, alpha=0.15)
ax.set_xlabel("training samples")
ax.set_ylabel("RMSE (logS)")
ax.set_title("Learning curve: HistGB on ESOL")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("data/learning_curve.png", dpi=150)
print("已保存 data/learning_curve.png")
