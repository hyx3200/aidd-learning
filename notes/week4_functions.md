# 第四周函数速查与深度复习手册

> 归属：W4（机器学习基线）总结
> 覆盖范围：W4 首次使用的库与函数——`sklearn`、`joblib`、`matplotlib`，以及 `RDKit`/`numpy`/`pandas`/`pytest` 中本周新增的接口。
> 使用方式：写代码查 §1；复习看 §2；搞混了看 §3；自测做 §4；验收对 §5。

---

## 0. 函数地图

W4 只做一件事：**SMILES → 特征矩阵 → 模型 → 指标 → 产物**。

```
data/esol_train.csv (893 × 10)
      │  pd.read_csv
      ▼
  DataFrame ──build_features(df)──► X (893, 2048) int8 ，y (893,) float
      │                                   │
      │  Chem.MolFromSmiles               │
      │  rdFingerprintGenerator.GetMorganGenerator(...).GetFingerprint(mol)
      │  DataStructs.ConvertToNumpyArray(fp, arr)   ← 就地填充
      │  np.vstack(fps).astype(np.int8)
      │  Series.to_numpy(dtype=float)
      ▼
RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
      │  fit(X_train, y_train)  →  predict(X_test)
      ▼
root_mean_squared_error / mean_absolute_error / r2_score   （参数永远是 y_true, y_pred）
      │
      ├── joblib.dump(model, "models/rf.joblib", compress=3)
      ├── pd.DataFrame(rows).to_csv("data/metrics.csv", index=False)
      └── matplotlib：fig, ax = plt.subplots() → ax.scatter → fig.savefig
```

一句话记住：**`fit` 吃训练集，`predict` 吃测试集，指标函数第一个参数永远是真实值。**

---

## 1. 速查表（写代码时只看这一节）

### 1.1 数据划分（W4 Day 1）

| 函数 | 关键参数 | 返回 | 本项目用法 |
|---|---|---|---|
| `train_test_split(*arrays, test_size, train_size, random_state, shuffle=True, stratify=None)` | `test_size=0.2` 测试占比；`random_state` 固定划分 | `list`，按传入顺序返回各数组的切分 | `X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)` |

注：本项目实际是按行切 DataFrame（1117 → 893/224），效果等价；用 DataFrame 切分能保留所有列。

### 1.2 特征化（W4 Day 2、Day 4）

| 函数 | 关键参数 | 返回 | 备注 |
|---|---|---|---|
| `rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)` | `radius` 邻居层数；`fpSize` 位数 | 生成器对象 | **建一次复用**，不要每次调用新建 |
| `gen.GetFingerprint(mol)` | `mol` 为 RDKit Mol | `ExplicitBitVect` | 位数与 `fpSize` 一致 |
| `DataStructs.ConvertToNumpyArray(fp, arr)` | `arr` 需预分配、长度等于位数 | `None`（就地填充） | **不要接返回值**，接了就是 `None` |
| `np.zeros((2048,), dtype=np.int8)` | `shape`、`dtype` | 指定类型数组 | 默认 `float64`，显式写 `int8` |
| `np.vstack(list_of_arrays)` | 各数组列数须一致 | 二维数组 `(n, 2048)` | 空列表会抛 `ValueError`，需兜底 |
| `ndarray.astype(dtype)` | 目标类型 | 新数组（默认 `copy=True`） | 浮点转整型是**截断**不是四舍五入 |
| `np.empty(shape, dtype)` | — | 未初始化数组 | 有垃圾值，读完前必须写 |
| `Series.to_numpy(dtype=float)` | `dtype`、`copy` | `np.ndarray` | 回归标签必须数值型 |
| `mol.GetNumAtoms()` | — | `int` | 判空分子：`MolFromSmiles("")` 返回 0 原子对象而不是 `None` |

### 1.3 模型（W4 Day 2）

| 方法/属性 | 关键参数 | 说明 |
|---|---|---|
| `RandomForestRegressor(n_estimators=100, max_depth=None, min_samples_leaf=1, random_state=None, n_jobs=None)` | `n_estimators` 树数；`n_jobs=-1` 用满核 | 回归森林，输出连续值 |
| `model.fit(X, y)` | `X` 二维、`y` 一维 | 返回模型自身，可链式写 |
| `model.predict(X)` | `X` 二维 | 返回 `(n,)` 数组 |
| `model.n_estimators` | — | 树的数量（读取用） |
| `model.feature_importances_` | — | 每个特征的重要度，长度 2048 |
| `model.oob_score_` | 需构造时 `oob_score=True` | 袋外分数，不划分测试集也能看泛化 |

### 1.4 指标（W4 Day 3）

| 函数 | 参数 | 量纲 | 含义 |
|---|---|---|---|
| `root_mean_squared_error(y_true, y_pred)` | 均为 `(n,)` | 同 y | 对大误差敏感，主指标 |
| `mean_absolute_error(y_true, y_pred)` | 同上 | 同 y | 对异常值不敏感 |
| `r2_score(y_true, y_pred)` | 同上 | 无量纲 | 1 完美，0 等于猜均值，<0 更差 |

**参数顺序永远是 `(y_true, y_pred)`**。`mean_squared_error(..., squared=False)` 在 sklearn 1.7 已移除。

### 1.5 持久化（W4 Day 4）

| 函数 | 关键参数 | 说明 |
|---|---|---|
| `joblib.dump(value, filename, compress=0)` | `compress=3` 折中 | 写文件，返回文件名列表 |
| `joblib.load(filename)` | — | 读回对象；本质是反序列化，勿加载陌生文件 |

### 1.6 画图（W4 Day 3）

| 函数 | 关键参数 | 说明 |
|---|---|---|
| `matplotlib.use("Agg")` | — | 无界面后端，**必须在 `import pyplot` 之前** |
| `plt.subplots(nrows=1, ncols=1, figsize=(6, 6))` | `figsize` 英寸 | 返回 `(fig, ax)` |
| `ax.scatter(x, y, s=10, alpha=0.6)` | `s` 点大小；`alpha` 透明度 | 两组数据长度必须相同 |
| `ax.plot([lo, hi], [lo, hi], "r--")` | 格式串 | 画 y=x 参考线 |
| `ax.set_xlabel / set_ylabel / set_title` | 字符串 | 中文易缺字体，用英文最稳 |
| `fig.savefig(path, dpi=150, bbox_inches="tight")` | `dpi`、裁边 | 只 `plot` 不 `savefig` 不会留下文件 |
| `plt.close(fig)` | — | 连续画图必须关，防内存累积 |

### 1.7 数组比较与测试辅助（W4 Day 5）

| 函数 | 用途 | 注意 |
|---|---|---|
| `np.unique(arr)` | 去重排序后的取值 | 测试里断言"只有 0/1" |
| `np.array_equal(a, b)` | 逐位完全相等 | 只适合整数/字符串 |
| `np.allclose(a, b, rtol=1e-5, atol=1e-8)` | 浮点近似相等 | 模型存取往返用这个 |
| `np.testing.assert_array_equal(a, b)` | 数组断言，失败给差异 | 整数、标签用它 |
| `np.testing.assert_allclose(a, b, rtol, atol)` | 浮点数组断言 | 预测值对比用它 |
| `pytest.approx(expected, rel=1e-6, abs=None)` | 标量近似断言 | `assert rmse == pytest.approx(0.0, abs=1e-12)` |
| `tmp_path` 夹具 | 每个用例独立临时目录 | 参数名必须写 `tmp_path` |

---

## 2. 深度复习（重点函数逐个拆）

### 2.1 `train_test_split`

来源：<https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html>

```python
train_test_split(*arrays, test_size=None, train_size=None,
                 random_state=None, shuffle=True, stratify=None)
```

| 参数 | 含义 |
|---|---|
| `*arrays` | 任意多个等长数组/表，按同样索引切分 |
| `test_size` | 测试集比例（0~1）或条数；与 `train_size` 二选一 |
| `random_state` | 随机种子，固定后划分可复现 |
| `shuffle` | 是否先打乱，默认 `True` |
| `stratify` | 分层依据，分类任务常用 `y`；回归一般不用 |

**示例**

```python
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
```

**返回值**：列表，长度 = 传入数组数 × 2，顺序为"各数组的训练部分、各数组的测试部分"。

**陷阱**

- 1117 × 0.2 = 223.4，实际取 224 给测试、893 给训练（向上取整给测试）。
- 先划分再标准化/特征选择，否则信息从测试集泄漏到训练集。
- 忘了 `random_state`，每次运行划分不同，指标无法对比。

### 2.2 `RandomForestRegressor`

来源：<https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html>

```python
RandomForestRegressor(n_estimators=100, max_depth=None, min_samples_split=2,
                      min_samples_leaf=1, max_features=1.0,
                      oob_score=False, n_jobs=None, random_state=None)
```

| 参数 | 含义 | 本周取值 |
|---|---|---|
| `n_estimators` | 树的数量 | 100 |
| `max_depth` | 单树最大深度，`None` 不限 | 默认 |
| `min_samples_leaf` | 叶子最少样本数，调大可抑制过拟合 | 默认 1 |
| `max_features` | 每次分裂考虑的特征比例 | 默认 1.0 |
| `oob_score` | 是否计算袋外分数 | 未用 |
| `n_jobs` | 并行核数，`-1` 用满 | -1 |
| `random_state` | 种子 | 42 |

**示例**

```python
model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
pred = model.predict(X_test)
```

**陷阱**

- `fit` 前 `predict` 抛 `NotFittedError`。
- X 必须二维，一维会要求 reshape。
- 树数增加只降低方差，**不改善偏差**：我们对 50/100/300 做了多种子复核，测试 RMSE 差异 +0.0040 / -0.0026 / +0.0104，方向不一致，属噪声。
- `n_jobs=-1` 会导致浮点求和顺序不同，同一模型两次 `predict` 可能有 1e-15 级差异，比较必须用 `allclose`。

### 2.3 三个指标函数

来源：<https://scikit-learn.org/stable/modules/model_evaluation.html>

```python
root_mean_squared_error(y_true, y_pred, sample_weight=None, multioutput="uniform_average")
mean_absolute_error(y_true, y_pred, sample_weight=None, multioutput="uniform_average")
r2_score(y_true, y_pred, sample_weight=None, multioutput="uniform_average", force_finite=True)
```

**示例**

```python
evaluate = {
    "rmse": root_mean_squared_error(y, pred),
    "mae": mean_absolute_error(y, pred),
    "r2": r2_score(y, pred),
}
```

**关系**：RMSE ≥ MAE 恒成立；两者差距越大，说明误差分布里存在少数大偏差。本周 RMSE 1.08 / MAE 0.80，比值 1.35，中等偏斜。

**R² 公式**：`1 - SS_res / SS_tot`，`SS_tot` 以 `y_true.mean()` 为基准。所以 R²=0 等价于"永远预测均值"。

**陷阱**：`sample_weight` 是关键字参数，第二个位置参数不是它。

### 2.4 `joblib.dump` / `joblib.load`

来源：<https://joblib.readthedocs.io/en/stable/generated/joblib.dump.html>

```python
joblib.dump(value, filename, compress=0, protocol=None)
joblib.load(filename, mmap_mode=None)
```

**示例**

```python
joblib.dump(model, "models/rf.joblib", compress=3)   # 1.73 MB
model2 = joblib.load("models/rf.joblib")
```

**陷阱**

- 目录不存在报 `FileNotFoundError`，先 `Path(path).parent.mkdir(parents=True, exist_ok=True)`。
- 加载即执行反序列化，只读自己产出的文件。
- 模型文件不要进 Git（已加入 `.gitignore`），可由 `train.py` 重建。
- 跨 sklearn 大版本可能不兼容，用 `requirements.txt` 锁版本。

### 2.5 `DataStructs.ConvertToNumpyArray`

来源：<https://www.rdkit.org/docs/source/rdkit.DataStructs.html>

```python
ConvertToNumpyArray(fp, arr)   # 返回 None
```

**示例**

```python
arr = np.zeros((FP_SIZE,), dtype=np.int8)
DataStructs.ConvertToNumpyArray(fp, arr)   # 就地填充
```

**陷阱**：`arr = DataStructs.ConvertToNumpyArray(fp, arr)` 得到 `None`，和嵌套 `print`、`list.append` 是同一类错误：**就地修改的函数通常没有返回值**。

### 2.6 matplotlib 最小闭环

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(y_true, y_pred, s=10, alpha=0.6)
ax.plot([lo, hi], [lo, hi], "r--", lw=1)
ax.set_xlabel("True logS")
ax.set_ylabel("Predicted logS")
fig.savefig("data/pred_vs_true.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

**陷阱**

- 散点传特征矩阵会报 `x and y must be the same size`——要传"真实值 vs 预测值"。
- `lo/hi` 应同时考虑真实值与预测值，否则点被裁掉。
- 中文标签需配字体，最省事是用英文。

---

## 3. 易混淆对照

### 3.1 `array_equal` vs `allclose`

| 函数 | 判定标准 | 适用 |
|---|---|---|
| `np.array_equal` | 逐位完全相同 | 整数、字符串、标签 |
| `np.allclose` | `abs(a-b) <= atol + rtol*abs(b)` | 浮点、模型预测 |

教训：模型存取后用 `array_equal` 得到 `False`，实际差异 1.8e-15。

### 3.2 `fit` / `predict` / `transform`

| 方法 | 输入 | 作用 |
|---|---|---|
| `fit(X, y)` | 训练集 | 学参数 |
| `predict(X)` | 测试/新数据 | 输出预测值（回归） |
| `transform(X)` | 任意 | 转换特征（如标准化器） |
| `fit_transform(X)` | 训练集 | 先学再转，等价两步 |

### 3.3 RMSE / MAE / R²

| 指标 | 单位 | 对异常值 | 回答的问题 |
|---|---|---|---|
| RMSE | 同 y | 敏感（平方放大） | 大错有多严重 |
| MAE | 同 y | 不敏感 | 平均错多少 |
| R² | 无量纲 | 中等 | 比"猜均值"好多少 |

### 3.4 偏差 vs 方差（W4 核心概念）

| | 偏差 bias | 方差 variance |
|---|---|---|
| 表现 | 系统性偏离，如两端向均值收缩 | 换数据后指标大幅波动 |
| 来源 | 模型表达力不足（树的分段常数 + 平均） | 模型对训练集噪声敏感 |
| 树数增加 | 基本不变 | 下降 |
| 本周证据 | 散点图两端压缩，预测挤在 -7~-5 | 训练 R² 0.94 vs 测试 0.72 |

### 3.5 旧 API vs 新 API（指纹）

| 旧 | 新 | 说明 |
|---|---|---|
| `AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)` | `GetMorganGenerator(radius=2, fpSize=2048).GetFingerprint(mol)` | 新接口复用生成器，批量更快 |
| `Chem.MolFromSmiles(smi)` 返回 `None` 表示失败 | 但 `""` 返回 0 原子空分子 | 判空要加 `GetNumAtoms() == 0` |

### 3.6 `plt.show` vs `fig.savefig`

| | 行为 | 场景 |
|---|---|---|
| `plt.show()` | 弹窗显示，阻塞 | 交互式 |
| `fig.savefig()` | 写文件，不阻塞 | 脚本、服务器、CI |

---

## 4. 自测题

1. `train_test_split(X, y, test_size=0.2)` 返回几个对象？顺序是什么？
2. `DataStructs.ConvertToNumpyArray(fp, arr)` 的返回值是什么？为什么不能赋值？
3. `root_mean_squared_error(y_pred, y_true)` 写反了会发生什么？
4. 测试集 RMSE 从 1.0829 变成 1.0835，能说明模型变差了吗？
5. `n_estimators` 从 100 加到 300，训练集 RMSE 下降、测试集上升，这属于偏差还是方差问题？为什么不能据此断定 300 更差？
6. 散点图两端预测向均值收缩，加树数能解决吗？为什么？
7. 为什么 `models/rf.joblib` 不提交到 Git？
8. 单测里比较"存了再读"的预测结果，应该用 `array_equal` 还是 `allclose`？

### 参考答案

1. 4 个：`X_train, X_test, y_train, y_test`（按传入顺序，每项先训练后测试）。
2. 返回 `None`；它是就地填充，赋值会把数组变量覆盖成 `None`。
3. 参数顺序反了：第一个位置被当作真实值。若两者形状不同会抛 `ValueError`（如 `2048 != 1`）；形状相同则会静默算出错误指标，更危险。
4. 不能；差异 0.0006 远小于单次划分 ±0.01 的噪声。
5. 属于方差相关的泛化差距；但 `n_estimators` 增加只降方差、不应系统性变差，多种子复核显示方向不一致，是噪声。
6. 不能；收缩来自树的分段常数与森林平均结构，是偏差，与树数无关。
7. 可由 `train.py` 重建，且二进制产物会让仓库变大、产生无意义 diff。
8. `allclose`；并行求和顺序不同会带来 1e-15 级差异。

---

## 5. 验收清单（W4 收尾）

- [x] `python train.py` 一条命令产出 `models/rf.joblib` 与 `data/metrics.csv`
- [x] 测试集 RMSE 1.0829 < 1.5
- [x] `python -m pytest -q` → 18 passed
- [x] 能口述：X/y 是什么、为什么先划分、R²=0 的含义、偏差与方差如何区分
- [x] 能用一句话解释：为什么标准化必须在特征化之前（W3 衔接）
