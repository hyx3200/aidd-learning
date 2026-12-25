# W4 计划：机器学习基线——分子溶解度预测

> 前置状态：W1–W3 已完成（`aidd` 包 + `pipeline.py` + pytest 7 绿）
> 本周目标：用 ESOL 数据集训练随机森林，预测 logS，**测试集 RMSE < 1.5**
> 依赖已就绪：scikit-learn 1.7.2、matplotlib、joblib（2026-11-26 安装并验证）
> 数据源已验证可访问：ESOL 1128 行 × 10 列

## 〇、本周与目标岗位的对应关系（Day 1 先看）

| 项 | 内容 |
|---|---|
| 岗位实际工作 | 用现有特征训基线模型；在留出集算指标；写清"能干什么、不能干什么" |
| 对应技能 | sklearn `fit/predict`、RMSE/MAE/R² 的量纲含义、train/test 隔离 |
| JD 用语 | "熟练使用 Excel、统计分析工具"；面经："项目一看就是网上找的，没有自己的分析思路" |
| 前置要求 | 均值、标准差、分位数；"误差"与"偏差"的区别 |
| 这周最值钱的产出 | "基线 + 指标 + 边界"三件套——就是那条面经里说的"自己的分析思路" |

完整对照见 [job_mapping.md](job_mapping.md#w4--建模基线与评估指标)。

## 一、整体框架

```
Day 1  问题框架 + 数据     → 知道 X/y 是什么，数据洗干净、划分好
Day 2  第一个模型          → 指纹 → 随机森林 → 能预测
Day 3  评估指标            → RMSE/MAE/R²，看懂过拟合
Day 4  工程化              → features.py / model.py / train.py CLI
Day 5  测试与交付          → pytest ≥ 12 例 + 基线报告 + 复盘
```

依赖关系：Day 1 的数据划分质量决定 Day 3 的指标是否可信；Day 2 的特征函数会成为 Day 4 的 `features.py`。

## 二、五天总览

| 天 | 主题 | 产物 | 验收核心 |
|---|---|---|---|
| Day 1 | 问题框架与数据 | `data/esol_clean.csv`、`esol_train.csv`、`esol_test.csv` | 能口述 X/y；划分比例与 random_state 正确 |
| Day 2 | 第一个模型 | `w4_baseline.py` | 跑通 fit/predict，输出预测与真实值对照 |
| Day 3 | 评估指标 | 指标表 + 预测散点图 | 测试集 RMSE < 1.5；能说出训练/测试分数差异的含义 |
| Day 4 | 工程化 | `aidd/features.py`、`aidd/model.py`、`train.py`、模型文件 | 一条命令产出模型与 `data/metrics.csv` |
| Day 5 | 测试与交付 | 测试 ≥ 12 例、README/STATUS 更新、`notes/week4.md` | 全绿 + 基线报告 + 提交 |

## 三、Day 1 分步（约 1.5 小时）

### 1.1 获取 ESOL 数据（15 min）

新建 `w4_day1.py`：

```python
import pandas as pd

URL = "https://raw.githubusercontent.com/deepchem/deepchem/master/datasets/delaney-processed.csv"

# TODO 1.1-1：pd.read_csv(URL) 读入，打印 shape 和列名
# TODO 1.1-2：保存到 data/esol_raw.csv（index=False）
```

验收：`data/esol_raw.csv` 存在，1128 行 × 10 列。

### 1.2 认识任务（15 min）

- **回归**：预测连续值（logS）；**分类**：预测类别。本周是回归。
- **X（特征）**：分子的数值表示，本周用 Morgan 指纹（Day 2 做）。
- **y（标签）**：`measured log solubility in mols per litre`，即实验测得的 logS。
- 思考：`smiles` 是字符串，模型只认数字，所以必须先特征化。

操作：打印 y 的 `describe()`，记录均值、最小、最大值。

验收：能回答"这一列里数值越大，溶解度越高还是越低"。

### 1.3 用 aidd 清洗（25 min）

```python
from aidd.data_utils import clean_smiles, dedup

# TODO 1.3-1：clean_smiles(df) → dedup(df)，打印每步行数
# TODO 1.3-2：保存 data/esol_clean.csv
```

验收：无异常；记录 清洗前 / 清洗后 / 去重后 三个行数。

### 1.4 划分训练/测试集（25 min）

新函数：`sklearn.model_selection.train_test_split`

```python
from sklearn.model_selection import train_test_split

train, test = train_test_split(df, test_size=0.2, random_state=42)
```

| 参数 | 含义 |
|---|---|
| `test_size=0.2` | 20% 作测试集 |
| `random_state=42` | 固定随机种子，保证每次划分一致 |
| `shuffle` | 默认 True，划分前打乱 |

陷阱：不写 `random_state`，每次结果不同，指标无法复现。

操作：保存 `data/esol_train.csv` 与 `data/esol_test.csv`。

验收：893 / 224 行（1117 × 0.2 = 223.4，向上取整为 224）；能口述"为什么测试集不能参与训练"。

### 1.5 笔记与状态（5 min）

`notes/week4.md` 写三行：X 是什么、y 是什么、为什么先划分再训练。
更新 `STATUS.md`。

## 四、Day 2–5 要点（到当天再展开）

- **Day 2**：`rdFingerprintGenerator` 批量转 int8 矩阵 → `RandomForestRegressor(n_estimators=100, random_state=42)` → `fit` / `predict`
- **Day 3**：`mean_squared_error`（注意 `squared=False` 的用法变化）、`mean_absolute_error`、`r2_score`；matplotlib 画预测-真实散点图
- **Day 4**：`features.py`（smiles 列表 → int8 矩阵）、`model.py`（train/evaluate）、`train.py` CLI、`joblib.dump`
- **Day 5**：特征与模型测试各 2–3 例；`notes/week4.md` 复盘；提交

## 五、本周验收清单

- [ ] 测试集 RMSE < 1.5
- [ ] `random_state` 固定，结果可复现
- [ ] `python train.py` 一条命令产出模型与指标
- [ ] `python -m pytest -q` ≥ 12 passed
- [ ] `notes/week4.md` 有三问答案

## 进度追踪

| 天 | 状态 | 完成日期 | 卡点 |
|---|---|---|---|
| Day 1 | ✅ 已完成 | 2026-11-30 | 1128 → 1117（去重 11 条）；train 893 / test 224 |
| Day 2 | ✅ 已完成 | 2026-11-30 | X=(893,2048) int8，1.83 MB；随机森林跑通，前 5 条预测误差 0.1~1.3 |
| Day 3 | ⬜ 未开始 | | |
| Day 4 | ⬜ 未开始 | | |
| Day 5 | ⬜ 未开始 | | |
