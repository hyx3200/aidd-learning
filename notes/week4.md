# W4 复盘：机器学习基线

## Day 1 记录

- 数据：ESOL（Delaney），1128 行 × 10 列
- 目标列 y：`measured log solubility in mols per litre`
- y 分布：mean -3.05，std 2.10，min -11.60，max 1.58
- 清洗：1128 → 标准化 1128（无无效）→ 去重 1117（删 11 条）
- 划分：`test_size=0.2, random_state=42`，train 902 / test 226
- 产物：`data/esol_raw.csv`、`esol_clean.csv`、`esol_train.csv`、`esol_test.csv`
- 参照尺：RMSE 若接近 std 2.10，等于没学；目标 < 1.5，良好 0.6~0.9

## 三问（自答）

1. 这个任务是回归还是分类？X 和 y 分别是什么？
2. 为什么 `smiles` 不能直接作为模型的输入？
3. 为什么必须先划分训练/测试集，而且划分要固定 `random_state`？

⟨待填：用自己的话回答⟩

## Day 2–5

⟨待续⟩
