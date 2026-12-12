"""W5 Day 2：三种特征方案在单次划分上的对比（Ridge 线性模型）。

方案：
  A: Morgan 指纹 2048 维
  B: 12 个 RDKit 描述符
  C: 指纹 + 描述符 拼接

要回答的问题：
  1. B 维度只有 A 的约 1/170，指标会不会差很多？
  2. 缩放对哪一个方案影响最大？
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from aidd.descriptors import build_descriptors
from aidd.features import build_features

train = pd.read_csv("data/esol_train.csv")
test = pd.read_csv("data/esol_test.csv")

Xf_tr, y_tr = build_features(train)
Xf_te, y_te = build_features(test)
Xd_tr, y_tr_d = build_descriptors(train)
Xd_te, y_te_d = build_descriptors(test)

assert len(Xf_tr) == len(Xd_tr), "两个构造器丢弃的行数不一致"
assert np.allclose(y_tr, y_tr_d), "两个构造器丢弃的不是同一批行"

print(f"train: fp {Xf_tr.shape} / desc {Xd_tr.shape}")
print(f"test : fp {Xf_te.shape} / desc {Xd_te.shape}")
print()

schemes = {
    "A: fp": (Xf_tr, Xf_te),
    "B: desc": (Xd_tr, Xd_te),
    "C: fp+desc": (np.hstack([Xf_tr, Xd_tr]), np.hstack([Xf_te, Xd_te])),
}

rows = []
for name, (Xtr, Xte) in schemes.items():
    pipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    pipe.fit(Xtr, y_tr)
    pred = pipe.predict(Xte)
    rmse = root_mean_squared_error(y_te, pred)
    rows.append((name, Xtr.shape[1], rmse))

print(f"{'方案':<12}{'维度':>6}{'test RMSE':>12}")
for name, dim, rmse in rows:
    print(f"{name:<12}{dim:>6}{rmse:>12.4f}")