# 第一周复盘笔记

日期：2026-11-06
主题：环境搭建 + RDKit 基础 + Git 工作流
运行环境：Windows 11 / Python 3.10.22 / RDKit 2026.03.6 / Open Babel 3.2.1

---

## 4.1 RDKit 核心 API 速查

### 分子对象读写

| 函数 | 作用 | 常用参数 | 返回值 | 备注 |
|---|---|---|---|---|
| `Chem.MolFromSmiles(smi)` | SMILES → 分子对象 | `smi: str` | `Mol` 或 `None` | 解析失败**不会**抛异常，必须判空 |
| `Chem.MolToSmiles(mol)` | 分子对象 → canonical SMILES | `isomericSmiles=True` | `str` | 顺序会被规范化，反推可能和原串不一样但等价 |
| `Chem.MolFromMolBlock(txt)` | MolBlock 文本 → 分子 | `removeHs=True`, `sanitize=True` | `Mol` | 用来从字符串读 SDF 块 |
| `Chem.SDWriter(path)` | 写 SDF 文件 | `path: str` | writer 对象 | 三步：`write(mol)` → 循环 → `close()` |

### 3D 构象

| 函数 | 作用 | 常用参数 | 返回值 | 备注 |
|---|---|---|---|---|
| `Chem.AddHs(mol)` | 给分子加显式氢 | `addCoords=False` | **新 Mol 对象**（不是原地改） | 任何 3D 操作前**必须**先调用 |
| `AllChem.EmbedMolecule(mol, randomSeed=42)` | 生成初始 3D 构象 | `randomSeed` 控制可复现 | `0` 成功 / `-1` 失败 | 失败不是异常，靠返回值判断 |
| `AllChem.MMFFOptimizeMolecule(mol)` | MMFF94 力场优化几何 | `maxIters=2000` | `0` 收敛 / `1` 未收敛 | 原地修改分子坐标，返回值别丢 |

### 描述符与可视化

| 函数 | 作用 | 返回值 | 备注 |
|---|---|---|---|
| `Descriptors.MolWt(mol)` | 分子量 | `float` | 不带 H 时的平均分子量 |
| `Descriptors.MolLogP(mol)` | 脂水分配系数 | `float` | 预测值，不是实验值 |
| `Descriptors.NumHDonors(mol)` / `NumHAcceptors(mol)` | 氢键供体 / 受体数 | `int` | Lipinski 规则会用到 |
| `Draw.MolToImage(mol, size=(250,250))` | 2D 结构转图片 | `PIL.Image` | `.save("path.png")` 存盘 |

### 通用方法（Mol 对象上的）

| 方法 | 返回值 | 备注 |
|---|---|---|
| `mol.GetNumAtoms()` | `int` | 原子总数（加氢后含 H） |
| `mol.GetNumBonds()` | `int` | 键总数 |
| `mol.GetSubstructMatches(pattern)` | `tuple` | 子结构匹配，pattern 也是 Mol 对象 |
| `mol.HasSubstructMatch(pattern)` | `bool` | 是否含某子结构 |

### 典型链路（阿司匹林 3D）

```python
from rdkit import Chem
from rdkit.Chem import AllChem

mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")   # 读 SMILES
mol = Chem.AddHs(mol)                                 # 加氢
AllChem.EmbedMolecule(mol, randomSeed=42)             # 生成 3D
AllChem.MMFFOptimizeMolecule(mol)                     # 力场优化
```

---

## 4.2 本周踩过的三个坑

### 坑 1：conda defaults 与 conda-forge 混装导致 DLL 缺失

**现象**：`from rdkit.Chem import Draw` 报 `DLL load failed while importing rdMolDraw2D`，其他子模块 `Chem`、`Descriptors` 都正常，只有画图相关的挂掉。

**原因**：最初 `conda install -c defaults rdkit` 把 defaults 渠道的 Python 和 conda-forge 的 RDKit 混在一起，两个渠道的编译产物二进制不兼容。

**解决**：删掉旧环境，重新全用 conda-forge 重建：
```powershell
conda create -n aidd -c conda-forge --override-channels python=3.10 rdkit -y
```
之后装任何包都加 `-c conda-forge --override-channels`。

**下次怎么避免**：Windows 上 AI 制药相关的包（RDKit、Open Babel、PyTorch 几乎所有科学计算库）**都在 conda-forge 上维护**，defaults 渠道版本落后且二进制不兼容。一条命令固定通道。

---

### 坑 2：GitHub 添加公钥报"密钥无效"

**现象**：粘贴 `id_ed25519.pub` 到 GitHub SSH and GPG keys 页面，红色提示 "The key is invalid. You must provide an OpenSSH public key format."

**原因**：Windows PowerShell 用 `Get-Content` 读 `.pub` 文件后再粘贴，文件开头被悄悄加了一个 UTF-8 BOM（`EF BB BF` 三字节）。OpenSSH 标准要求公钥必须以 `ssh-ed25519` 开头，BOM 会导致解析失败。

**解决**：用纯文本编辑器（VS Code 打开 `.pub` → 右下角编码 → "使用编码重新保存" → 选 `UTF-8` 无 BOM），或者直接把这行文本完整复制：ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI... 3200365325@qq.com

**下次怎么避免**：在 GitHub/云服务器贴密钥前，用十六进制编辑器看一眼文件头是否以 `73 73 68`（= `ssh`）开头，没有 BOM 就对了。

---

### 坑 3：RDKit SDWriter 写中文路径报 `Bad output file`

**现象**：`Chem.SDWriter("molecules/咖啡因.sdf")` 直接抛 `OSError: File error: Bad output file ...咖啡因.sdf`。先成功的 `阿司匹林.sdf` 被改成了乱码名 `闻玲佳琪醍洛.sdf`，后面的分子全部失败。

**原因**：RDKit 的 `SDWriter` 底层是 C++ `std::fopen`，Windows MSVC 运行时对宽字符路径支持不完整。PIL/Pillow 走 Python 层 `open()` 所以中文名没问题，但 `SDWriter` 不行。

**解决**：**临时文件 + 改名**：
```python
import os, gc, shutil, tempfile

def write_sdf(mol, path):
    fd, tmp = tempfile.mkstemp(suffix=".sdf")   # 英文路径临时文件
    os.close(fd)
    w = Chem.SDWriter(tmp)
    w.write(mol); w.close()
    del w; gc.collect()                          # 释放句柄
    shutil.move(tmp, path)                       # 改名成中文
```

**下次怎么避免**：凡是 C++ 层 API（RDKit、Open Babel 底层函数），默认认为**不支持中文路径**，先写英文临时名再 `os.replace` / `shutil.move` 改过去。

---

## 4.3 我还没搞懂的问题

这些是写完一周脚本后才发现的"想追一下"的点，不必当天解决，留着第二周带着问题往下学。

### 问题 1：为什么 3D 构象一定要先 `AddHs`？

如果不加氢，`EmbedMolecule` 也能跑，但生成的构象不稳定。查文档说是因为"缺少氢的分子被视为刚性体，力场优化无法正确处理氢键"。但具体 MMFF94 力场是怎么依赖氢坐标的，我还没搞清楚。

### 问题 2：`MMFFOptimizeMolecule` 和 `ETKDG` 分别解决什么问题？

`EmbedMolecule` 用的是 ETKDG 算法（Experimental-Torsion Knowledge Distance Geometry），负责**生成初始构象**；`MMFFOptimizeMolecule` 用 MMFF94 力场负责**局部优化**。为什么不能只用力场从头生成？ETKDG 作为初始构象比随机好在哪里？

### 问题 3：InChIKey 为什么只有 27 个字符？

InChI 本身很长，InChIKey 是它的哈希，但 27 字符能表示的分子数远小于已知分子总数，怎么保证不冲突？还是说它不是为唯一标识设计的？

### 问题 4：`MolFromSmiles` 解析失败为什么不抛异常？

RDKit 的设计哲学是"失败返回 None，不是抛异常"。好处是批量解析可以用一行 `[m for m in map(...) if m]`，但坏处是写代码时容易忘记判空，导致后续 `mol.GetNumAtoms()` 直接崩。有没有批量解析的优雅写法？

### 问题 5：Open Babel 和 RDKit 能做的事到底怎么分工？

目前感觉 Open Babel 擅长**格式转换**（SMILES ↔ SDF ↔ XYZ ↔ Mol2），RDKit 擅长**计算**（描述符、3D、子结构匹配）。但两者有功能重叠的地方（都能加氢、都能优化构象），实际项目里该怎么选？
