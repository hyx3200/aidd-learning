# 第一周函数速查与深度复习手册

> 归属：W1（环境 + RDKit 基础 + Git）总结
> 覆盖范围：W1 首次使用的接口——RDKit 的分子读写、格式转换、3D 构象、描述符、2D 绘图，以及 `os`/`tempfile`/`shutil`/`gc` 的配套用法。
> 使用方式：写代码查 §1；复习看 §2；搞混了看 §3；自测做 §4；验收对 §5。

---

## 0. 函数地图

W1 的主线：**一个 SMILES 能变成哪些东西**。

```
SMILES 字符串
   │ Chem.MolFromSmiles          （失败返回 None，不抛异常）
   ▼
 Mol 对象 ──┬─ Chem.MolToSmiles          → canonical SMILES
            ├─ Chem.MolToInchi / Key     → InChI / InChIKey
            ├─ Descriptors.MolWt …       → 分子量 / LogP / HBD / HBA
            ├─ Draw.MolToImage           → PIL.Image → .png
            ├─ Chem.SDWriter             → .sdf（3D 坐标）
            └─ Chem.AddHs → AllChem.EmbedMolecule → AllChem.MMFFOptimizeMolecule
                                        → 带坐标的 3D Mol
```

一句话记住：**`MolFromSmiles` 是入口且可能返回 `None`；加氢返回新对象；`Embed`/`MMFF` 用返回码判断成败；`SDWriter` 怕中文路径。**

---

## 1. 速查表（写代码时只看这一节）

### 1.1 分子读写与格式转换

| 函数 | 关键参数 | 返回 | 备注 |
|---|---|---|---|
| `Chem.MolFromSmiles(smi)` | `smi: str` | `Mol` 或 `None` | 失败不抛异常，**必须判空** |
| `Chem.MolToSmiles(mol, isomericSmiles=True)` | `canonical=True` 默认 | `str` | 写法会被规范化 |
| `Chem.MolToInchi(mol)` | — | `str` | 含全部层次信息，较长 |
| `Chem.MolToInchiKey(mol)` | — | `str`（27 字符） | InChI 的定长哈希 |
| `Chem.MolFromInchi(inchi)` | `str` | `Mol` 或 `None` | 与 `MolToInchi` 互逆（结构等价） |
| `Chem.MolFromMolBlock(txt, removeHs=True, sanitize=True)` | 文本块 | `Mol` 或 `None` | 读 SDF/MolBlock 字符串 |
| `Chem.SDWriter(path)` | `path: str` | writer 对象 | 三步：`write` → 循环 → `close()` |
| `writer.write(mol)` / `writer.close()` | — | `None` | 忘记 `close` 会丢尾巴 |

### 1.2 3D 构象

| 函数 | 关键参数 | 返回 | 备注 |
|---|---|---|---|
| `Chem.AddHs(mol, addCoords=False)` | — | **新 Mol** | 3D 前必须加氢，不是原地修改 |
| `AllChem.EmbedMolecule(mol, randomSeed=42)` | `randomSeed` 控制可复现 | `0` 成功 / `-1` 失败 | 失败不抛异常，看返回码 |
| `AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)` | `maxIters` | `0` 收敛 / `1` 未收敛 | **原地修改坐标**，返回值要检查 |

### 1.3 描述符与 2D 绘图

| 函数 | 关键参数 | 返回 | 备注 |
|---|---|---|---|
| `Descriptors.MolWt(mol)` | — | `float` | 平均分子量，含隐式氢 |
| `Descriptors.MolLogP(mol)` | — | `float` | 预测值，不是实验值 |
| `Descriptors.NumHDonors(mol)` | — | `int` | 氢键供体数（Lipinski） |
| `Descriptors.NumHAcceptors(mol)` | — | `int` | 氢键受体数 |
| `Draw.MolToImage(mol, size=(300, 300))` | `size` 像素 | `PIL.Image` | 需 Pillow；`.save("x.png")` 落盘 |

### 1.4 Mol 对象方法

| 方法 | 返回 | 备注 |
|---|---|---|
| `mol.GetNumAtoms()` | `int` | 加氢后包含显式 H |
| `mol.GetNumBonds()` | `int` | 键总数 |
| `mol.GetSubstructMatches(pattern)` | `tuple` of `tuple` | 子结构匹配（W2 用） |
| `mol.HasSubstructMatch(pattern)` | `bool` | 是否含某子结构（W2 用） |

### 1.5 Python 标准库配套

| 函数 | 关键参数 | 说明 |
|---|---|---|
| `os.makedirs(path, exist_ok=True)` | `exist_ok` | 建目录，已存在不报错 |
| `tempfile.mkstemp(suffix=".sdf")` | 返回 `(fd, path)` | 生成英文临时文件名 |
| `os.close(fd)` | — | 关闭文件描述符，避免句柄泄漏 |
| `shutil.move(src, dst)` | — | 改名/移动，跨盘也可 |
| `gc.collect()` | — | 手动触发回收，释放 C++ 句柄前用 |
| `os.replace(src, dst)` | — | 原子替换，Windows 上目标存在也可覆盖 |

### 1.6 环境与 Git（命令行）

| 命令 | 作用 |
|---|---|
| `conda create -n aidd -c conda-forge --override-channels python=3.10 rdkit -y` | 固定 conda-forge，避免 DLL 冲突 |
| `conda activate aidd` | 激活环境 |
| `ssh-keygen -t ed25519 -C "邮箱"` | 生成 SSH 密钥 |
| `git init` / `git add .` / `git commit -m "..."` | 初始化与提交 |
| `git remote add origin git@github.com:用户/仓库.git` | 关联远端 |
| `git push -u origin main` | 首次推送并建立追踪 |

---

## 2. 深度复习（重点接口逐个拆）

### 2.1 `Chem.MolFromSmiles`

来源：<https://www.rdkit.org/docs/GettingStartedInPython.html>

```python
mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")
```

| 项 | 说明 |
|---|---|
| 输入 | SMILES 字符串 |
| 返回 | `Mol` 对象；解析失败返回 `None` |
| 是否抛异常 | **不抛**，批量处理靠判空 |
| 附加参数 | `sanitize=True`（默认，做价态/芳香性检查） |

**示例**

```python
mol = Chem.MolFromSmiles("xxx")
if mol is None:
    print("解析失败")
```

**陷阱**

- 忘判空，下一步 `mol.GetNumAtoms()` 报 `AttributeError: 'NoneType'`。
- `""` 不是 `None`，而是 0 原子的空分子（W4 测试时发现）；判空要加 `mol.GetNumAtoms() == 0`。
- 解析失败会在终端打印红色日志，可用 `RDLogger.DisableLog("rdApp.*")` 静音。

### 2.2 `Chem.AddHs`

```python
mol = Chem.AddHs(mol)
```

| 项 | 说明 |
|---|---|
| 返回 | **新的** Mol 对象 |
| 作用 | 把隐式氢变成显式原子，3D 嵌入与力场需要 |
| 参数 | `addCoords=False`；已有坐标时设 `True` 可给新氢补坐标 |

**陷阱**：写 `Chem.AddHs(mol)` 不接返回值，等于没加氢；后续 `EmbedMolecule` 仍能跑，但构象质量差且误导。

### 2.3 `AllChem.EmbedMolecule`

```python
result = AllChem.EmbedMolecule(mol, randomSeed=42)
```

| 项 | 说明 |
|---|---|
| 算法 | ETKDG（实验扭转知识 + 距离几何） |
| 返回 | `0` 成功；`-1` 失败 |
| `randomSeed` | 固定后同一分子每次构象一致，便于复现 |

**示例**

```python
if AllChem.EmbedMolecule(mol, randomSeed=42) == -1:
    print("构象生成失败，跳过")
```

**陷阱**：把返回值当布尔用（`-1` 在 Python 里为真）；忘记 `randomSeed` 导致结果不可复现。

### 2.4 `AllChem.MMFFOptimizeMolecule`

```python
status = AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
```

| 项 | 说明 |
|---|---|
| 作用 | 用 MMFF94 力场做局部几何优化 |
| 返回 | `0` 收敛；`1` 达到迭代上限未收敛 |
| 副作用 | **原地修改** `mol` 的坐标 |

**陷阱**：以为它返回新分子；实际是原地改，返回值只表示收敛状态。`maxIters` 太小会大量返回 1。

### 2.5 `Chem.SDWriter`

```python
writer = Chem.SDWriter("molecules/aspirin.sdf")
writer.write(mol)
writer.close()
```

| 项 | 说明 |
|---|---|
| 输出 | SDF 格式，保留 3D 坐标与属性 |
| 生命周期 | 必须 `close()`，否则缓冲区不落盘 |
| 路径限制 | **不支持中文路径**（C++ 层 `fopen`） |

**中文路径的绕法**

```python
import os, gc, shutil, tempfile

fd, tmp = tempfile.mkstemp(suffix=".sdf")
os.close(fd)
w = Chem.SDWriter(tmp)
w.write(mol)
w.close()
del w
gc.collect()
shutil.move(tmp, "molecules/阿司匹林.sdf")
```

**陷阱**：直接写中文名会抛 `OSError: File error: Bad output file`，而且可能留下乱码名的半成品文件。

### 2.6 `Draw.MolToImage`

```python
img = Draw.MolToImage(mol, size=(300, 300))
img.save("molecules/aspirin.png")
```

| 项 | 说明 |
|---|---|
| 返回 | `PIL.Image.Image` |
| 依赖 | Pillow；conda 装 rdkit 时一般已带 |
| 中文路径 | Pillow 走 Python `open()`，**支持**中文 |

**陷阱**：`size` 是像素元组；忘记 `.save()` 只在内存里。`Draw` 相关模块 DLL 缺失通常是 conda 渠道混装导致（见 week1.md 坑 1）。

### 2.7 `Chem.MolToInchi` / `MolToInchiKey`

```python
inchi = Chem.MolToInchi(mol)
key = Chem.MolToInchiKey(mol)
```

| 项 | 说明 |
|---|---|
| InChI | 分层文本，含连接性、立体、同位素、电荷等 |
| InChIKey | 27 字符定长哈希，`14-10-1` 三段 |
| 用途 | 数据库检索、去重、跨平台交换 |

**陷阱**：InChI 与 SMILES 不是一一对应；`MolFromInchi(MolToInchi(mol))` 得到的 SMILES 可能与原串写法不同但结构等价。

### 2.8 `tempfile.mkstemp` + `os.close`

```python
fd, tmp = tempfile.mkstemp(suffix=".sdf")
os.close(fd)
```

| 项 | 说明 |
|---|---|
| 返回 | `(文件描述符, 绝对路径)` |
| 为何要 `os.close` | `mkstemp` 已打开文件，不关会占用句柄 |
| 为何用临时文件 | 绕开 C++ 层不支持中文路径的问题 |

**陷阱**：直接 `open(tmp, "w")` 在 Windows 上可能因文件被占用失败；先 `os.close(fd)` 再交给其他写入者。

---

## 3. 易混淆对照

### 3.1 `MolFromSmiles` 的三种"失败"

| 输入 | 返回 | 判定方式 |
|---|---|---|
| `"xxx"` | `None` | `mol is None` |
| `""` | 0 原子 Mol | `mol.GetNumAtoms() == 0` |
| 合法结构 | 正常 Mol | 两种都通过 |

### 3.2 `AddHs` 返回新对象 vs `MMFFOptimize` 原地改

| 函数 | 是否原地 | 正确写法 |
|---|---|---|
| `Chem.AddHs(mol)` | 否，返回新对象 | `mol = Chem.AddHs(mol)` |
| `AllChem.MMFFOptimizeMolecule(mol)` | 是，改坐标 | 直接调用，检查返回码 |

**记法**：`Add` 开头的一般返回新对象；`Optimize`/`Embed` 作用于给定分子。

### 3.3 `EmbedMolecule` vs `MMFFOptimizeMolecule`

| | Embed | MMFF |
|---|---|---|
| 目标 | 从无到有生成初始 3D | 在已有坐标上做局部优化 |
| 算法 | ETKDG 距离几何 | MMFF94 力场 |
| 返回 | `0` / `-1` | `0` / `1` |
| 顺序 | 先 Embed | 后 Optimize |

### 3.4 SMILES / InChI / InChIKey

| | 长度 | 可读性 | 用途 |
|---|---|---|---|
| SMILES | 短 | 化学家可读 | 计算、绘图 |
| InChI | 长 | 分层可解析 | 标准化交换、检索 |
| InChIKey | 27 字符 | 不可读 | 数据库主键、去重 |

### 3.5 `SDWriter` vs `Draw.MolToImage` 的中文路径

| | 底层 | 中文路径 |
|---|---|---|
| `SDWriter` | C++ `fopen` | **不支持**，报 `Bad output file` |
| `PIL.Image.save` | Python `open()` | 支持 |

### 3.6 `Descriptors.MolWt` 的口径

| 口径 | 值（阿司匹林） | 说明 |
|---|---|---|
| `MolWt` | 180.16 | 平均原子量，含隐式氢 |
| `ExactMolWt` | 180.0423 | 单同位素质量，质谱用 |

---

## 4. 自测题

1. `Chem.MolFromSmiles("xxx")` 会抛异常吗？正确写法是什么？
2. 为什么 3D 构象前必须先 `Chem.AddHs`？它的返回值能忽略吗？
3. `EmbedMolecule` 返回 `-1` 代表什么？能写成 `if not result:` 吗？
4. `MMFFOptimizeMolecule` 返回 `1` 是什么意思？分子被改了吗？
5. `SDWriter` 写 `molecules/咖啡因.sdf` 报错，最省事的绕法是什么？
6. InChIKey 27 个字符，会不会冲突？
7. `MolToInchi` 再 `MolFromInchi` 回来，SMILES 一定和原来一样吗？
8. `Draw.MolToImage` 和 `Chem.SDWriter` 写盘时对中文路径的支持为什么不同？

### 参考答案

1. 不抛，返回 `None`。必须 `if mol is None:` 判空；空字符串还会返回 0 原子对象，需额外判断 `GetNumAtoms() == 0`。
2. 力场与距离几何需要显式氢坐标，否则构象质量差甚至失败；`AddHs` 返回**新对象**，不接返回值等于没加。
3. 构象生成失败。不能写 `if not result`：`-1` 在 Python 中是真值，必须写 `if result == -1`。
4. 达到 `maxIters` 仍未收敛；坐标已被原地修改，只是精度不够。
5. 先写英文临时文件（`tempfile.mkstemp`），关闭 writer 并用 `gc.collect()` 释放句柄，再 `shutil.move` 改成中文名。
6. 它是哈希而非编码，理论上可能冲突，但 27 字符（`14-10-1`）空间足够大，工程上视为唯一；不同 InChI 版本/质子化状态可能改变最后一位。
7. 不一定。结构等价，但 canonical SMILES 的写法可能与原串不同。
8. `SDWriter` 走 C++ `fopen`，Windows 下宽字符路径支持不完整；Pillow 走 Python 层 `open()`，支持 Unicode。

---

## 5. 验收清单（W1 收尾）

- [x] `python test_rdkit.py` 输出原子数、键数，说明环境可用
- [x] `python smiles_practice.py` 批量绘出 5 个药物的 2D 图
- [x] `python inchi_convert.py` SMILES ↔ InChI / InChIKey 互转成功
- [x] `python conformer.py` 生成 3D 构象并写出 SDF
- [x] `python review_test.py` 闭卷复现 3D 流程
- [x] Git 仓库建好并推送 GitHub，SSH 免密可用
