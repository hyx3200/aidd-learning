# AI制药学习

AI 制药方向学习记录。第一周：环境搭建 → RDKit 基础 → Git 工作流。

## 目录结构
- test_rdkit.py        # 环境验收：阿司匹林基础信息
- smiles_practice.py   # 5 个常见药物 2D 结构批量绘制
- inchi_convert.py     # SMILES ↔ InChI / InChIKey 互转
- conformer.py         # SMILES → 3D 构象 + 力场优化 + SDF 导出
- review_test.py       # 闭卷复盘自测
- notes/week1.md        # 第一周复盘笔记
- molecules/           # 生成物（不提交）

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

## 学习进度
- [x] 周一：Python + Conda
- [x] 周二：RDKit 安装与测试
- [x] 周三：Git + GitHub
- [x] 周末上午：SMILES/InChI + 3D 构象 + Open Babel
- [x] 周末下午：复盘 + 文档完善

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