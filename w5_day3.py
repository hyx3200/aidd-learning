"""W5 Day 3：用 5 折交叉验证在训练集内比较方案。

为什么必须做这步：
  Day 2 是拿 test 集挑"缩放 / 不缩放"的，这违反纪律。
  正确做法：所有选择只在训练集内用 CV 完成，test 只在最后报一次。

做法：
  3 种特征 × 2 种预处理 = 6 个组合，各跑 5 折，输出 均值 ± 标准差。
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from aidd.descriptors import build_descriptors
from aidd.features import build_features

train = pd.read_csv("data/esol_train.csv")

Xf, y = build_features(train)
Xd, y_d = build_descriptors(train)
assert np.allclose(y, y_d), "两个构造器丢弃的不是同一批行"
print(f"训练集 {Xf.shape[0]} 条 | 指纹 {Xf.shape[1]} 维 | 描述符 {Xd.shape[1]} 维\n")

MATRICES = {
    "A: fp": Xf,
    "B: desc": Xd,
    "C: both": np.hstack([Xf, Xd]),
}

kf = KFold(n_splits=5, shuffle=True, random_state=42)

rows = []
for feat, Xm in MATRICES.items():
    for prep, est in [
        ("scaled", make_pipeline(StandardScaler(), Ridge(alpha=1.0))),
        ("raw", Ridge(alpha=1.0)),
    ]:
        cv = cross_validate(
            est, Xm, y, cv=kf,
            scoring="neg_root_mean_squared_error",
            return_train_score=True,
        )
        rmse = -cv["test_score"]
        rows.append((f"{feat} / {prep}", Xm.shape[1], rmse.mean(), rmse.std()))

print(f"{'方案':<20}{'维度':>6}{'CV RMSE（均值 ± 标准差）':>26}")
for name, dim, mean_, std_ in rows:
    print(f"{name:<20}{dim:>6}{f'{mean_:.4f} ± {std_:.4f}':>26}")