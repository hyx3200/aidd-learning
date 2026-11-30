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

## Day 3–5

⟨待续⟩
