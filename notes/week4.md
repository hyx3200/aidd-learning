# W4 复盘：机器学习基线

## Day 1 记录

- 数据：ESOL（Delaney），1128 行 × 10 列
- 目标列 y：`measured log solubility in mols per litre`
- y 分布：mean -3.05，std 2.10，min -11.60，max 1.58
- 清洗：1128 → 标准化 1128（无无效）→ 去重 1117（删 11 条）
- 划分：`test_size=0.2, random_state=42`，train 893 / test 224
- 产物：`data/esol_raw.csv`、`esol_clean.csv`、`esol_train.csv`、`esol_test.csv`
- 参照尺：RMSE 若接近 std 2.10，等于没学；目标 < 1.5，良好 0.6~0.9

## 三问（自答）

1. 回归；X 是描述分子的数值（Morgan 指纹），y 是 log(溶解度 mol/L)。
2. `smiles` 只是字符串，模型读不懂，必须先特征化成数字向量。
3. 测试集用来模拟未见数据，参与训练会导致指标虚高；固定 `random_state` 才能复现划分、公平比较实验。

## Day 2 记录

- 特征：Morgan 指纹 radius=2 / fpSize=2048，`ConvertToNumpyArray` 就地填充 int8 数组
- 矩阵：X=(893, 2048) int8，1.83 MB（float64 需 14.6 MB）；y=(893,) float
- 模型：`RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)`
- 前 5 条预测：-2.39/-2.18、-5.01/-5.43、-4.15/-2.84、-4.47/-4.34、-3.74/-3.39（预测/真实）
- 踩坑：`MolFromSmiles(str)` 误传内置类型；`return` 漏写 `X, y`；误读 `esol_raw.csv` 导致 `KeyError: smiles_std`；Day 1 的划分代码当时未写入文件，产物缺失（教训：验收要看产物文件，不能只看打印数字）

## Day 3 记录

- 手算（y_true=[0,1,2], y_pred=[0,2,1]）：MAE 0.667、RMSE 0.816、R² 0
- R² = 0 的含义：和"永远猜平均值"一样好；< 0 则更差
- sklearn 三个指标：`root_mean_squared_error` / `mean_absolute_error` / `r2_score`，参数永远是 `(y_true, y_pred)`
- 全量指标：

| 数据集 | RMSE | MAE | R² |
|---|---|---|---|
| 训练集 | 0.5132 | 0.3537 | 0.9404 |
| 测试集 | 1.0829 | 0.8038 | 0.7231 |

- 测试集 RMSE 1.08 < 1.5，验收达标；训练集 R² 0.94 vs 测试集 0.72，过拟合差 0.22
- 散点图 `data/pred_vs_true.png`：主体沿 y=x，两端明显压缩（真实 -10 时预测约 -6，真实 1.6 时预测约 0.5），无整体偏移
- 结论：树模型对训练集里少见的极端溶解度系统性回归到中间值，这类误差是模型结构性偏差，不是随机噪声
- 踩坑：`evaluate` 里把特征矩阵当预测值传给指标函数（`ValueError: 2048!=1`）；散点图误传 `X_train`（`x and y must be the same size`）

## Day 3 思考题（自己的判断）

⟨待填：真实 -9 预测 -6，误判为难溶 vs 误判为可溶，哪个代价更大？⟩

## Day 4 记录

- `aidd/features.py`：`FP_SIZE`/`RADIUS`/`TARGET` 提为模块常量，`smiles_to_fp` 解析失败返回 `None`，`build_features` 用 `zip` 配对保证 X/y 对齐
- `aidd/model.py`：`train_model` / `evaluate` / `save_model` / `load_model`；`joblib.dump(compress=3)`，模型 1.73 MB
- 浮点比较坑：模型存取后 `np.array_equal` 返回 False，实际差异 1.8e-15（`n_jobs=-1` 并行求和顺序不同），应用 `np.allclose`
- `train.py` 入口脚本必须放项目根目录，放 `aidd/` 里 `import aidd` 会失败
- 超参数对比（同一划分）：

| n_estimators | train RMSE | test RMSE | test R² |
|---|---|---|---|
| 50 | 0.5197 | 1.0925 | 0.7182 |
| 100 | 0.5132 | **1.0829** | 0.7231 |
| 300 | 0.5072 | 1.0933 | 0.7178 |

- 结论：训练集随树数单调变好，测试集在 100 附近见底，300 反而略差；差距 0.01 属于单次划分的噪声
- 多种子复核（只扫树数）：seed 0 差 +0.0040、seed 1 差 -0.0026、seed 42 差 +0.0104，方向不一致
- 正确表述：树数增加只降方差、不改偏差，测试指标在噪声内波动，不应据此选 300 或 50
- 产物：`data/metrics.csv`（train/test 两行）、`models/rf.joblib`

## Day 4 思考题（自己的判断）

- 300 棵树训练更好、测试更差，是泛化 gap 扩大、属方差问题；但需注意 `n_estimators` 增大理论上不应系统性变差，已用多种子复核确认是噪声
- 散点图两端压缩是向均值收缩（shrinkage），属偏差问题，由树的分段常数 + 森林平均结构决定，与树数几乎无关

## Day 5 记录

- 新增 `tests/test_features.py`（5 个测试函数 / 8 个用例）：形状 dtype、6 个非法 SMILES 参数化、跳过无效后 X/y 对齐
- 新增 `tests/test_model.py`（3 例）：指标键与类型、joblib 往返（`np.allclose`）、用假模型测 `evaluate` 的完美预测
- 测试抓到真 bug：`Chem.MolFromSmiles("")` 返回 0 原子空分子而非 `None`，全 0 指纹被当成合法样本；修复为 `mol is None or mol.GetNumAtoms() == 0`
- 教训：手写脚本想不起来测空字符串，参数化会逼出边界值；也让"测试不是形式"这件事变得具体
- 全量：`18 passed in 9.70s`
- README 补 W4 章节（数据、结构、参数、结果表），STATUS 标记 W4 完成

## W4 复盘

1. **最大的认知变化**：模型指标不是只有一个数。训练集 0.94 / 测试集 0.72 的差距、散点图两端的收缩，分别对应方差和偏差，是两种不同的问题，不能混为一谈。
2. **工程上的收获**：`features.py` 和 `model.py` 拆开后，`train.py` 只剩参数解析和编排；测试能只针对一个函数写，不用每次都跑全流程。
3. **还没解决的**：单次划分的指标波动约 ±0.01，超参数比较不可靠；模型对极端溶解度系统性收缩。下一步需要交叉验证与更强的特征/模型。
