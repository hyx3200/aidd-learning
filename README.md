# AI制药学习

记录 AI 制药方向的学习过程。

## 环境
- Python 3.10.22（conda 环境 `aidd`）
- RDKit 2026.03.6

创建环境：
```powershell
conda create -n aidd -c conda-forge --override-channels python=3.10 rdkit -y
conda activate aidd
```

## 运行
```powershell
conda activate aidd
python test_rdkit.py
```

预期输出：原子数 13、键数 13、分子量 180.16，并生成 `aspirin.png`。

## 本周计划
- [x] 周一：Python + Conda 环境
- [x] 周二：RDKit 安装与测试
- [ ] 周三：Git + GitHub（进行中）
- [ ] 周末：RDKit 进阶 + Open Babel
