# W5 函数速查与深度复习手册

> 覆盖 W5 引入的全部新函数/类/属性。用法以本项目中的真实调用为准。
> 约定：签名写关键参数，示例均可在仓库根目录直接跑。

---

## 一、函数地图

```
data/esol_train.csv
        │
        ├─ build_matrix(df, features)          ← 统一入口（Day 4b）
        │     ├─ build_features(df)            → X (n, 2048) int8
        │     └─ build_descriptors(df)         → X (n, 12)   float64
        │           └─ descriptors_for_smiles(smiles)
        │                 └─ DESCRIPTOR_FUNCS[f](mol)
        │
        ▼
   X, y  ───► KFold.split ──► cross_validate(est, X, y)
                                │
                                ├─ make_pipeline(StandardScaler(), Ridge(alpha))
                                ├─ make_pipeline(VarianceThreshold(), SelectFromModel(rf, K), Ridge())
                                └─ Ridge(alpha)
                                       │
                                       ▼
                            5 折 RMSE ──► stats.ttest_rel  ──► 结论
                                       └─► DataFrame.to_csv / barh
```

---

## 二、速查表

> ★ = 本周对话中专门追问过的内容，复习时优先看（详见第七节）。

### 2.1 描述符模块 `aidd/descriptors.py`

| 名称 | 类型 | 说明 |
|---|---|---|
| `DESCRIPTOR_FUNCS` | `dict[str, Callable]` | 名称 → 描述符函数，**顺序即列顺序** |
| `DESCRIPTOR_NAMES` | `list[str]` | `list(DESCRIPTOR_FUNCS.keys())` |
| `descriptors_for_smiles(smiles)` | 函数 | 单分子 → `(12,)` 或 `None` |
| `build_descriptors(df, col="smiles_std")` | 函数 | DataFrame → `(X, y)`，跳过解析失败行 |

### 2.2 特征模块 `aidd/features.py`

| 名称 | 说明 |
|---|---|
| `SCHEME_CHOICES` | `("fp", "desc", "both")`，唯一真相源 |
| `build_features(df, col)` | 仅指纹 `(n, 2048)` int8 |
| `build_matrix(df, features="both", col)` | 三方案统一入口 |
| `FP_SIZE=2048`、`RADIUS=2` | 指纹配置常量 |

### 2.3 NumPy

| 函数 | 一句话 |
|---|---|
| `np.hstack(tup)` | 按列拼接，要求行数相同 |
| `np.nan_to_num(x, nan=, posinf=, neginf=)` | 把 nan/inf 替换成指定值 |
| `np.isfinite(X).all()` | 断言"全元素有限" |
| `np.array_equal(a, b)` | 形状+元素严格相等 → bool |
| `np.allclose(a, b, rtol=1e-5, atol=1e-8)` | 浮点近似相等 |
| `np.argsort(a)[::-1][:K]` | 取最大的 K 个**索引**（降序） |
| `np.flatnonzero(cond)` | 满足条件的**下标**数组 |

### 2.4 scikit-learn

| 类/函数 | 关键参数 | 说明 |
|---|---|---|
| `StandardScaler()` | `with_mean=True, with_std=True` | 列标准化；**fit 只能在训练集** |
| `make_pipeline(*steps)` ★ | 最后一步决定接口 | 串成单一估计器，天然防预处理泄漏 |
| `Ridge(alpha=1.0)` | `alpha` 越大越保守 | L2 正则线性回归，对尺度极敏感 |
| `KFold(n_splits=5, shuffle=True, random_state=42)` ★ | `split(X)` 返回**索引** | 回归默认用这个 |
| `cross_validate(est, X, y, cv, scoring, return_train_score)` ★ | 返回 dict | 多指标/训练分数/耗时 |
| `cross_val_score(...)` | 只返回分数数组 | 简版 |
| `VarianceThreshold(threshold=0.0)` | 方差 ≤ 阈值即删除 | **无监督**过滤 |
| `SelectFromModel(est, max_features=K)` | `prefit=False` 默认 | **有监督**过滤，内部会 fit |

### 2.5 SciPy 统计

| 函数 | 说明 |
|---|---|
| `stats.ttest_rel(a, b)` ★ | 配对 t 检验，返回 `.statistic` / `.pvalue` |
| `stats.t.ppf(0.975, df)` | t 分布 95% 双侧临界值；df=4 时 2.776 |

### 2.6 pandas / matplotlib

| 函数 | 说明 |
|---|---|
| `pd.DataFrame(list[dict])` | 每个 dict 一行，键自动成列 |
| `df.to_string(index=False)` | 打印用，不带行号 |
| `df.to_csv(path, index=False)` | 落盘，不带索引列 |
| `ax.barh(y, width, xerr=)` | 横向条形图 + 误差棒 |
| `ax.axvline(x, ls="--")` | 画竖参考线（标最优值） |
| `fig.savefig(path, dpi=150)` | 保存图片 |

---

## 三、深度复习

### 3.1 `build_descriptors(df, col="smiles_std")`

```python
from aidd.descriptors import build_descriptors
X, y = build_descriptors(df)
# X.shape == (893, 12), X.dtype == float64, len(y) == 893
```

- 输入：含 `smiles_std` 与 TARGET 两列的 DataFrame
- 输出：`(X, y)`，跳过 `MolFromSmiles` 失败或 0 原子的行
- 内部：`for f in DESCRIPTOR_FUNCS.values(): f(mol)` → `np.array` → `np.nan_to_num`

**坑**：
- `Chem.MolFromSmiles("")` 返回 **0 原子分子而非 None**，必须同时判 `GetNumAtoms() == 0`
- `BalabanJ` 对个别分子返回 `nan`，不清洗会让下游 `np.isfinite` 失败
- 返回值**量纲不统一**，直接喂线性模型等于让 MolWt 主导一切

### 3.2 `build_matrix(df, features="both")`

```python
X_fp, y1 = build_matrix(df, "fp")     # (n, 2048) int8
X_d,  y2 = build_matrix(df, "desc")   # (n, 12)   float64
X_c,  y3 = build_matrix(df, "both")   # (n, 2060) float64
```

- 校验 `features` 是否在 `SCHEME_CHOICES` 内，否则 `ValueError`
- `both` 分支用 `np.array_equal(y_f, y_d)` 校验对齐后 `np.hstack`
- **只做无状态构造**：不能在这里加 `VarianceThreshold`/`StandardScaler`

**坑**：
- `hstack` 后 dtype 从 int8 提升为 float64，内存 ×8
- 校验只能比对 **y 的值**，不能只比长度（长度相同也可能错位）
- 默认值是 `"both"`，改默认值会让旧代码静默改变行为

### 3.3 `StandardScaler()`

```python
scaler = StandardScaler()
X_tr = scaler.fit_transform(Xtr)   # 学统计量 + 变换
X_te = scaler.transform(Xte)       # 只变换
```

- 公式：`z = (x - mean_) / scale_`；零方差列 `scale_` 置 1
- `fit` 记录 `mean_`、`scale_`（不是"记住数据"，是记住每列两个数）

**坑**：
- 对测试集 `fit_transform` = 泄漏
- 对稀疏 0/1 指纹使用会显著变差（本项目实测 1.22 → 1.64）
- 树模型不需要缩放

### 3.4 `make_pipeline(*steps)`

```python
pipe = make_pipeline(VarianceThreshold(0.0), Ridge(alpha=10.0))
pipe.fit(X, y)
pipe[-1]                       # 最后一步（真正的模型）
pipe.get_params().keys()       # ridge__alpha 形式
```

- 是**函数**，返回 `Pipeline` 对象；对外只有 `fit`/`predict`
- `fit` 时逐步 `fit_transform`，`predict` 时逐步 `transform`
- 中间步骤必须有 `transform`，最后一步有 `predict`

**坑**：
- `pipe[0]` 是第一个预处理器，不是模型
- 顺序错（模型在前）直接 TypeError
- 如果在外面对全量数据 `fit_transform`，pipeline 救不了你

### 3.5 `KFold` + `cross_validate`

```python
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv = cross_validate(pipe, X, y, cv=kf,
                    scoring="neg_root_mean_squared_error",
                    return_train_score=True)
rmse = -cv["test_score"]        # 5 个数，已取回正号
```

- `kf.split(X)` 给的是**行索引**
- `cross_validate` 内部对每折 `clone(est)` 后重新 `fit`
- `scoring` 带 `neg_` 前缀是因为 sklearn 约定"越大越好"

**坑**：
- 忘取负 → 打印出负数 RMSE
- `cv=5` 默认**不打乱**，数据有序时分布失真
- 5 折间训练集重叠 75%，配对 t 检验会**偏乐观**

### 3.6 `VarianceThreshold` / `SelectFromModel`

```python
vt = VarianceThreshold(0.0)          # 删方差为 0 的列
X2 = vt.fit_transform(X)
vt.get_support()                     # 布尔掩码

sfm = SelectFromModel(
    RandomForestRegressor(n_estimators=100, random_state=42),
    max_features=256,
)
```

- 对 0/1 列，方差 `= p(1-p)`；`p=0` 或 `p=1` → 0
- `SelectFromModel` 内部先 `fit` 一个模型，再按 `feature_importances_` 排名截断
- `max_features=K` 时阈值取第 K 大的重要性

**坑**：
- 两者都**有状态**，必须放 pipeline（`SelectFromModel` 还是有监督的）
- `prefit=True` 配合 CV = 泄漏
- `feature_importances_` 偏爱高基数连续特征；相关特征之间会分摊重要性

### 3.7 `stats.ttest_rel(a, b)`

```python
from scipy import stats
res = stats.ttest_rel(候选分数, 基线分数)
res.statistic   # t，>0 表示候选更差（RMSE 更大）
res.pvalue      # 双侧 p
```

- 要求两组等长，且**同一索引对应同一折**
- `t = mean(a-b) / (std(a-b)/sqrt(n))`，自由度 `n-1`
- 调换顺序：`t` 变号，`p` 不变

**坑**：
- 直接用两个方案的均值±标准差比较 → 忽略配对结构
- 多方案比较不校正 → 5 组各 5% 误报率，整体最高约 23%
- 折间非独立，p 值偏乐观

---

## 四、易混淆对照

### 4.1 无状态构造 vs 有状态变换

| | 无状态 | 有状态 |
|---|---|---|
| 例子 | 指纹、描述符、`hstack` | `StandardScaler`、`VarianceThreshold`、`SelectFromModel`、PCA |
| 需要 fit 吗 | 不需要 | 需要 |
| 放哪 | `build_matrix` | **pipeline 内** |
| 放错的后果 | — | train/test 各 fit 一次 → 泄漏 |

### 4.2 `np.array_equal` vs `np.allclose`

| | 严格相等 | 近似相等 |
|---|---|---|
| 判定 | 位级完全相同 | `rtol=1e-5, atol=1e-8` |
| 用在哪 | 同一列 `float(y)` 转出的两份 y | 不同计算路径的浮点结果（如模型存取） |
| 判断依据 | 两条路径**没做过**不同数值运算 | 做过 |

### 4.3 三种分数口径

| 口径 | 数据 | 用途 | 本项目值 |
|---|---|---|---|
| 训练集指标 | 全部训练数据 | 看过拟合 gap | RMSE 0.2525 |
| **CV（5 折）** | 训练集内轮换 | **方案选择 / 调参** | **0.7937** |
| 测试集指标 | 224 条 | **只报告一次** | 0.7509 |

### 4.4 `t` 与 `p` 各说什么

| 量 | 含义 | 受什么影响 |
|---|---|---|
| `t` | 差异 ÷ 差异的不确定性 | 均值差、标准差、折数 |
| `p` | 假设无差异时观察到该差异的概率 | **方向无关**（调换 a/b 不变） |

`t` 大不等于"好很多倍"，好的程度看均值差本身。

### 4.5 `VarianceThreshold` vs `SelectFromModel`

| | VarianceThreshold | SelectFromModel |
|---|---|---|
| 监督性 | 无监督（不看 y） | 有监督（用 y 训练内部模型） |
| 依据 | 列自身的方差 | 模型的重要性评分 |
| 泄漏风险 | 低 | **高** |
| 本项目效果 | 零影响（0.7937 → 0.7937） | 有害（+0.0575） |

---

## 五、按日自测题（12 题，含答案）

> 每天学习结束时出的题，只考"影响结果可信度"的判断，不考默写 API。
> 用法：先自己写答案，再对照；标出"想错了"和"根本没想到"的部分，后者更值得重学。

### 5.1 Day 4a —— 特征选择

**1. `VarianceThreshold` 删掉 264 位后分数完全不变，那为什么还要保留这一步？**
> 未缩放 Ridge 下常量列的贡献是"常数值 × 系数"，与样本无关，等价于截距，**数学上必然不影响预测**（实测 0.7937 → 0.7937）。保留的价值在工程：维度 −12.9%、模型更小、推理更快；对随机森林还有实际收益（减少每次分裂的无效特征采样）。正确表述是"对线性模型精度零影响，对树模型与部署有正面影响"。

**2. 为什么 `SelectFromModel` 必须放进 pipeline？先在全量训练集上选 Top-K 再做 CV，分数往哪个方向偏？**
> 因为它内部会 `fit` 一个模型（随机森林），**用到了 y**，属于有监督选择。放全量上会让验证折的标签参与"选哪些特征"，验证集不再是独立样本。方向是**虚高**（RMSE 变小），实测 0.8221 vs 0.8512，好了 0.0291。这比 `StandardScaler` 的泄漏危险一个等级（无监督 vs 有监督）。

**3. 随机森林 `feature_importances_` 排第一，能否说明它是溶解度的"原因"？**
> 不能。MDI 衡量的是"模型依赖程度"，不是因果。两个偏差：① 偏爱高基数/连续特征（`MolWt` 有几百种取值，能切几百刀）；② 相关特征之间会分摊重要性，排名依赖特征集合而非特征本身。你自己的结果就是反证：删掉 Top-256 之外的部分反而更差，说明"排名靠后"不等于"没用"。药化语境下，`MolWt` 排第一不能推出"加大分子量能提高溶解度"——实际通常相反，这是典型混杂。

**4. 如果 Top-256 和全量 CV 分数差不多，该选哪个？**
> 先做配对检验确认"差不多"是真的（p>0.05），再按"效果相同选更简单"决定。四条权衡：体积/速度/可解释性偏向 Top-256，**稳定性偏向全量**——Top-K 多了一层选择的随机性，换数据或换种子选出的位会变，在小数据下这层额外方差往往比省下的体积更值得在意。本次实测不是"差不多"而是 Top-256 明显更差（0.8512 vs 0.7937），所以直接选全量 + 去恒定位。

### 5.2 Day 4b —— 工程化

**1. 为什么 `VarianceThreshold` 不能写进 `build_matrix`，却能进 `make_pipeline`？**
> `build_matrix` 是**无状态构造**（每行独立计算，如指纹、描述符、`hstack`）；`VarianceThreshold` 是**有状态变换**，需要 `fit` 学"哪些列恒定"。写进 `build_matrix` 会导致 train 和 test 各 `fit` 一次，测试集用自己的分布判断常量列 → 泄漏。放进 pipeline 后，`cross_validate` 保证每折只在该折训练部分 `fit`。

**2. `both` 分支为什么必须比对 `y` 的数值，只比长度为什么不够？**
> 长度相同但跳过的行不同时，`np.hstack` 会**成功**，形状正常、模型能跑、预测也有输出，但第 i 行之后的所有特征与标签都错位。这是不崩的 bug，只会让你得出错误结论。比对 y 的完整序列能一次性拦住这种情况。这里可用严格的 `np.array_equal`，因为两个函数都对同一列做了 `float(y)`，位级相同；若两条路径做过不同数值运算，则要用 `np.allclose`。

**3. `--features desc` 训出 CV 0.97，`--features both` 训出 0.79，能否说"描述符单独不够，必须加指纹"？**
> 不能。两个方案不是"部分与整体"的可加关系，差值是**组合效应**（交互作用），不能拆成"指纹贡献了 0.18"。而且模型的交互方式不同结果就不同：Ridge 下 desc 0.9664 / both 0.7937，但随机森林下 desc 0.7528 / both 0.7509——**同一组特征换个模型，结论就变了**。正确表述是"在本模型与本次划分下，拼接方案更低 0.17"，并注明 test 口径的 0.0019 差异在噪声内。

**4. 保存模型时要不要把 `--features` 一起存？不存会出什么问题？**
> 要。`rf.joblib` 里只有权重，没有"我是用 2048 维还是 2060 维训的"。喂错维度会在运行期报形状错误，但更麻烦的是喂对了维度却用错方案（比如用 `fp` 模型吃 `both` 的前 2048 列，不报错但结果无意义）。**模型 + 特征构造方式 + 超参数 = 一个可复现的产物**。本次做法：`metrics_{scheme}.csv` 带 `features` 列，模型与指标文件按方案命名。

### 5.3 Day 5 —— 报告与统计

**1. 这张表为什么必须用 CV 而不是 test？如果 CV 说 A 好、test 说 B 好，报告该信哪个？**
> 分工不同：CV（训练集内）用于**做决定**，可以反复看、反复改；test 用于**报数字**，只能用一次。用 test 挑方案等于用这 224 条做拟合。冲突时先算噪声：`test` 的标准误约 `RMSE/√(2n) = 0.036`，95% 区间约 ±0.07；`CV` 均值标准误约 `0.023`。差值小于 0.07 就属"不可区分"，按"效果相同选更简单"处理。差值更大则去查三个来源：CV 选择偏差、test 太小、分布差异。

**2. `ttest_rel(a,b)` 和 `ttest_rel(b,a)` 的 `t` 和 `p` 分别怎么变？**
> `t` 变号（基于 `mean(a−b)`），`p` 完全不变（双侧用 `|t|`）。实测 `+3.6393 / 0.0220` 与 `−3.6393 / 0.0220`。结论：`p` 不含方向信息，报告必须同时给均值差、95% CI 和 p，不能写"p=0.022 说明 C 更好"。

**3. 5 次 t 检验不校正，"至少误报一次"的概率？**
> `1 − 0.95⁵ ≈ 22.6%`。Bonferroni 阈值 `0.05/5 = 0.01`，本项目 5 个 p 最大 0.0032，全部通过——因为效应本身就大（最小差值 0.17），不是靠边界值撑住的。代价是偏保守，方案多时（如 20 个）可改用 Benjamini–Hochberg 控制 FDR。

**4. `alpha=10` 由同一套折选出、又用同一套折报告，有问题吗？**
> 理论上算"同一份数据既选模型又评估"，指标偏乐观。**实测嵌套 CV 偏差为 0.0**：内层 `KFold(5, seed=0)` 在外层每折的 714 条内选 alpha，5 折全部独立选中 10，外层均值仍是 0.7937。原因是 alpha 曲线单峰平缓、选择稳定。**偏差大小取决于选择稳定性**：参数摇摆、候选多、数据少时必须用嵌套 CV（W6 扫多维超参时会变现实问题）。

---

## 六、概念自测（10 题，含答案）

**1. 为什么 12 维描述符能打平 2048 维指纹？**
> 维数≠信息量。12 个描述符是化学先验压缩过的量（亲脂性/极性/尺寸），恰好是溶解度的主要驱动因素；指纹里大多数位与溶解度无关，对线性模型是噪声。另外 893 < 2048，`n < p` 下线性模型必须靠正则硬压。

**2. `alpha` 从 1 调到 10000，训练和验证 RMSE 怎么走？**
> 训练 RMSE 单调上升（拟合能力被削弱）；验证 RMSE U 形（太小过拟合，太大欠拟合）。实测最优在 `alpha=10`（0.7937）。

**3. `scaler.fit_transform(X_all)` 之后再做 CV，泄漏在哪？**
> `fit` 用了全部 893 行的均值方差，包含每折的验证部分。实测虚低 0.046（1.1438 vs 1.1897）。

**4. RMSE 0.84 怎么向药化同事解释？**
> logS 偏差 0.84 个对数单位 ≈ 溶解度 7 倍以内；不做模型猜均值是 2.10（≈127 倍）。够做初筛，不能替代实验。

**5. 为什么不能只看 `±` 重叠？**
> 两组用的是同一套折，是配对数据。"哪一折难"是共同噪声，看 `±` 会把共同噪声当独立噪声放大，导致假阴性。逐折相减才能抵消。

**6. 为什么 `VarianceThreshold` 删了 264 位分数不变，还要保留这一步？**
> 未缩放 Ridge 下常量列的贡献是常数，等于截距，**数学上必然无影响**。价值在工程：维度 −12.9%，模型更小；对随机森林还有实际收益（减少无效采样）。

**7. `ttest_rel(a,b)` 与 `ttest_rel(b,a)` 有什么不同？**
> `t` 变号，`p` 不变。所以 `p` 只说明"有无差异"，方向要看 `t` 的符号或均值差。

**8. 5 次 t 检验不校正，"至少误报一次"的概率？**
> `1 - 0.95^5 ≈ 22.6%`。Bonferroni 阈值 `0.05/5 = 0.01`，本项目 5 个 p 最大 0.0032，全部仍显著。

**9. `alpha=10` 由同一套折选出、又用同一套折报告，有问题吗？**
> 理论上算"用同一份数据既选模型又评估"，指标会偏乐观。实测嵌套 CV（内层 `KFold(5, seed=0)` 选 alpha，外层 `KFold(5, seed=42)` 评估）结果为 `0.7937`，与固定 alpha=10 完全相同，偏差 `0.0`——因为 5 折都独立选中 10，选择是稳定的。偏差大小取决于选择稳定性，参数不稳时必须用嵌套 CV。

**10. 特征选择在什么情况下容易"看起来有效"？**
> 特征里真噪声多、样本量远大于特征数、或选择过程泄漏。本项目特征已被哈希压缩，冗余度低，所以选择是负收益。

---

## 七、对话延伸学习（本周追问过的问题）

> 这一节记录学习过程中额外问过、但不在主线计划里的内容。都是"卡住就会误用"的点。

### 7.1 `y` 从哪来：闭包不是拆包

`def cv_rmse(est, X):` 里直接用了 `y`，但参数表里没有它。

**这不是拆包。** 拆包（序列解包）长这样：

```python
a, b = (1, 2)                              # 赋值时展开
for name, (m, s) in results.items(): ...   # 嵌套拆包
```

`y` 是**作用域查找**，遵循 LEGB：Local（`est`/`X`/`cv`/`s`）→ Enclosing（无嵌套函数）→ **Global（L23 的 `y`，命中）** → Built-in。

两点时序：
- 函数**定义**时不解析 `y`，只编译
- 函数**调用**时才去找，此时能找到就用

证据：`cv_rmse.__globals__["y"]` 能取到那个 893 维数组；函数里用的是同一对象的引用，不是副本。

**风险**：签名不完整（看不出需要 `y`）；全局 `y` 被重新赋值后，函数行为**静默改变**；无法单测；无法同时比较两个标签。

三种改法：

```python
# ① 显式传参（最标准）
def cv_rmse(est, X, y, kf): ...

# ② 默认参数绑定（定义时求值，绑定当时的 y）
def cv_rmse(est, X, y=y, kf=kf): ...

# ③ 显式闭包（把意图写出来）
def make_cv_rmse(y, kf):
    def inner(est, X): ...
    return inner
cv_rmse = make_cv_rmse(y, kf)
```

**判断标准**：全局唯一且不会被改的配置（`kf`、`ALPHA`）适合隐式共享；**数据（`y`）应该显式传**。

### 7.2 `make_pipeline` 是什么

| 问题 | 答案 |
|---|---|
| 是函数还是类 | **函数**（`<class 'function'>`）；`Pipeline` 才是类 |
| 签名 | `make_pipeline(*steps, memory=None, verbose=False) -> Pipeline` |
| 返回类型 | `sklearn.pipeline.Pipeline` 实例 |
| 作用 | 把多步串成**一个**有 `fit`/`predict` 的对象 |

自动命名（类名小写）：

```
[0] variancethreshold  VarianceThreshold
[1] selectfrommodel    SelectFromModel
[2] ridge              Ridge
```

**接口由最后一步决定**：最后是回归器 → 有 `predict`、无 `transform`；最后是转换器 → 有 `transform`。这就是 `cross_validate` 能直接吃它的原因。

访问方式：

| 操作 | 返回 |
|---|---|
| `pipe.steps` | `[(名字, 对象), ...]` |
| `pipe.named_steps` | `{名字: 对象}` |
| `pipe[-1]` | **真正的模型**（`pipe[0]` 只是第一个预处理器） |
| `pipe.get_params()` | 键形如 `ridge__alpha`，`GridSearchCV` 靠它调参 |

内部行为：

```python
# fit：逐步 fit_transform，最后一步 fit
# predict：逐步 transform，最后一步 predict
```

等价写法：`Pipeline([("vt", VarianceThreshold()), ("ridge", Ridge())])`。

### 7.3 为什么用双层循环

```python
for feat, Xm in MATRICES.items():           # 3 个特征方案
    for prep, est in [("scaled", ...), ("raw", ...)]:   # 2 种预处理
```

3 × 2 = **6 个组合的笛卡尔积**：外层走行、内层走列。

**价值不是省代码，而是让交互效应可见**：

| 同一操作 | A_fp | B_desc | C_both |
|---|---|---|---|
| 缩放带来的变化 | 1.2206 → 1.6360（+0.42） | 0.9664 → 0.9668（+0.0004） | 0.7937 → 1.0489（+0.26） |

只跑单层会得出片面结论（"B 比 A 好"或"B 比 C 好"），两层才能看到"缩放的效果取决于特征类型"。

**两个细节**：
- 内层列表字面量在**每次外层迭代时重新求值** → 6 个全新 estimator 对象。sklearn estimator 有状态（`fit` 后带 `coef_`、`n_features_in_`），复用会串味。`cross_validate` 内部有 `clone` 兜底，但**不要依赖下游兜底来保证正确性**。
- 循环层数 = 实验维度数。超过 3 层改用 `GridSearchCV` / `ParameterGrid`（W6）。

### 7.4 `per_fold_rmse` 的输出与 5 折的产生

输出是 **`ndarray`，`shape=(5,)`，`dtype=float64`，全为正**：

```
[0.7718  0.8421  0.8508  0.7933  0.7106]
均值 0.7937   标准差 0.051（ddof=0）
```

**产生过程**（893 条 → 5 折）：

| 折 | 训练 | 验证 | 验证集 y 均值 | 验证集 y 最低 | RMSE |
|---|---|---|---|---|---|
| 1 | 714 | 179 | -2.913 | -8.00 | 0.7718 |
| 2 | 714 | 179 | -3.157 | -8.70 | 0.8421 |
| 3 | 714 | 179 | -3.231 | -9.02 | 0.8508 |
| 4 | 715 | 178 | -2.869 | -9.16 | 0.7933 |
| 5 | 715 | 178 | -3.144 | -11.60 | 0.7106 |

折大小 179/179/179/178/178，因为 `893 = 5×178 + 3`，余数分给前 3 折。

**手写循环与 `cross_validate` 结果完全一致**（`np.allclose == True`）——它没有黑魔法，只是 `clone → fit → predict → score` 的封装。

两个观察：
- 折3 最难（0.8508），验证集 y 均值最负（-3.231），整体分布更偏难溶
- 折5 有最极端值（-11.60），RMSE 反而最低（0.7106）→ **单个极端值不决定整体 RMSE**

**为什么返回 5 个数而不是均值**：均值给了性能，标准差给了稳定性，**逐折原始值才能做配对检验**。聚合是下游的事，工具函数不该提前替你决定。这也是 Day 3（返回 `mean, std`）与 Day 5（返回原始数组）的差别所在。

### 7.5 `cross_validate` 常用参数

完整签名（sklearn 1.7.2）：

```
cross_validate(estimator, X, y=None, *, groups=None, scoring=None, cv=None,
               n_jobs=None, verbose=0, params=None, pre_dispatch='2*n_jobs',
               return_train_score=False, return_estimator=False,
               return_indices=False, error_score=nan)
```

返回键随参数变化（实测）：

| 调用 | 返回的键 |
|---|---|
| 只传 `scoring` 字符串 | `fit_time, score_time, test_score` |
| `scoring` 传 dict | `test_rmse, test_mae, test_r2, ...` |
| `+ return_train_score=True` | 追加 `train_score` |
| `+ return_estimator=True` | 追加 `estimator`（5 个模型） |

五个要点：

1. **不传 `scoring` → 回归默认用 R²**（`estimator.score`），不是 RMSE。数字看着像误差，含义完全相反
2. `scoring` 传 dict 可一次算多个指标，**只跑一遍 CV**，保证同一批折
3. 传进去的 `est` **不会被训练**（内部 `clone`），实测 `hasattr(est, "coef_") == False`
4. `error_score` 默认 `nan` → 某折失败会静默变 `nan`，调试时设 `"raise"`
5. `params`（1.6 起替代 `fit_params`）用于传 `sample_weight` 等；`groups` 配合 `GroupKFold`（W8 骨架切分要用）

`return_indices=True` 可定位异常折：

```python
r = cross_validate(est, X, y, cv=kf, return_indices=True, scoring=...)
worst = r["test_score"].argmax()
bad_rows = r["indices"]["test"][worst]     # 这一折的行号
```

### 7.6 t 检验：只需要会配对这一种

三种 t 检验，判断标准是"两组数的第 i 个元素是否来自同一条件"：

| 类型 | 场景 | 本项目 |
|---|---|---|
| 单样本 | 一组数 vs 已知值 | 偶尔 |
| 独立样本 | 两组互不相关 | ❌ 用错 |
| **配对** | 一一对应（同一折） | ✅ |

公式与实测（B vs C，5 折）：

```
d = B − C = [0.0467 0.1214 0.2453 0.0775 0.1242]
mean = 0.1230      sd(ddof=1) = 0.0756
se = sd/√5 = 0.0338
t = mean/se = 3.6393
df = 4             临界值 t(0.975,4) = 2.7764
p = 0.0220         95% CI = [0.0292, 0.2169]
```

三个等价判据（会一个就够，**推荐 CI**，因为它同时给方向和大小）：

```
① t > 临界值      3.6393 > 2.7764   ✅
② p < 0.05        0.0220 < 0.05      ✅
③ 95% CI 不含 0   [0.029, 0.217]     ✅
```

**为什么必须配对**：同一组数据当成独立样本，`t` 从 3.6393 掉到 2.6640（p 0.022 → 0.034）。因为"哪一折难"是两个方案共同的波动，相减后被抵消，剩下的才是方案差异。配对提高的是**检出能力**。

五个坑：

| 坑 | 后果 |
|---|---|
| 把 `p` 当成"更好的概率" | `p=0.022` ≠ "97.8% 概率更好" |
| 以为 `t` 大就是好很多倍 | 好的程度看均值差（0.123），`t` 只看可信度 |
| 多方案不校正 | 5 次检验误报率 ≈ 22.6% |
| 5 折直接检验 | 折间训练集重叠 75%，不独立 → p 偏乐观 |
| 在看过 test 之后检验 | p 失去意义 |

代码：

```python
res = stats.ttest_rel(a, b)        # 配对；ttest_ind 是独立；ttest_1samp 是单样本
res.statistic, res.pvalue
stats.t.interval(0.95, df, loc=d.mean(), scale=se)   # 置信区间
```

**不需要学**：t 分布密度推导、自由度为何是 n−1、Welch–Satterthwaite 公式、Shapiro-Wilk 正态性检验（5 折样本太小，检验本身无意义）。

### 7.7 嵌套 CV

**问题**：同一套折既用来选 `alpha`，又用来报告成绩 → 选择过程"偷看"了评估数据。比 test 泄漏更隐蔽，因为 test 全程没被碰过。

**结构**：

```
外层第 1 折：留出 179 条完全不动
   └─ 在剩下 714 条上跑内层 5 折 → 独立选出 alpha
      └─ 用这个 alpha 训练 → 在那 179 条上评估
```

**实测（本周）**：

```
内层选中的 alpha: [10, 10, 10, 10, 10]
嵌套 CV 外层均值 : 0.7937 ± 0.051
固定 alpha=10    : 0.7937 ± 0.051
乐观偏差         : 0.0
```

**偏差大小取决于选择稳定性**：

| 情况 | 偏差 |
|---|---|
| 最优参数在所有折上一致（本次） | ≈ 0 |
| 最优参数折间摇摆 | 明显 |
| 候选多、数据少 | 很大 |

所以"这次为 0"是运气好（alpha 曲线单峰平缓），**不能推出"以后不用嵌套"**。W6 扫 `max_depth × min_samples_leaf` 几十个组合时必须用。

### 7.8 环境问题：OpenBLAS 内存分配失败

**症状**：`OpenBLAS error: Memory allocation still failed after 10 retries`，**没有任何 Python traceback**，进程直接退出。

**原因链**：`import numpy` 时 BLAS 就初始化线程池（线程数 = 逻辑核数 16）→ 每线程单独 malloc 缓冲 → 物理内存不足（实测剩 304 MB）→ C 层分配失败 → 打印一行后放弃。

关键认知：**触发条件不是数据大小**，而是 `线程数 × 每线程缓冲`。893 条小数据照样炸。

**判断方法**：出现 `OpenBLAS error` 且无 traceback → 环境问题；有 `Traceback (most recent call last)` 和行号 → 代码问题。用 `python -c "import numpy"` 做最小复现。

**修复**：

```powershell
conda env config vars set OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 -n aidd
conda activate aidd
```

永久生效，缓冲区需求降到 1/16；893×2048 的矩阵运算完全无感。

---

## 八、验收清单

- [x] `build_descriptors(esol_train)` → `(893, 12) float64`，`np.isfinite(X).all() == True`
- [x] 三种方案形状：`(893,2048) int8` / `(893,12) float64` / `(893,2060) float64`
- [x] `python train.py --features {fp,desc,both}` 三种都能跑通
- [x] `--features fp` 复现 W4 结果：1.0829 / 0.8038 / 0.7231
- [x] `--features xxx` 被 argparse 拒绝并列出合法值
- [x] `metrics_{scheme}.csv` 含 `features` 列
- [x] `data/feature_comparison.csv` 六行，`C_both|raw = 0.7937`
- [x] `data/feature_comparison.png` 生成（35 KB）
- [x] 5 个配对 t 检验全部通过 Bonferroni 校正
- [x] `python -m pytest -q` → `18 passed`
- [x] `data/metrics_*.csv` 已加入 `.gitignore`，`data/metrics.csv` 仍可跟踪
