# AI制药学习

AI 制药方向学习记录。W1 环境与 RDKit 基础 → W2 分子表示与 ChEMBL 数据集 → W3 数据处理工程化（包、流水线、测试）。

## 目录结构

```
aidd/                  # W3 包：chem.py（标准化）、data_utils.py（读写/清洗/去重/报告）
tests/                 # pytest 用例（7 个）
pipeline.py            # W3 命令行入口
build_dataset.py       # W2：ChEMBL 拉数 + 描述符 + Morgan 指纹
w2_smiles.py           # W2：canonical SMILES、手性、解析防御
test_rdkit.py          # W1：环境验收
smiles_practice.py     # W1：批量绘制 2D 结构
inchi_convert.py       # W1：SMILES ↔ InChI / InChIKey
conformer.py           # W1：3D 构象 + 力场优化
review_test.py         # W1：闭卷复盘自测
notes/                 # 周记与函数手册（week1.md、week2_functions.md 等）
docs/                  # W3 手册与学习指南
PLAN/                  # 路线图与每周计划
STATUS.md              # 唯一进度真相源
molecules/             # 生成物（不提交）
```

## 环境
Python 3.10.22 + RDKit 2026.03.6 + Open Babel 3.2.1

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

## 学习进度
- [x] W1：Python/Conda、RDKit 安装、Git/GitHub、SMILES/InChI、3D 构象、复盘
- [x] W2：分子表示与手性、Lipinski 描述符、子结构匹配、Morgan 指纹、ChEMBL API、数据体检
- [x] W3：模块化与 import、化学标准化、dtype 与向量化、`aidd` 包与 CLI、pytest 与交付
- [ ] W4：待制定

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

期望 `7 passed`。