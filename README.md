# AI制药学习

AI 制药方向学习记录。W1 环境与 RDKit 基础 → W2 分子表示与 ChEMBL 数据集 → W3 数据处理工程化（包、流水线、测试）→ W4 溶解度预测基线（随机森林）。

## 目录结构

```
aidd/                  # 包：chem.py（标准化）、data_utils.py（清洗）、features.py（指纹）、model.py（训练/存取）
tests/                 # pytest 用例（18 个）
pipeline.py            # W3 命令行入口：数据清洗
train.py               # W4 命令行入口：训练溶解度模型
build_dataset.py       # W2：ChEMBL 拉数 + 描述符 + Morgan 指纹
w2_smiles.py           # W2：canonical SMILES、手性、解析防御
w4_day1.py             # W4：ESOL 读入 / 清洗 / 划分
w4_day2.py             # W4：单分子特征与首个随机森林
w4_day3.py             # W4：指标计算
test_rdkit.py          # W1：环境验收
smiles_practice.py     # W1：批量绘制 2D 结构
inchi_convert.py       # W1：SMILES ↔ InChI / InChIKey
conformer.py           # W1：3D 构象 + 力场优化
review_test.py         # W1：闭卷复盘自测
notes/                 # 周记与函数手册（week1.md、week2_functions.md 等）
docs/                  # W3 手册与学习指南
PLAN/                  # 路线图与每周计划
STATUS.md              # 唯一进度真相源
models/                # 模型产物（不提交）
molecules/             # 生成物（不提交）
```

## 环境
Python 3.10.22 + RDKit 2026.03.6 + scikit-learn 1.7.2 + Open Babel 3.2.1

```powershell
conda env create -f environment.yml
conda activate aidd
```

## 脚本用法
| 脚本 | 作用 | 运行 |
|---|---|---|
| test_rdkit.py | 环境验收 | python test_rdkit.py |
| smiles_practice.py | 批量绘制 5 个药物 | python smiles_practice.py |
| inchi_convert.py | 格式互转 | python inchi_convert.py |
| conformer.py | 3D 构象生成 | python conformer.py |
| review_test.py | 闭卷复盘自测 | python review_test.py |
| w2_smiles.py | canonical / 手性 / 解析防御 | python w2_smiles.py |
| build_dataset.py | 拉取 ChEMBL 并生成数据集 CSV | python build_dataset.py |
| pipeline.py | 数据清洗流水线 | python pipeline.py --count 500 |
| train.py | 训练溶解度模型 | python train.py --n-estimators 100 |

## 学习进度
- [x] W1：Python/Conda、RDKit 安装、Git/GitHub、SMILES/InChI、3D 构象、复盘
- [x] W2：分子表示与手性、Lipinski 描述符、子结构匹配、Morgan 指纹、ChEMBL API、数据体检
- [x] W3：模块化与 import、化学标准化、dtype 与向量化、`aidd` 包与 CLI、pytest 与交付
- [x] W4：回归问题框架、随机森林基线、评估指标、特征/模型工程化、测试与交付

## 踩坑记录
- conda defaults 与 conda-forge 混装导致 Draw 报 DLL 缺失 → 全用 conda-forge
- 公钥文件带 BOM 导致 GitHub 报"密钥无效" → 去掉 BOM
- RDKit SDWriter 不支持中文路径 → 写入用 ASCII 临时文件再改名

## W3：数据处理流水线

`aidd` 包 + `pipeline.py`：SMILES 标准化、去重、质量报告。

### 结构

```
aidd/
├── __init__.py        # 包版本号
├── chem.py            # standardize / is_valid
└── data_utils.py      # load_csv / save_csv / clean_smiles / dedup / quality_report
pipeline.py            # 命令行入口（项目根目录）
tests/                 # pytest 用例（7 个）
pytest.ini             # pythonpath = .
```

### 环境

```powershell
conda activate aidd
pip install -r requirements.txt
```

### 运行

```powershell
python pipeline.py --input chembl_dataset.csv --out data/clean.csv --count 500
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--input` | `chembl_dataset.csv` | 输入 CSV，需含 `smiles` 列 |
| `--out` | `data/clean.csv` | 清洗结果输出路径 |
| `--count` | `500` | 处理前 N 行 |

### 产物

- `data/clean.csv`：清洗后的数据，新增 `smiles_std` 列
- `data/quality_report.csv`：8 项质量指标（行数、无效数、唯一数、重复数、MW/LogP/HBD 统计）

### 测试

```powershell
python -m pytest -q
```

期望 `18 passed`。

## W4：溶解度预测基线

ESOL 数据集（1117 个分子）训练随机森林，用 Morgan 指纹预测 logS。

### 数据

| 文件 | 内容 |
|---|---|
| `data/esol_raw.csv` | 原始 1128 行 × 10 列 |
| `data/esol_clean.csv` | 去重后 1117 行，含 `smiles_std` |
| `data/esol_train.csv` / `data/esol_test.csv` | 893 / 224 行，`random_state=42` |

### 结构

```
aidd/
├── features.py        # smiles_to_fp / build_features，FP_SIZE=2048 int8
└── model.py           # train_model / evaluate / save_model / load_model
train.py               # 命令行入口（项目根目录）
```

### 运行

```powershell
python train.py
python train.py --features desc
python train.py --n-estimators 300 --metrics data/metrics_300.csv
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--train` | `data/esol_train.csv` | 训练集 |
| `--test` | `data/esol_test.csv` | 测试集 |
| `--features` | `both` | 特征方案：`fp` / `desc` / `both`（W5 新增） |
| `--model` | `models/rf_{features}.joblib` | 模型输出路径（W5 起按方案命名） |
| `--metrics` | `data/metrics_{features}.csv` | 指标输出路径（W5 起按方案命名） |
| `--n-estimators` | `100` | 树的数量 |

### 产物与结果

- `models/rf_{features}.joblib`：约 1.7 MB，`joblib` 压缩存储
- `data/metrics_{features}.csv`：train / test 两行指标，含 `features` 列

| 划分 | RMSE | MAE | R² |
|---|---|---|---|
| 训练集 | 0.5132 | 0.3537 | 0.9404 |
| 测试集 | **1.0829** | 0.8038 | 0.7231 |

验收线测试集 RMSE < 1.5，已达标。树数 50/100/300 的测试 RMSE 分别为 1.09/1.08/1.09，差异在单次划分噪声内，故取 100。

## W5：特征工程与方案对比

在指纹之外引入 12 个 RDKit 描述符，用 5 折交叉验证 + 配对 t 检验比较三种特征方案。

### 新增模块

```
aidd/
├── descriptors.py     # DESCRIPTOR_FUNCS / build_descriptors（12 个描述符）
└── features.py        # 新增 SCHEME_CHOICES / build_matrix
w5_day2.py ~ w5_day5.py  # 周内实验脚本，非稳定接口，勿当 API 使用
```

### 三种特征方案

| 参数值 | 内容 | 维度 | dtype |
|---|---|---|---|
| `fp` | Morgan 指纹 | 2048 | int8 |
| `desc` | 12 个 RDKit 描述符 | 12 | float64 |
| `both` | 两者按列拼接 | 2060 | float64 |

### 关键结论

5 折 CV（训练集内，`Ridge(alpha=10)`，`KFold(5, shuffle, seed=42)`）：

| 方案 | 预处理 | CV RMSE |
|---|---|---|
| A: fp | raw | 1.2206 ± 0.0937 |
| B: desc | raw | 0.9664 ± 0.0802 |
| **C: both** | **raw** | **0.7937 ± 0.0510** |
| C: both | scaled | 1.0489 ± 0.0767 |
| A: fp | scaled | 1.6360 ± 0.1104 |

1. **C 方案不缩放最优**；对稀疏 0/1 指纹做 `StandardScaler` 显著变差
2. 配对 t 检验（vs C/raw）5 组全部显著，且通过 Bonferroni 校正（最大 p=0.0032 < 0.01）
3. **特征选择是负收益**：`VarianceThreshold` 删 264 位常量指纹后分数不变（0.7937）；`SelectFromModel` 只留 Top-256 反而变差到 0.8512
4. 特征选择若放在 CV 外（用全量数据选）会让分数虚高 0.029

### 测试集结果（只报告一次）

| `--features` | 测试 RMSE | 测试 MAE | 测试 R² |
|---|---|---|---|
| `fp` | 1.0829 | 0.8038 | 0.7231 |
| `desc` | 0.7528 | 0.5245 | 0.8662 |
| **`both`** | **0.7509** | **0.5188** | **0.8669** |

### 产物

| 文件 | 内容 |
|---|---|
| `data/feature_comparison.csv` | 3 方案 × 2 预处理的 CV 汇总（6 行） |
| `data/feature_comparison.png` | 对比条形图（含误差棒） |
| `data/metrics_{features}.csv` | 各方案的 train/test 指标 |
| `models/rf_{features}.joblib` | 各方案模型 |

复现：

```powershell
python w5_day5.py                              # 生成对比表与图
python train.py --features both                # 训练 + 评估 + 落盘
```

### 设计约束

- `build_matrix` **只做无状态构造**；`StandardScaler` / `VarianceThreshold` / `SelectFromModel` 必须放进 pipeline，否则会在 train/test 上各 `fit` 一次造成泄漏
- 模型产物按方案命名，避免三种方案互相覆盖；`metrics.csv` 带 `features` 列，保证可追溯
- `data/metrics_*.csv` 已在 `.gitignore` 中，不入库

## W6：调参与"天花板"判定

**结论：瓶颈在数据量，不在模型。**

| 模型 | 最优参数 | CV RMSE |
|---|---|---|
| Ridge | `alpha=10` | 0.7937 ± 0.0510 |
| RandomForest | `depth=20, leaf=1, max_features=0.3` | 0.6601 ± 0.0646 |
| **HistGB** | `lr=0.2, leaves=10, l2=1.0` | **0.6356 ± 0.0224（嵌套 CV）** |

四条方法学结论：

1. **线性 → 树是质变**（−0.134），**RF → boosting 是量变**（−0.018）
2. **调参未引入乐观偏差**：嵌套 CV 均值 = 内层最优，偏差 −0.0000
3. **学习曲线仍在下降**（末段 −0.0269），加数据比继续调参更有价值
4. 配对检验做多重校正后三族差异均不显著 → 报告给效应量 + CI，不只给 p

复现：

```powershell
python w6_day1.py   # 单参数网格 + 手工对照
python w6_day2.py   # 二维网格 / 随机搜索 / 成本对照
python w6_day3.py   # 三族模型 + 配对 t 检验
python w6_day4.py   # 扩参 + 嵌套 CV + 学习曲线（约 20 分钟）
```

产物：`data/learning_curve.png`、`notes/week6.md`、`notes/week6_functions.md`

**注意**：test 集在 W6 全程未使用，所有结论仅由训练集 893 条得出。
