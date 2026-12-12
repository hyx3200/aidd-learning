"""W5 Day 4a：特征选择 —— 删掉没用的特征，分数会不会变？

三个问题：
  1. 2048 位指纹里，有多少位在训练集上从来没出现过？
  2. 只保留随机森林认为重要的 Top-K 位，CV 会不会更好？
  3. 如果先在全量训练集上选好特征再做 CV，会发生什么？

纪律：选择器必须放进 pipeline，让每一折重新选择。
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import SelectFromModel, VarianceThreshold
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_validate
from sklearn.pipeline import make_pipeline

from aidd.descriptors import build_descriptors
from aidd.features import build_features

train = pd.read_csv("data/esol_train.csv")
Xf, y = build_features(train)
Xd, _ = build_descriptors(train)
XC = np.hstack([Xf, Xd])
print(f"训练集 {len(y)} 条 | 指纹 {Xf.shape[1]} 维 | 拼接后 {XC.shape[1]} 维\n")

kf = KFold(n_splits=5, shuffle=True, random_state=42)
ALPHA = 10.0    # Day 3 自测第 2 题：训练集 CV 显示 alpha=10 略优于 1
K = 256         # 想保留多少位特征


def cv_rmse(est, X):
    """同一套折、同一打分方式，返回 (均值, 标准差)。"""
    cv = cross_validate(est, X, y, cv=kf, scoring="neg_root_mean_squared_error")
    s = -cv["test_score"]
    return s.mean(), s.std()


# ---------- TODO 1: 常量特征过滤 ----------
# vt = VarianceThreshold(threshold=0.0)
# Xf_vt = vt.fit_transform(Xf)          # 去掉在训练集上恒为 0 或恒为 1 的位
vt = VarianceThreshold(threshold=0.0)
Xf_vt = vt.fit_transform(Xf)
print(f"VarianceThreshold: {Xf.shape[1]} -> {Xf_vt.shape[1]} 维"
      f"（删掉 {Xf.shape[1] - Xf_vt.shape[1]} 位）\n")


# ---------- TODO 2: 正确做法，选择器放进 pipeline ----------
pipe = make_pipeline(
    VarianceThreshold(0.0),
    SelectFromModel(
        RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1),
        max_features=K,
    ),
    Ridge(alpha=ALPHA),
)


# ---------- TODO 3: 错误示范，先在全量数据上选特征 ----------
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1).fit(XC, y)
idx = np.argsort(rf.feature_importances_)[::-1][:K]
XC_leak = XC[:, idx]


# ---------- 评估（已写好，不要改） ----------
# 注意：泄漏版只剩 K 列，和其他方案维度不同，这里只用于观察偏差方向
results = {
    "C 全量": cv_rmse(Ridge(alpha=ALPHA), XC),
    "C 去恒定位": cv_rmse(Ridge(alpha=ALPHA), np.hstack([Xf_vt, Xd])),
    "C 正确选择": cv_rmse(pipe, XC),
    "C 泄漏选择": cv_rmse(Ridge(alpha=ALPHA), XC_leak),
}

print(f"{'方案':<14}{'CV RMSE（均值 ± 标准差）':>26}")
for name, (m, s) in results.items():
    print(f"{name:<14}{f'{m:.4f} ± {s:.4f}':>26}")
