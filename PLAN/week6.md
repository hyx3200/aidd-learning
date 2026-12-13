# W6 计划：模型评估与调参

> 归属：阶段二（机器学习）第 3 周
> 主题：把"选参数"和"报成绩"彻底分开，并回答一个比调参更重要的问题——**0.79 是不是这份数据的天花板**。
> 验收物：调参报告 + 天花板判定结论（含 3 条独立证据），代码并入 `aidd`，测试全绿。
>
> **定位说明（2026-12 修订）**：W6 是整个计划的最后一周边"机器学习"，价值在于产出**方法论凭证**（能证明"我知道结论的边界"），而不是刷指标。W7 起转入工程核心主线（SQL / Docker / API / 管道 / CI），详见 `PLAN/roadmap.md`。

---

## 0. 起点与终点

**起点（W5 已完成）**

- 最优方案：`C_both`（指纹 2048 + 描述符 12），**不缩放**，`Ridge(alpha=10)`
- 训练集内 5 折 CV：**RMSE 0.7937 ± 0.0510**
- 测试集（只报一次）：RF + both → 0.7509 / MAE 0.5188 / R² 0.8669
- 已确认：特征选择负收益、缩放对稀疏指纹有害、`alpha=10` 的嵌套 CV 偏差为 0
- 遗留问题：换更强的模型族能压到多少？再加数据有没有用？0.79 到底是"模型不够好"还是"数据只值这个价"？

**终点（W6 验收）**

1. 掌握 `GridSearchCV` / `RandomizedSearchCV` / 嵌套 CV 的正确用法，能说清每种调参方式什么时候会给出虚假的乐观结果
2. 给出**三种模型族**（Ridge / RF / HistGradientBoosting）各自调参后的最优 CV RMSE
3. 用**三条独立证据**回答"0.79 是不是天花板"，并给出明确措辞的结论
4. `pytest -q` 全绿，`notes/week6.md` + `notes/week6_functions.md` 完成

---

## 1. 五天节奏

| 天 | 主题 | 核心内容 | 产物 | 验收 |
|---|---|---|---|---|
| Day 1 | 调参纪律 + 单参数网格 | `GridSearchCV`、`param_grid`、`best_params_`、为什么必须配 pipeline | `w6_day1.py` | alpha 网格结果与 W5 手工扫描一致 |
| Day 2 | 多参数网格与成本 | 网格爆炸、`cv_results_`、`RandomizedSearchCV`、`n_iter` | `w6_day2.py` | 网格数 vs 耗时表，说明为何不暴力全扫 |
| Day 3 | 树模型超参 | `max_depth`、`min_samples_leaf`、`max_features`、RF 与 HistGBDT | `w6_day3.py` | 三种模型族最优 CV 对比表 |
| Day 4 | 嵌套 CV + 学习曲线 | `cross_validate(GridSearchCV(...))`、`learning_curve` | `w6_day4.py` | 嵌套 CV 结果 + 学习曲线图 |
| Day 5 | 天花板判定与交付 | 三证据合并、相似分子对噪声估计、报告、notes、提交 | `data/tuning_results.csv` + `notes/week6.md` | 结论可口述、测试全绿 |

建议投入：每天 1.5~2 小时。**Day 3、4 是计算最重的两天**，见第 5 节的成本控制。

---

## 2. 每日拆解

### Day 1 调参纪律 + 单参数网格（约 1.5 h）

**知识点**

- `GridSearchCV(estimator, param_grid, cv, scoring, n_jobs, return_train_score)`
- 结果对象：`best_params_`、`best_score_`（**带 neg，是负数**）、`best_estimator_`、`cv_results_`
- `param_grid` 的键名规则：普通模型用 `"alpha"`；pipeline 内用 `"ridge__alpha"`（步名 + 双下划线）
- **为什么必须把预处理器放进 pipeline**：否则 `GridSearchCV` 每折重训模型，但缩放器仍是在全量上 fit 的

**做法**

1. 用 `GridSearchCV` 扫 `Ridge` 的 `alpha`，范围 `[0.1, 1, 10, 100, 1000]`
2. 打印 `best_params_` 与 `best_score_`（记得取负）
3. 与 W5 的手工扫描结果对照：应当同样选中 `alpha=10`、CV ≈ 0.7937

**验收**

```powershell
conda run --no-capture-output -n aidd python w6_day1.py
```

期望输出类似：

```
best alpha = 10
best CV RMSE = 0.7937
```

**常见坑**

- `best_score_` 是负数，直接打印会误以为模型坏了
- pipeline 里参数名写成 `"alpha"` 会报 `ValueError: Invalid parameter 'alpha'`，正确是 `"ridge__alpha"`
- 把 `StandardScaler` 留在 pipeline 外 → 分数虚高，且**不会报错**

### Day 2 多参数网格与计算成本（约 1.5 h）

**知识点**

- 网格大小 = 各参数取值数的**乘积**；`5 × 5 × 3 = 75` 组 × 5 折 = 375 次拟合
- `cv_results_` 是 dict of arrays，可转 DataFrame 看全貌（`mean_test_score`、`std_test_score`、`rank_test_score`）
- `RandomizedSearchCV(param_distributions, n_iter=...)`：按分布抽样，用更少次数覆盖更大空间
- 经验规则：参数 ≤ 3 个、取值少 → 网格；参数多或含连续值 → 随机搜索

**做法**

1. 对 `Ridge` 做二维网格（alpha × 是否缩放），用 `pd.DataFrame(search.cv_results_).sort_values("rank_test_score")` 看前 5 名
2. 对 `RandomForestRegressor` 做 `n_iter=10` 的随机搜索，记录耗时
3. 输出"网格规模 vs 拟合次数 vs 实际耗时"表

**验收**

- 能说出为什么不对 RF 做 75 组全网格（时间 × 收益）
- `cv_results_` 转表后能一眼看出"哪一维几乎没影响"

**常见坑**

- 参数取值跨数量级时用 `np.logspace`，不要用等距
- `n_jobs=-1` 与 RF 自身的 `n_jobs` 叠加会抢核，反而更慢；线性模型可以 `n_jobs=-1`，RF 建议 `n_jobs=1` 交给模型内部并行
- 本机内存有限，先确认 `OPENBLAS_NUM_THREADS=1` 已设置

### Day 3 树模型超参（约 2 h）

**知识点**

| 参数 | 作用 | 方向 |
|---|---|---|
| `max_depth` | 树的最大深度 | 越大越容易过拟合 |
| `min_samples_leaf` | 叶节点最少样本数 | 越大越保守（正则化） |
| `max_features` | 每次分裂考虑的特征数 | 越小越随机、方差越低 |
| `n_estimators` | 树的数量 | 只降方差，不改偏差（W4 已验证） |

- `HistGradientBoostingRegressor`：直方图分箱的梯度提升，快、对缺失值友好，是表格数据的强基线
- 关键认知：**GBDT 通常比 RF 强，但差距是否显著要用配对 t 检验判断**

**做法**

1. 在 `C_both` 特征上分别调 RF 与 HistGBDT，各取一组小网格（如 RF: `max_depth ∈ {None, 10, 20}` × `min_samples_leaf ∈ {1, 3, 5}`）
2. 与 W5 的 `Ridge(alpha=10)` 一并纳入对比表：模型族 × CV 均值 ± 标准差
3. 对"最好的两个"做配对 t 检验

**验收**

- 表格出现：Ridge / RF / HistGBDT 三行最优 CV RMSE
- 结论必须写清"差异是否显著"，不能只比数字大小

**常见坑**

- `max_depth=None` 与 `max_depth=10` 混在同一个网格里是合法的，但要在报告里注明
- HistGBDT 对特征尺度不敏感，但**不缩放不会让它变好**——别指望缩放能救它
- 树模型训练时间随 `n_estimators` 线性增长，先用 100 试跑，确认再放大

### Day 4 嵌套 CV + 学习曲线（约 2 h）

**知识点**

- 嵌套结构：外层评估、内层选参。**外层每一折的评分数据从未参与选参**
- `cross_validate(GridSearchCV(...), X, y, cv=outer)`：一行实现嵌套
- `learning_curve(estimator, X, y, cv, train_sizes, scoring)`：返回 `train_sizes`、训练分数、验证分数三条数组
- 读学习曲线的方法：
  - 训练分数高、验证分数低且**差距大** → 方差问题（过拟合）
  - 两条曲线**都低且接近** → 偏差问题（欠拟合/信息不足）
  - 验证曲线在右端**仍在下降** → 加数据有用
  - 验证曲线**已经平了** → 加数据无用，只能改特征或模型

**做法**

1. 用 `GridSearchCV` 做内层选参，`cross_validate` 做外层评估，得到无偏 CV
2. 画 `learning_curve`（`train_sizes=np.linspace(0.2, 1.0, 5)`），保存 `data/learning_curve.png`
3. 对比"嵌套 CV"与"直接调参后再 CV"的差值，记录偏差量

**验收**

- 图能回答：曲线右端是平还是仍在降
- 能量化"直接调参报告的分数比嵌套 CV 乐观多少"

**常见坑**

- 嵌套 CV 很慢：`外层 5 × 内层 5 × 网格组数`。RF 网格控制在 9 组以内
- `learning_curve` 内部也会做 CV，传入 `n_jobs=1` 避免内存问题
- 学习曲线的纵轴是 `neg_*` 时要先取负再画，否则图形是反的

### Day 5 天花板判定与交付（约 1.5 h）

**知识点**：三条独立证据（见第 3 节）

**做法**

1. 合并三天结果到 `data/tuning_results.csv`
2. 计算相似分子对的溶解度差异（噪声地板估计，见第 3 节证据 3）
3. 写 `notes/week6.md`：调参结果、学习曲线解读、天花板结论
4. 写 `notes/week6_functions.md`：按 W5 的 8 节格式
5. 更新 README / STATUS，跑 `pytest -q`，提交

**验收**

- 能用一段话回答："这份数据的合理误差下限是多少，为什么"
- 三种模型族的最优 CV 全部 ≥ 0.75，且相互差异有统计结论

---

## 3. 天花板判定的三条证据

这是 W6 真正的主线。**不要只看调参能把 0.79 压到多少**——那只是三条证据之一。

### 证据 1：学习曲线是否已经持平

```
若验证曲线右端仍在下降  → 数据量不足，"天花板"不是模型问题
若验证曲线右端已经平了  → 加数据无用，问题在特征或信息量
```

用 `learning_curve` 在 `train_sizes = [0.2, 0.4, 0.6, 0.8, 1.0]` 上跑 5 点，看图判断。

### 证据 2：三种模型族是否收敛到同一水平

```
Ridge（线性） / RF（bagging 树） / HistGBDT（boosting 树）
```

三者的归纳偏置差别很大。如果**三种都落在 0.75~0.80**，说明限制来自**特征里的信息量**，而不是模型能力。此时换更复杂的模型收益有限。

反过来，如果 GBDT 明显甩开线性模型（比如 0.65 vs 0.79），说明"线性假设"是瓶颈，天花板还没到。

### 证据 3：相似分子对的溶解度差异（噪声地板）

思路：两个 **Morgan 指纹 Tanimoto 相似度 > 0.9** 的分子，2D 结构几乎一样。它们的 `logS` 差异，基本就是"结构信息能解释的部分已经到顶"之后剩下的噪声。

```python
# 伪代码
# 1. 用指纹两两算 Tanimoto（893 条 → 约 40 万个分子对，可接受）
# 2. 取相似度 > 0.9 的对
# 3. 统计 |Δy| 的中位数和分位数
```

**判读**：

- 如果高相似分子对的 `|Δy|` 中位数就有 0.4~0.6 → 这部分误差**任何 2D 模型都学不到**（差异来自晶型、构象、测量误差）
- 若你的 CV RMSE 是 0.79，且噪声地板是 0.5，那"可学习空间"只剩 √(0.79² − 0.5²) ≈ 0.61 —— 意味着模型其实已经相当接近极限

> 注意：这是**近似**方法，不是严格的噪声估计（结构相似但溶解度不同，也可能是因为确实存在 2D 可描述但模型没学到的因素）。报告里要写明这个局限。

---

## 4. 验收标准

| 项 | 标准 |
|---|---|
| 调参正确性 | Day 1 的 `GridSearchCV` 结果与 W5 手工扫描一致（alpha=10，0.7937） |
| 模型族对比 | Ridge / RF / HistGBDT 各有最优 CV 值，且做了配对检验 |
| 嵌套 CV | 给出"直接调参"与"嵌套 CV"的差值 |
| 学习曲线 | `data/learning_curve.png` 生成，能读出"平/未平" |
| 噪声地板 | 给出高相似分子对的 `\|Δy\|` 统计量并说明局限 |
| 结论 | 一句话能说清 0.79 是否天花板，附三条证据 |
| 工程质量 | `pytest -q` 全绿；`train.py` 行为不变；产物不入库 |

---

## 5. 成本控制（重要）

本机内存紧张（曾因 BLAS 线程池触发 OOM），且 RF/GBDT 比 Ridge 慢一个量级。

| 场景 | 建议 |
|---|---|
| 环境变量 | 先设 `OPENBLAS_NUM_THREADS=1`、`OMP_NUM_THREADS=1` |
| RF 网格 | 控制在 **9 组以内**（3 × 3），`n_estimators=100` 试跑 |
| HistGBDT | 默认参数先跑通，再小网格（`learning_rate × max_depth`，6 组） |
| 嵌套 CV | 只对**最终选定的 1 个模型**做，不要对三个模型族都做 |
| 学习曲线 | `train_sizes` 5 点 × 5 折 = 25 次拟合，RF 建议换 Ridge 或 HistGBDT 跑 |
| 单次运行 | 超过 10 分钟就缩小网格或减少折数，不要硬等 |

**预估**：Day 3 约 15~25 分钟，Day 4 约 20~30 分钟（含嵌套 CV）。若明显超时，优先砍网格而不是砍折数（折数影响可比性）。

---

## 6. 纪律与边界

1. **test 集整周不动**。W6 全部实验只在训练集内做 CV。最终模型确定后，才用 test 报一次
2. **调参与评估必须分离**。凡是在同一套折上"选完就报"的，都要额外跑一次嵌套 CV 并注明差值
3. **不为 0.01 的差异调参**。CV 折间标准差约 0.05，均值标准误约 0.023；小于 0.02 的改善要过配对检验
4. **结论优先于数字**。"0.79 已是天花板"和"0.79 还能再压到 0.72"都是有价值的结论，前提是证据链完整
5. **不引入新依赖**。RF/HistGBDT 都在 sklearn 内，不装 XGBoost/LightGBM（W7 之后再考虑）

---

## 7. 与前后的衔接

- **承 W5**：特征方案已定（`C_both` 不缩放），本周只在这个基础上调模型
- **启 W7**：W7 进入分子图与 GNN。本周的天花板结论会成为"GNN 到底有没有必要"的对照基线——如果 GBDT 已经把 CV 压到 0.7，GNN 的收益空间就很有限
- **遗留**：W2 总结正文仍待补；`fpSize` 是否过大（264 位从未命中）可作为可选优化，但不属 W6 主线
