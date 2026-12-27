# W6 函数手册：调参、嵌套 CV 与学习曲线

> 用法：速查表用来"想起来"，深度复习用来"真懂"。
> 标 ★ 的是本周对话中专门追问过的函数，详见第七节。

---

## 一、函数地图

```
调参
  GridSearchCV(est, param_grid, cv, scoring)      穷举笛卡尔积
  RandomizedSearchCV(est, param_distributions, n_iter)  随机抽样
  make_pipeline(...)                              打包预处理+模型
  "passthrough"                                   跳过某一步

评估
  cross_validate(...)      单次 CV（W5）
  KFold(...)               切分器（W5）
  learning_curve(...)      多规模 CV → 学习曲线
  手写嵌套 CV               外层评估 + 内层调参
  root_mean_squared_error  嵌套 CV 里手动打分
  stats.ttest_rel          配对检验

模型
  Ridge(alpha)                          线性，闭式解，快
  RandomForestRegressor(...)            bagging，精确分裂
  HistGradientBoostingRegressor(...)    boosting，直方图分裂，快

工具
  time.perf_counter()      测墙钟耗时
  np.linspace(a,b,n)       等距取 n 个点
  arr.mean(axis=1)         按"折"聚合
```

---

## 二、速查表

| 函数/属性 | 一句话 | 最易踩的坑 |
|---|---|---|
| ★ `GridSearchCV` | 网格搜索 | `best_score_` 是负数 |
| ★ `RandomizedSearchCV` | 随机搜索 | `n_iter` 组 × 折数 = 总拟合次数 |
| ★ `best_estimator_` | 最优模型（已在全量重训） | **比手工重建安全**，含全部构造参数 |
| `best_params_` | 最优参数 dict | **只含搜索维度**，不含固定参数 |
| `cv_results_` | 全部结果 dict of arrays | 转 DataFrame 再看 |
| `rank_test_score` | 名次，1 最好 | 排序用升序，不会写反 |
| ★ `make_pipeline` | 打包步骤 | 步名 = 类名小写 |
| `"passthrough"` | 跳过该步 | 可把预处理做成可搜索维度 |
| `param_grid` 键 | `步名__参数` | 裸名会报 `Invalid parameter` |
| ★ `learning_curve` | 多规模评估 | 返回二维数组；1.0 ≠ 全量 |
| `np.linspace(a,b,n)` | 等距 n 点，含两端 | 与 `arange` 的步长语义不同 |
| `mean(axis=1)` | 消掉第 1 维 | 不写 axis 会变标量 |
| ★ `time.perf_counter()` | 单调计时 | 只有差值有意义 |
| `stats.ttest_rel(a,b)` | 配对 t 检验 | t>0 表示 a 更差（RMSE 场景） |
| `HistGB(early_stopping=)` | 默认 True | 对比实验必须设 False |

---

## 三、深度复习

### 1. `GridSearchCV` 内部六步

```
① param_grid 展开笛卡尔积
② 每组 × 每折：clone → set_params → fit → score
③ 每组汇总 5 折 → mean/std
④ 按 mean 排名 → rank_test_score
⑤ 取最优组 → best_params_
⑥ refit=True：用最优组在全量训练集重训 → best_estimator_
```

**成本公式**：`组数 × 折数 × 单次拟合时间`。跑之前必须估算。

### 2. `param_grid` 的两种键

| 写法 | 含义 | 例子 |
|---|---|---|
| `"standardscaler"` | 替换**整个步骤** | `[StandardScaler(), "passthrough"]` |
| `"ridge__alpha"` | 改该步骤**内部参数** | `[0.1, 1, 10, 100]` |

### 3. 随机搜索的抽样规则

| 值的形式 | 抽样 | 说明 |
|---|---|---|
| 列表 | **无放回** | `n_iter` 超过总组合数会告警并截断 |
| scipy 分布 | 有放回 | 连续参数应该用 `randint`/`loguniform` |

列表会把参数**离散化**，真实最优可能被跳过。

### 4. 嵌套 CV

```python
for tr, te in outer.split(X):
    g = GridSearchCV(est, grid, cv=inner, scoring=S)
    g.fit(X[tr], y[tr])                    # 只在外层训练折调参
    score = root_mean_squared_error(y[te], g.predict(X[te]))
```

衡量的是**"含调参的整套流程"的泛化性能**，不是某一组参数的性能。
外层与内层必须是**不同切分器、不同种子**。

### 5. `learning_curve`

返回 `sizes, tr_scores, va_scores`，后两者形状 `(n_sizes, n_splits)`。

- `train_sizes` 给比例时，`1.0` = **每折训练集大小**（5 折下为 0.8N），不是全量 N
- `shuffle=True` 必须配 `random_state`
- 分数带 `neg_` → 均值取负，std 不取负

### 6. 计时

| 函数 | 测什么 | 何时用 |
|---|---|---|
| `perf_counter()` | 墙钟（含等待） | 用户体感耗时，默认选它 |
| `process_time()` | 进程 CPU | 纯算力消耗 |
| `time()` | 时间戳 | **不要用来计时**，会受校时影响 |

---

## 四、易混淆对照

| 概念 | 区别 |
|---|---|
| `best_params_` vs `best_estimator_` | 前者只含搜索维度；后者含全部构造参数且已重训 |
| `GridSearchCV` vs `RandomizedSearchCV` | 只差第①步：穷举 vs 抽样。属性、refit、取负全同 |
| `mean(axis=1)` vs `mean(axis=0)` | 消掉列 vs 消掉行；学习曲线要消掉"折" |
| `linspace` vs `arange` | 按个数 vs 按步长；后者不含右端点 |
| `passthrough` vs `None` | 都表示跳过该步，推荐显式写 `passthrough` |
| 显著 vs 重要 | p 只说"非噪声"；效应量与 CI 才说"值不值得" |
| 内层最优 vs 嵌套均值 | 前者是调参过程的中间值，后者才是可报告的性能 |

---

## 五、按日自测题（含答案）

### Day 1

**Q1 `best_score_` 为什么是负的？直接当 RMSE 会怎样？**
sklearn 约定分数越大越好，RMSE 取负统一方向。直接用会导致**排序反转**：`-1.02 < -0.79`，会把最差的参数当成最好的。

**Q2 何时写 `ridge__alpha`？**
估计器是 pipeline 时必须带步名前缀；裸模型写 `alpha`。写错在 `fit` 时报 `ValueError: Invalid parameter`，且报错信息列出的"合法参数"不含嵌套写法，别照提示改。

**Q3 `GridSearchCV` 会不会泄漏？**
会。它只负责切数据。若搜索前手动 `fit_transform(X)`，每折验证部分的统计量已泄漏。必须把预处理放进 pipeline。

**Q4 train/test gap 怎么读？**
看"gap + 绝对水平"组合：train 很低 + test 高 + gap 大 = 过拟合；两者都高 + gap 小 = 欠拟合。无绝对阈值。另一个信号：**train RMSE 低于实验测量噪声，基本就是在拟合噪声**。

### Day 2

**Q1 为什么把预处理放进网格参数比跑两个脚本可靠？**
同一套折、同一评分、同一份数据，可比性由代码结构保证。分开跑容易在种子/折法/数据版本上出小差异，而结论常只差 0.02。

**Q2 成本怎么估算？**
`组数 × 折数 × 单次拟合时间`。组数是各参数取值数的**乘积**。先算再跑，是避免网格爆炸的唯一办法。

**Q3 随机搜索 10 组 vs 网格正好 10 组等价吗？**
不等价。网格保证覆盖你指定的点；随机可能漏掉最优点，但在高维/连续参数上效率远高。`n_iter` 接近总组合数时随机无意义。

**Q4 怎么判断某维参数无效？**
把该维固定，看另一维的分数分布是否几乎不变（差异 << std）。本例"缩放"一维则相反：passthrough 全面优于 StandardScaler，是强影响维度。

### Day 3

**Q1 为什么对比时必须 `early_stopping=False`？**
默认 True 会切 10% 训练数据做早停，既减少训练量又隐含调参，使"HistGB 更好"无法归因于算法本身。

**Q2 串行的 HistGB 为何比并行的 RF 快？**
差异不在并行度，在分裂算法：RF 精确遍历唯一值，HistGB 先分箱成 255 桶，单节点复杂度从 O(n_unique·p) 降到 O(255·p)。

**Q3 最优贴边界时何时停止扩网格？**
看三点：分数是否仍明显下降、gap 是否扩大、新值是否物理不可达（如深度超过 log2(n)）。本次扩到 40/None 后最优仍是 20 → 真最优，停止。

**Q4 t=+10 且 p 很小说明什么？**
t>0 表示 a 的 RMSE 更大，即 **a 更差**，且这个差不是噪声。p 不含方向信息，必须先看均值差符号再看 p。

### Day 4

**Q1 嵌套 CV 衡量什么？**
衡量"含调参的整套流程"的泛化性能。外层测试折不参与 fit 也不参与选参。本次实测偏差 −0.0000，因为网格小、组间接近。

**Q2 什么形状说明加数据无用？**
val 曲线末段基本水平（下降 << std），且要结合 gap：平+小 gap+都低=真到顶；平+大 gap=高方差；仍在降+大 gap=数据不足。

**Q3 忘取负的图有什么特征？**
两线都在横轴下方、训练线在验证线上方（位置颠倒）、且会误读为"数据越多误差越大"。

**Q4 嵌套 0.70 vs 内层 0.6419 怎么汇报？**
0.058 是调参乐观偏差。**报 0.70**，0.6419 只能标注为"调参过程内部最优"。同时检查网格是否过大、参数是否稳定、内层折数是否太少。

---

## 六、概念自测（快速版）

1. 网格组数怎么算？→ 各参数取值数相乘
2. `refit=True` 做了什么？→ 用最优参数在全量训练集重训
3. 随机搜索列表值是无放回还是有放回？→ 无放回
4. 嵌套 CV 内外层能否共用切分器？→ 不能
5. `learning_curve` 最大训练量是全量吗？→ 不是，是每折训练集大小
6. std 要不要取负？→ 不要
7. `perf_counter` 的返回值能直接打印吗？→ 只有差值有意义
8. RF 单次拟合为何比 Ridge 慢？→ 闭式解 vs 建 100 棵树

---

## 七、对话延伸学习

### 1. `for i, (tr, te) in enumerate(outer.split(X), 1)`

三件事：切分、编号、解包。
`split` 返回**索引**不是数据，且是**生成器**（lazy）。`start=1` 只为打印好看。
`X[tr]` 是 fancy indexing，**返回新数组**。
坑：`tr/te` 写反不报错；把 `tr` 当数据喂模型不报错；内外层共用切分器会使嵌套失效。

### 2. `enumerate` 的嵌套解包

`a, (b, c) = (1, (2, 3))` 合法。写成 `for i, tr, te in ...` 会报 `expected 3, got 2`。

### 3. 为什么嵌套 CV 不能用 `cross_validate`

它内部只切一次，没有"每折内再做一次完整搜索"的接口，必须手写外层循环。

### 4. `sort_values(...).head().to_string(index=False)`

- `sort_values` 返回新对象，**必须重新赋值**
- 用 `rank_test_score` 排序可免写 `ascending=False`
- `to_string` 不折行不省略；`index=False` 去掉无信息量的行号
- 并列时默认 quicksort 不稳定，需要确定性就加 `kind="stable"`

### 5. `time` 模块的选择

实测：`sleep(0.3)` 时 perf=0.308s、cpu=0.000s；纯计算时两者几乎相等。
计时用 `perf_counter`，因为它单调、不受系统校时影响。
除法用 `max(x, 1e-9)` 防零除。
`cv_results_` 里的 `mean_fit_time` 是单次 fit 均值，与端到端计时口径不同。

### 6. 性能环境

`HistGB` 走 OpenMP，之前为解决 OpenBLAS 内存问题限成单线程后，45 次拟合耗时 190s。
沙箱写权限会导致 `savefig` 报 `PermissionError`，属环境问题而非代码问题。

---

## 八、验收清单

- [x] 单参数网格复现 W5 的 alpha=10 / 0.7937
- [x] 网格结果与手工 `cross_validate` 逐位一致
- [x] 二维网格把预处理纳入搜索空间
- [x] 随机搜索与成本对照（RF 7 倍于 Ridge）
- [x] 三族模型配对 t 检验 + CI
- [x] 扩网格确认 Day 2 的边界判断不成立
- [x] 嵌套 CV 得到偏差 −0.0000
- [x] 学习曲线判定瓶颈在数据量
- [x] 全程未读 test 集
