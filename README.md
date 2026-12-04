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
python train.py --n-estimators 300 --metrics data/metrics_300.csv
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--train` | `data/esol_train.csv` | 训练集 |
| `--test` | `data/esol_test.csv` | 测试集 |
| `--model` | `models/rf.joblib` | 模型输出路径 |
| `--metrics` | `data/metrics.csv` | 指标输出路径 |
| `--n-estimators` | `100` | 树的数量 |

### 产物与结果

- `models/rf.joblib`：约 1.7 MB，`joblib` 压缩存储
- `data/metrics.csv`：train / test 两行指标

| 划分 | RMSE | MAE | R² |
|---|---|---|---|
| 训练集 | 0.5132 | 0.3537 | 0.9404 |
| 测试集 | **1.0829** | 0.8038 | 0.7231 |

验收线测试集 RMSE < 1.5，已达标。树数 50/100/300 的测试 RMSE 分别为 1.09/1.08/1.09，差异在单次划分噪声内，故取 100。