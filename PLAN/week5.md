# W5 计划：特征工程与交叉验证

> 归属：阶段二（机器学习）第 2 周
> 主题：在 W4 随机森林基线上，回答两个问题——**用什么特征**、**怎么可靠地比较**。
> 验收物：特征方案对比报告（交叉验证均值 + 结论），代码并入 `aidd`，测试全绿。

---

## 〇、本周与目标岗位的对应关系（Day 1 先看）

| 项 | 内容 |
|---|---|
| 岗位实际工作 | 两个方案到底哪个好？同一批数据做对照、给统计结论、说清局限 |
| 对应技能 | `cross_validate`、`KFold`、`ttest_rel`、特征选择、泄漏识别 |
| JD 用语 | "统计学、数学相关专业优先"；面试高频"你怎么证明 A 比 B 好" |
| 前置要求 | 假设检验、p 值、置信区间（本周在对话中补） |
| 这周最值钱的产出 | 别人报一个数字，你能报"差 0.12，配对 t=3.64，p=0.02，CI [0.03, 0.22]" |

完整对照见 [job_mapping.md](job_mapping.md#w5--方案对比与统计检验)。

## 0. 起点与终点

**起点（W4 已完成）**

- 数据：ESOL，1117 条，train 893 / test 224
- 基线：Morgan 指纹 2048 位 int8 + `RandomForestRegressor(100)`
- 单次划分结果：测试 RMSE 1.0829、R² 0.7231
- 已知问题：单次划分波动约 ±0.01，无法可靠比较超参/特征

**终点（W5 验收）**

- 至少 3 种特征方案，用**同一套交叉验证**比较，给出均值 ± 标准差
- 结论能回答：指纹够不够用？加描述符有没有收益？哪些特征可以删？
- `train.py` 支持 `--features` 切换方案，`data/feature_comparison.csv` 有完整对比
- `pytest -q` 全绿（现有 18 个 + 新增 ≥ 4 个）

---

## 1. 五天节奏

| 天 | 主题 | 核心内容 | 产物 | 验收 |
|---|---|---|---|---|
| Day 1 | 描述符特征 | RDKit 描述符批量计算、异常值处理、与指纹对比单次指标 | `aidd/descriptors.py` | 描述符矩阵形状正确、无 NaN/inf |
| Day 2 | 特征拼接与缩放 | `np.hstack` 拼接、`StandardScaler`、线性模型对照 | `w5_day2.py` | 三种方案单次 RMSE 表 |
| Day 3 | 交叉验证 | `KFold` + `cross_validate`，均值/标准差取代单次结果 | `w5_day3.py` 输出表 | 三方案 CV 均值与标准差 |
| Day 4 | 特征选择与工程化 | `VarianceThreshold`、按重要性筛选、`train.py --features` | `aidd/features.py` 扩展 + CLI | 一条命令切换方案、跑通 |
| Day 5 | 报告与交付 | 对比报告、图、测试补充、README/notes、提交 | `data/feature_comparison.csv` + 报告 | 测试全绿、结论可口述 |

建议投入：每天 1.5 小时；Day 5 可压缩到 1 小时。

---

## 2. 每日拆解

### Day 1 描述符特征（约 1.5 h）

**知识点**

- 描述符 vs 指纹：一个是**可解释的少数连续量**（Mw、LogP、TPSA、HBD、HBA、RotatableBonds、RingCount…），一个是**高维稀疏 0/1**
- 描述符的尺度差异巨大（Mw ~ 500，LogP ~ 5），树模型不敏感，线性模型必须缩放
- `Descriptors.TPSA`、`MolNumRotatableBonds`、`CalcNumRings` 等新接口
- `np.isfinite` / `np.nan_to_num` 处理异常值

**步骤**

1. 新建 `aidd/descriptors.py`，定义 `DESCRIPTOR_FUNCS` 字典（名称 → 函数）
2. 实现 `descriptors_for_smiles(smiles) -> np.ndarray | None`
3. 实现 `build_descriptors(df, col="smiles_std") -> (X, y)`，形状 `(n, ~12)`
4. 打印 `X.shape`、`X.dtype`、逐列 `min/max`，确认无 `nan`/`inf`

**验收命令**

```powershell
conda run --no-capture-output -n aidd python -c "import pandas as pd; from aidd.descriptors import build_descriptors; X,y=build_descriptors(pd.read_csv('data/esol_train.csv')); import numpy as np; print(X.shape, np.isfinite(X).all())"
```

期望：`(893, 12) True`（列数以实际实现为准）

**常见坑**

- `Descriptors.MolWt` 对 `None` 会崩，必须先判空
- 个别描述符可能返回 `nan`，要统一处理，而不是让它进入模型

### Day 2 拼接与缩放（约 1.5 h）

**知识点**

- `np.hstack([fp, desc])`：列方向拼接，要求行数一致
- `StandardScaler`：`fit` 只在训练集上做，`transform` 测试集，**不能对全量 fit**（数据泄漏）
- `Ridge` / `LinearRegression`：用来检验"缩放是否必要"的对照模型

**三种方案**

| 方案 | 特征 | 维度 |
|---|---|---|
| A：fp | Morgan 2048 | 2048 |
| B：desc | 描述符 | ~12 |
| C：fp+desc | 拼接 | ~2060 |

**验收**

- 三种方案在 train/test 单次划分上的 RMSE 表
- 至少能解释：为什么 B 的维度低得多，指标却可能不差太多

### Day 3 交叉验证（约 1.5 h）

**知识点**

- 单次划分的问题：±0.01 波动，无法判断差异是否真实
- `KFold(n_splits=5, shuffle=True, random_state=42)`
- `cross_val_score(estimator, X, y, cv=kf, scoring="neg_root_mean_squared_error")`：注意**输出是负数**
- `cross_validate(..., return_train_score=True)`：一次拿到训练/验证/耗时

**做法**

```python
scores = cross_val_score(model, X, y, cv=kf,
                         scoring="neg_root_mean_squared_error")
rmse = -scores          # 取负还原
print(f"{rmse.mean():.4f} ± {rmse.std():.4f}")
```

**验收**

- 三方案各输出 `均值 ± 标准差`
- 结论必须基于均值差与标准差的关系：差值小于 2×标准差时，不能宣称更优

**常见坑**

- 忘记取负，得出负 RMSE
- 在 CV 外先做了全量标准化 → 泄漏
- `shuffle=True` 但没固定 `random_state` → 不可复现

### Day 4 特征选择与工程化（约 1.5 h）

**知识点**

- `VarianceThreshold(threshold=0)`：删掉恒为 0 的指纹位（ESOL 只有 1117 条，大量位从未出现）
- 重要性筛选：`model.feature_importances_`，取 Top-K 或累计 95%
- 参数化：`train.py --features {fp,desc,both}`，`aidd/features.py` 提供统一入口 `build_matrix(df, scheme)`

**验收**

```powershell
conda run --no-capture-output -n aidd python train.py --features desc
conda run --no-capture-output -n aidd python train.py --features both
```

- 两条命令都跑通，`data/metrics.csv` 随方案变化
- 记录"删掉恒 0 位后维度从 2048 降到多少"

### Day 5 报告与交付（约 1 h）

**产出**

1. `data/feature_comparison.csv`：方案 × (CV 均值, CV 标准差, 单次 test RMSE, 维度, 训练耗时)
2. 一张对比图：三种方案的 CV RMSE 箱线图或误差棒图
3. `notes/week5.md`：完成度、结论、踩坑、3 个口述题
4. `notes/week5_functions.md`：本周新函数速查（`cross_val_score`、`KFold`、`StandardScaler`、`hstack`、`VarianceThreshold` 等）
5. 更新 README（W5 段）与 `STATUS.md`

**口述题**

1. 为什么交叉验证比单次划分更可信？它仍有什局限？
2. 描述符和指纹各自适合什么场景？为什么"维度高"不等于"效果好"？
3. 标准化为什么只能在训练集上 `fit`？泄漏会怎样高估指标？

---

## 3. 新函数清单（供周末速查表）

| 库 | 函数/类 | 首次使用 |
|---|---|---|
| RDKit | `Descriptors.TPSA`、`Descriptors.MolNumRotatableBonds`、`Descriptors.CalcNumRings`、`Descriptors.CalcNumAromaticRings` | Day 1 |
| numpy | `np.hstack`、`np.isfinite`、`np.nan_to_num` | Day 1–2 |
| sklearn | `StandardScaler`、`Ridge` | Day 2 |
| sklearn | `KFold`、`cross_val_score`、`cross_validate` | Day 3 |
| sklearn | `VarianceThreshold`、`SelectFromModel` | Day 4 |
| matplotlib | 误差棒/箱线图（`ax.bar` + `yerr`、`ax.boxplot`） | Day 5 |

---

## 4. 风险与边界

- **样本量小**：1117 条，5 折每折约 223 条验证，CV 标准差可能仍有 0.05 量级，结论要谨慎
- **不做的事**：scaffold split 留到 W8（GNN 对比）；超参网格搜索留到 W6；不引入新数据集
- **纪律**：先跑通再优化；每个结论都要有可复现命令和产物支撑
- **时间不够的最小路径**：Day 1 → Day 3 → Day 5（跳过缩放与特征选择），仍能产出对比报告

---

## 5. 本周验收清单

- [ ] `aidd/descriptors.py` 可用，输出无 NaN/inf
- [ ] 三种特征方案在同一 CV 下完成对比
- [ ] `train.py --features` 支持三种方案
- [ ] `data/feature_comparison.csv` 生成，含均值与标准差
- [ ] `pytest -q` 全绿（≥ 22 passed）
- [ ] `notes/week5.md` 与 `notes/week5_functions.md` 完成
- [ ] README 与 STATUS 更新，代码推送 GitHub
