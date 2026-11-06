# AI制药学习

AI 制药方向学习记录。第一周：环境搭建 → RDKit 基础 → Git 工作流。

## 目录结构
- test_rdkit.py        # 环境验收：阿司匹林基础信息
- smiles_practice.py   # 5 个常见药物 2D 结构批量绘制
- inchi_convert.py     # SMILES ↔ InChI / InChIKey 互转
- conformer.py         # SMILES → 3D 构象 + 力场优化 + SDF 导出
- docs/                # 学习笔记
- molecules/           # 生成物（不提交）

## 环境
Python 3.10.22 + RDKit 2026.03.6 + Open Babel 3.2.1

conda env create -f environment.yml
conda activate aidd

## 脚本用法
| 脚本 | 作用 | 运行 |
|---|---|---|
| test_rdkit.py | 环境验收 | python test_rdkit.py |
| smiles_practice.py | 批量绘制 5 个药物 | python smiles_practice.py |
| inchi_convert.py | 格式互转 | python inchi_convert.py |
| conformer.py | 3D 构象生成 | python conformer.py |

## 学习进度
- [x] 周一：Python + Conda
- [x] 周二：RDKit 安装与测试
- [x] 周三：Git + GitHub
- [x] 周末上午：SMILES/InChI + 3D 构象 + Open Babel
- [x] 周末下午：复盘 + 文档完善

## 踩坑记录
- conda defaults 与 conda-forge 混装导致 `Draw` 报 DLL 缺失 → 全用 conda-forge
- 公钥文件带 BOM 导致 GitHub 报"密钥无效" → 去掉 BOM
- RDKit `SDWriter` 不支持中文路径 → 写入用 ASCII 临时文件再改名