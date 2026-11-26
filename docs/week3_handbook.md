# W3 数据工程 · 五天执行手册

> 配套 `PLAN/week3.md` 使用：`week3.md` 管进度与验收，本手册管"每个知识点怎么学、怎么敲、怎么验"。
> 学习对象：有 Python 基础，已完成 W1/W2。
> 目录约定：交付物写 `E:\aidd-learning`；跟敲练习写 `E:\Eaidd-learning.hyx3200`。
> 执行环境：`conda run -n aidd python xxx.py`（或先 `conda activate aidd`）。

## 本周概览

| 项目 | 内容 |
|---|---|
| 主题 | 数据工程：把 W2 脚本重构成可复用包，加入化学清洗与单测 |
| 总时长 | 15h（3 晚 × 1.5h + 周末 2 段 × 5h） |
| 最终产物 | `aidd/` 包 + `pipeline.py` CLI + `tests/` 全绿 + `requirements.txt` |
| 本周一句话 | **数据不干净，模型全白搭；代码不复用，每周重写一遍。** |

五天节奏：

| 天 | 时间 | 主题 | 当天必须留下的东西 |
|---|---|---|---|
| Day 1 | 周一晚 1.5h | 模块化与 import | `w3_module_demo.py`、`w3_caller.py`、`mypkg/` |
| Day 2 | 周二晚 1.5h | 化学标准化 | `w3_standardize.py` + 两个相似度数值 |
| Day 3 | 周三晚 1.5h | dtype 与内存 | `w3_dtype.py` + 三组实测数字 |
| Day 4 | 周末上午 5h | 搭建 `aidd` 包 | 包骨架 + `pipeline.py` 跑通 |
| Day 5 | 周末下午 5h | 单测 + 文档 + 提交 | `pytest -q` 全绿 + 推送 |

---

## Day 1（周一晚 1.5h）：模块化与 import 机制

### 知识点 1：模块、包、命名空间包

**来源**

- [Python 官方教程 · 模块](https://docs.python.org/zh-cn/3/tutorial/modules.html)
- [Python 语言参考 · import 系统](https://docs.python.org/zh-cn/3/reference/import.html)
- [PEP 420 · 隐式命名空间包](https://peps.python.org/pep-0420/)

**概念**

| 名称 | 定义 | 例子 |
|---|---|---|
| 模块 module | 一个 `.py` 文件 | `w3_module_demo.py` |
| 包 package | 含 `__init__.py` 的目录，可 `import 包.模块` | `aidd/chem.py` |
| 命名空间包 | 无 `__init__.py` 也能被导入（PEP 420），但没有包级属性 | 空的 `mypkg/` |

**关键行为**

- `import` 会执行模块的**顶层代码一次**，结果缓存在 `sys.modules`；再次 import 不会重复执行。
- 所以"顶层直接 print / 直接跑逻辑"会让 import 产生副作用——这是 W2 脚本不能复用的第一个原因。
- 没有 `__init__.py` 时，`import mypkg` 仍成功（命名空间包），但 `mypkg.__version__` 会报 `AttributeError`。这是本周已踩的坑。

**最小示例**

```python
# w3_module_demo.py
def add(a, b):
    return a + b

if __name__ == "__main__":
    print("直接运行，测试 add:", add(1, 2))
```

```python
# w3_caller.py
import w3_module_demo
print(w3_module_demo.add(3, 4))
```

运行 `python w3_caller.py`，输出里**不应出现**"直接运行"那一行。

### 知识点 2：`if __name__ == "__main__"`

**来源**：[Python 官方文档 · `__main__`](https://docs.python.org/zh-cn/3/library/__main__.html)

- 直接运行脚本时，该模块的 `__name__` 是 `"__main__"`。
- 被 import 时，`__name__` 是模块名（如 `"w3_module_demo"`）。
- 所以这行守卫的作用是：**只在直接运行时执行测试/CLI 代码，被 import 时保持安静。**

### 知识点 3：`sys.path` 与名字遮蔽

**来源**：[Python 官方文档 · `sys.path`](https://docs.python.org/zh-cn/3/library/sys.html#sys.path)

- `python 脚本.py` 时，`sys.path[0]` 是**脚本所在目录**。
- 因此脚本目录下若有一个 `random.py`，`import random` 会先命中它，标准库被遮蔽。
- 排错口诀：`print(sys.path)` 看顺序；`print(模块.__file__)` 看实际加载了谁。

**练习 2 的正确做法**：建一个只打印一句话的 `random.py` → 运行 `import random` 验证命中本地文件 → **立刻删除** → 再验证恢复正常。

### 当天练习

| # | 练习 | 通过标准 |
|---|---|---|
| 1 | `mean([])` 抛 `ZeroDivisionError`，加 `try/except` 与 docstring | 传空列表返回 `None` 或给出明确提示，不崩 |
| 2 | 故意建 `random.py`，验证当前目录优先于标准库 | `random.__file__` 指向本地文件；验证后已删除 |
| 3 | `mypkg/__init__.py` + `mypkg/mathx.py`，从上级目录导入 | 输出 `包版本: 0.1.0` 与 `3 10` |

**操作步骤**

```powershell
cd E:\Eaidd-learning.hyx3200
conda run -n aidd python w3_caller.py
conda run -n aidd python w3_use_pkg.py
```

**当天验收**

- [ ] `w3_caller.py` 输出中没有"直接运行"两行
- [ ] 能口述名字遮蔽原理，`random.py` 已删
- [ ] `w3_use_pkg.py` 输出 `包版本: 0.1.0` 与 `3 10`

---

## Day 2（周二晚 1.5h）：化学数据标准化

### 为什么必须做

同一个分子在数据库里常有多种写法：

| 写法 | 例子 |
|---|---|
| 游离酸 | `CC(=O)Oc1ccccc1C(=O)O` |
| 盐酸盐 | `CC(=O)Oc1ccccc1C(=O)O.Cl` |
| 钠盐 | `CC(=O)Oc1ccccc1C(=O)[O-].[Na+]` |
| 水合物 | `CC(=O)Oc1ccccc1C(=O)O.O` |
| 芳香/Kekulé | `c1ccccc1` / `C1=CC=CC=C1` |

不标准化的直接后果：**同一分子被当成多条记录**，训练集里重复计权、去重失效、切分数据时同一个分子同时出现在 train 和 test，指标虚高。

### 知识点 1：`rdMolStandardize` 四件套

**来源**

- [RDKit API · rdMolStandardize](https://www.rdkit.org/docs/source/rdkit.Chem.MolStandardize.rdMolStandardize.html)
- [RDKit 源码 · MolStandardize](https://github.com/rdkit/rdkit/tree/master/Code/GraphMol/MolStandardize)

| 步骤 | 作用 | 典型输入 → 输出 |
|---|---|---|
| `Cleanup` | 修正常见"脏"官能团写法（硝基、亚砜、磷酸等） | 让后续步骤在规范结构上工作 |
| `LargestFragmentChooser.choose` | 只保留最大有机片段，去掉盐/溶剂 | `阿司匹林.Cl` → 阿司匹林 |
| `Uncharger.uncharge` | 中和残留电荷 | `C[NH3+]` → `CN` |
| `MolToSmiles(canonical=True)` | 输出唯一写法 | `C1=CC=CC=C1` → `c1ccccc1` |

**顺序不可调换**（RDKit 官方标准化流水线的顺序）：

```
MolFromSmiles → Cleanup → LargestFragmentChooser → Uncharger → MolToSmiles(canonical)
```

原因：

1. `Cleanup` 放最前：先把异常价态/官能团写法修正，否则后面选片段或中和可能报错。
2. 先去盐再中和：先扔掉不关心的离子片段，只对保留下来的主片段做电荷中和，避免把即将丢弃的离子也处理一遍。
3. 最后才 canonical：前面结构还在变，提前 canonical 没有意义。

### 知识点 2：canonical SMILES 的能力边界

- 只统一"同一种结构的写法"（原子顺序、环闭合编号、芳香/Kekulé）。
- **不解决**盐、电荷、水合物、互变异构。
- 因此：**标准化的目的是"同一物质同一字符串"，canonical 只是最后一步。**

### 最小示例

```python
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

_lfc = rdMolStandardize.LargestFragmentChooser()
_uncharger = rdMolStandardize.Uncharger()

def standardize(smiles: str) -> str | None:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = rdMolStandardize.Cleanup(mol)
    mol = _lfc.choose(mol)
    mol = _uncharger.uncharge(mol)
    return Chem.MolToSmiles(mol, canonical=True)
```

### 练习 1：跑 9 个用例 + `is_valid()`

脚本：`E:\Eaidd-learning.hyx3200\w3_standardize.py`

本机（RDKit 2026.03.6）实测输出：

| 用例 | 输入 | 输出 |
|---|---|---|
| 阿司匹林 Kekulé | `CC(=O)Oc1ccccc1C(=O)O` | `CC(=O)Oc1ccccc1C(=O)O` |
| 阿司匹林盐酸盐 | `CC(=O)Oc1ccccc1C(=O)O.Cl` | `CC(=O)Oc1ccccc1C(=O)O` |
| 阿司匹林钠盐 | `CC(=O)Oc1ccccc1C(=O)[O-].[Na+]` | `CC(=O)Oc1ccccc1C(=O)O` |
| 苯 Kekulé | `C1=CC=CC=C1` | `c1ccccc1` |
| 苯 芳香 | `c1ccccc1` | `c1ccccc1` |
| 阿司匹林一水合物 | `CC(=O)Oc1ccccc1C(=O)O.O` | `CC(=O)Oc1ccccc1C(=O)O` |
| 食盐 | `[Na+].[Cl-]` | `Cl` |
| 甲胺盐酸盐 | `C[NH3+].[Cl-]` | `CN` |
| 坏输入 | `xxx` | `None` |

`is_valid()` 就是 `Chem.MolFromSmiles(smiles) is not None`；对上面 9 条统计，无效 **1 / 9**。

**注意（实测纠正）**：`[Na+].[Cl-]` 在当前 RDKit 中输出的是 `Cl`，不是 `[Na+]`——两个片段重原子数相同，`LargestFragmentChooser` 按分子量等规则挑中了 Cl。重点不是记住哪个离子被留下，而是：**去盐只会留下一个片段，不会"过滤掉所有无机物"**。

### 练习 2：补 4 个用例

实测输出：

| 用例 | 输入 | 输出 |
|---|---|---|
| 水杨酸钾 | `O=C([O-])c1ccccc1O.[K+]` | `O=C(O)c1ccccc1O` |
| 氯化铵 | `[NH4+].[Cl-]` | `N` |
| 双醋酸钙 | `CC(=O)[O-].CC(=O)[O-].[Ca+2]` | `CC(=O)O` |
| 吡啶 n 写法 | `n1ccccc1` | `c1ccncc1` |
| 吡啶 c 写法 | `c1ccncc1` | `c1ccncc1` |

结论：盐、电荷、芳香写法都被归一；最后两种吡啶写法输出一致。

### 练习 3：标准化前后指纹相似度

**方法**

1. 用**原始** SMILES（未标准化）分别算 Morgan 指纹：`radius=2, fpSize=2048`。
2. 算 Tanimoto 相似度 → 记为标准ized 前。
3. 两条都过 `standardize()`，再算一次 → 标准化后。

```python
from rdkit import DataStructs
from rdkit.Chem import rdFingerprintGenerator

gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)

def tanimoto(a: str, b: str) -> float:
    fa = gen.GetFingerprint(Chem.MolFromSmiles(a))
    fb = gen.GetFingerprint(Chem.MolFromSmiles(b))
    return DataStructs.TanimotoSimilarity(fa, fb)

free_acid = "CC(=O)Oc1ccccc1C(=O)O"
hcl_salt = "CC(=O)Oc1ccccc1C(=O)O.Cl"

print(tanimoto(free_acid, hcl_salt))                       # 标准化前
print(tanimoto(standardize(free_acid), standardize(hcl_salt)))  # 标准化后
```

**本机实测**

| 阶段 | Tanimoto |
|---|---|
| 标准化前（盐酸盐 vs 游离酸） | **0.9600** |
| 标准化后 | **1.0000** |

解释：盐酸盐多出一个 Cl 片段，改变了部分原子环境对应的指纹位，所以不是 1；标准化把 `.Cl` 去掉后两条 SMILES 完全相同，指纹逐位相同，Tanimoto 必然是 1.0。

**关键认知**：标准化必须在算指纹/描述符**之前**做。先算指纹再标准化，等于把盐形式的特征喂给模型。

### 当天验收

- [ ] `.Cl` 盐形式输出等于游离酸
- [ ] `C1=CC=CC=C1` 与 `c1ccccc1` 输出相同
- [ ] 练习 3 两个相似度数值已记录（0.9600 → 1.0000）

---

## Day 3（周三晚 1.5h）：NumPy dtype 与内存

### 知识点 1：dtype 决定内存

**来源**

- [NumPy 官方文档 · Data types](https://numpy.org/doc/stable/reference/arrays.dtypes.html)
- [NumPy 官方文档 · ndarray.nbytes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.nbytes.html)

10000 × 2048 的指纹矩阵：

| dtype | 单值字节 | 矩阵占用 | 相对 int8 |
|---|---|---|---|
| float64 | 8 | 163.84 MB | 8× |
| float32 | 4 | 81.92 MB | 4× |
| int8 | 1 | 20.48 MB | 1× |

**关键**：指纹每一位只有 0/1，用 float64 存是纯浪费。读 CSV 时 pandas 默认推成 `int64`，必须显式转换。

### 知识点 2：向量化 vs Python 循环

**来源**：[NumPy 官方文档 · Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html)

```python
import numpy as np, time

fp = np.random.randint(0, 2, size=(10000, 2048), dtype=np.int8)

t0 = time.perf_counter()
loop_sum = [sum(row) for row in fp.tolist()]
t1 = time.perf_counter()

vec_sum = fp.sum(axis=1)
t2 = time.perf_counter()

print(f"循环: {t1 - t0:.3f}s, 向量化: {t2 - t1:.4f}s")
```

预期差距 50~200 倍。原因：Python 循环是逐个对象解释执行，`fp.sum(axis=1)` 走 C 层连续内存。**行数越多，差距越明显。**

### 知识点 3：pandas 类型优化的适用边界

**来源**

- [pandas 官方文档 · Categorical data](https://pandas.pydata.org/docs/user_guide/categorical.html)
- [pandas 官方文档 · dtypes](https://pandas.pydata.org/docs/user_guide/basics.html#dtypes)

`category` 不是万能省内存：

- 低基数列（重复值多）→ 省：`hbd`（20 个不同值）、`hba`（26 个）。
- 高基数列（几乎每条都不同）→ **可能更费**：`chembl_id`、`smiles` 各 10000 个唯一值，转 category 后要额外维护唯一值索引。

本机实测 `chembl_dataset.csv`（10000 行 × 6 列，pandas 2.3.3）：

| 操作 | 内存 |
|---|---|
| 原始读取（object/float64/int64） | 1.98 MB |
| 全列 category + float32 + int16 | 2.33 MB（反而变大） |

所以正确的优化是**挑列**：

```python
d = pd.read_csv("chembl_dataset.csv")
d["mw"] = d["mw"].astype("float32")
d["logp"] = d["logp"].astype("float32")
d["hbd"] = d["hbd"].astype("int16")
d["hba"] = d["hba"].astype("int16")
```

元数据表本身很小（MB 级），优化收益有限；**真正的大头是指纹矩阵**：

| 数据 | 优化前 | 优化后 | 节省 |
|---|---|---|---|
| `chembl_fingerprints.csv` 转 NumPy（10000 × 2048） | int64：156.25 MB | int8：19.53 MB | 8×（剩 12.5%） |

这也修正了 `week3.md` 里"真实 CSV 降到 1/3 以下"的说法：对**指纹矩阵**成立（降到 1/8），对**元数据表**不成立。

### 操作步骤

1. 在练习区建 `w3_dtype.py`，先做 dtype 对比：

```python
import numpy as np
for dt in (np.float64, np.float32, np.int8):
    a = np.zeros((10000, 2048), dtype=dt)
    print(dt, f"{a.nbytes / 1024 / 1024:.2f} MB")
```

2. 加循环 vs 向量化的计时，记录两个数字与倍数。
3. 对 `chembl_dataset.csv` 做挑列优化，打印 `memory_usage(deep=True).sum()` 前后值。
4. 对 `chembl_fingerprints.csv`：`pd.read_csv` → `drop(columns=["chembl_id"]).to_numpy()` → 打印 `nbytes` → `.astype(np.int8)` 再打印。

### 当天验收

- [ ] 能说出 `int8` 比 `float64` 省 8 倍，并解释原因
- [ ] 实测循环 vs 向量化的耗时差距（写出倍数）
- [ ] 指纹矩阵实测 156.25 MB → 19.53 MB（约 1/8）

---

## Day 4（周末上午 5h）：搭建 `aidd` 包

### 目标结构

```
E:\aidd-learning\
├── aidd\
│   ├── __init__.py          # __version__ = "0.1.0"
│   ├── chem.py              # standardize / is_valid
│   └── data_utils.py        # load_csv / save_csv / clean_smiles / dedup / quality_report
├── pipeline.py              # argparse + logging
├── data\                    # 已 gitignore
└── requirements.txt
```

### 知识点 1：包级 `__init__.py`

**来源**：[Python 官方教程 · 包](https://docs.python.org/zh-cn/3/tutorial/modules.html#packages)

```python
# aidd/__init__.py
__version__ = "0.1.0"
```

作用：标记这是一个常规包；可放版本号与对外导出。**不要**在 `__init__.py` 里写重逻辑，否则 `import aidd` 就变慢。

### 知识点 2：`chem.py` 的接口设计

把 Day 2 的 `standardize` 与 `is_valid` 搬进包里，要求：

- 顶部 `RDLogger.DisableLog("rdApp.*")`，且在**任何解析前**执行。
- 复用模块级的 `LargestFragmentChooser` / `Uncharger` 实例，不要每次调用都新建。
- 类型标注 + docstring：参数、返回值、无效输入返回 `None`。
- 不要把 `print` 写进库函数——库函数只返回结果，输出交给 CLI。

### 知识点 3：`data_utils.py` 的四个函数

| 函数 | 签名（建议） | 要点 |
|---|---|---|
| `load_csv` | `load_csv(path: str) -> pd.DataFrame` | 只读，不做清洗 |
| `save_csv` | `save_csv(df, path: str) -> None` | `index=False` |
| `clean_smiles` | `clean_smiles(df, col="smiles") -> pd.DataFrame` | **先 `df.copy()`**，新增 `smiles_std` 列，无效行置 `None` |
| `dedup` | `dedup(df, col="smiles_std") -> pd.DataFrame` | 去掉 `smiles_std` 为空与重复 |
| `quality_report` | `quality_report(df) -> dict` | ≥6 项指标 |

`quality_report` 建议指标：总行数、有效数、无效数、缺失数、去重后行数、Lipinski 违规占比。

**为什么必须 `copy()`**：pandas 函数里直接改传入的 DataFrame 会污染调用方数据。Day 5 的单测会专门锁住这一点。

### 知识点 4：`argparse` + `logging` 的 CLI

**来源**

- [Python 官方文档 · argparse](https://docs.python.org/zh-cn/3/library/argparse.html)
- [Python 官方文档 · logging](https://docs.python.org/zh-cn/3/howto/logging.html)

```python
import argparse, logging

def build_parser():
    p = argparse.ArgumentParser(description="AIDD 数据清洗流水线")
    p.add_argument("--input", default="chembl_dataset.csv")
    p.add_argument("--out", default="data/clean.csv")
    p.add_argument("--count", type=int, default=0, help="只处理前 N 条，0 表示全部")
    return p

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = build_parser().parse_args()
    logging.info("input=%s count=%s", args.input, args.count)
```

要点：

- `--count` 默认 0 表示全量，方便先小样本调试。
- 日志走 `logging`，不要用 `print` 刷屏；进度可用 `tqdm`。
- 流水线顺序：`load_csv → 截取 count → clean_smiles → dedup → 写 CSV → 打印质量报告`。

### 操作步骤

```powershell
cd E:\aidd-learning
conda run -n aidd python -c "from aidd.chem import standardize; print(standardize('CC(=O)Oc1ccccc1C(=O)O.Cl'))"
conda run -n aidd python pipeline.py --count 500
```

### 当天验收

- [ ] 上一行命令输出游离酸 `CC(=O)Oc1ccccc1C(=O)O`
- [ ] `pipeline.py --count 500` 有日志 + 质量报告
- [ ] `data/quality_report.csv` 生成，含 ≥6 项指标

---

## Day 5（周末下午 5h）：单元测试 + 文档 + 提交

### 知识点 1：pytest 的三个基本件

**来源**

- [pytest 官方文档 · 入门](https://docs.pytest.org/en/stable/getting-started.html)
- [`pytest.mark.parametrize`](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [fixture](https://docs.pytest.org/en/stable/how-to/fixtures.html)

| 件 | 作用 | 本周用例 |
|---|---|---|
| `assert` | 断言 | `assert standardize(smi) == expected` |
| `parametrize` | 一份代码跑多组数据 | 去盐 3 组、芳香 2 组 |
| `fixture` | 复用测试数据 | 一个样例行 DataFrame |

`tests/` 下不需要 `__init__.py`，但需要让 pytest 找到项目根目录的 `aidd` 包。两种做法：

- 在项目根建 `pytest.ini`，写 `pythonpath = .`；
- 或在根目录执行 `python -m pytest`（`python -m` 会把当前目录加入 `sys.path`）。

### 知识点 2：测试数量怎么凑到 7 个

凑到 `7 passed` 的一种干净分配（pytest 按参数展开计数）：

| 文件 | 测试 | 计数 |
|---|---|---|
| `tests/test_chem.py` | 去盐（盐酸盐、钠盐，参数化 2 组） | 2 |
| | 芳香归一（一个测试里断言两种苯写法输出相同） | 1 |
| | 无效输入返回 `None` | 1 |
| `tests/test_data_utils.py` | 剔除无效 | 1 |
| | 去重 | 1 |
| | 不改入参 | 1 |
| **合计** | | **7** |

不要为了凑数写空断言；如果拆得更细导致数量变化，以覆盖点齐全为准，再同步修改 `week3.md` 里的 `7 passed`。

### 知识点 3：如何测"不改入参"

```python
import pandas as pd
from aidd.data_utils import clean_smiles

def test_clean_smiles_does_not_mutate_input():
    df = pd.DataFrame({"smiles": ["CCO", "xxx"]})
    original = df.copy(deep=True)
    _ = clean_smiles(df)
    pd.testing.assert_frame_equal(df, original)
```

关键：调用后原 `df` 必须没有新增 `smiles_std` 列、没有值变化。

### 操作步骤

1. 写测试文件。
2. 跑：

```powershell
cd E:\aidd-learning
conda run -n aidd python -m pytest -q
```

3. `requirements.txt` 只保留六项：

```
rdkit
pandas
numpy
requests
tqdm
pytest
```

4. `.gitignore` 增加：

```
data/
*.csv
.pytest_cache/
__pycache__/
```

5. 更新 `README.md`：项目结构、环境安装、`pipeline.py` 用法、测试命令。
6. 写 `notes/week3.md`，回答三问：
   - 为什么要做化学结构标准化？举一个不做的具体后果。
   - `if __name__ == "__main__"` 解决什么问题？
   - 单测在数据清洗里为什么特别重要？
7. 提交：

```powershell
cd E:\aidd-learning
git add aidd tests pipeline.py requirements.txt pytest.ini README.md notes/week3.md .gitignore
git commit -m "feat(w3): 化学标准化模块 + 数据流水线 CLI + pytest 单测"
git push
```

### 当天验收

- [ ] `pytest -q` 输出 `7 passed`
- [ ] 有"不改入参"的测试且通过
- [ ] GitHub 上 CSV 未被提交

---

## 全周验收清单

| # | 项 | 验证 | 状态 |
|---|---|---|---|
| 1 | 包结构正确 | `dir aidd` 见 `__init__.py`/`chem.py`/`data_utils.py` | ☐ |
| 2 | 去盐生效 | `.Cl` → 游离酸 | ☐ |
| 3 | 芳香归一 | 两种苯写法输出相同 | ☐ |
| 4 | 坏输入不崩 | `standardize("xxx")` → `None` | ☐ |
| 5 | CLI 可用 | `python pipeline.py --count 500` 正常 | ☐ |
| 6 | 质量报告 | `quality_report.csv` ≥6 项 | ☐ |
| 7 | 单测全绿 | `pytest -q` → 7 passed | ☐ |
| 8 | 不改入参 | 对应测试存在并通过 | ☐ |
| 9 | 依赖清单 | `requirements.txt` 六项 | ☐ |
| 10 | 已推送 | 远端可见 `aidd/` `tests/` `pipeline.py`，无 CSV | ☐ |

## 常见坑速查（本机实测补充）

| 现象 | 原因 / 解决 |
|---|---|
| `AttributeError: __version__` | 缺 `aidd/__init__.py`，被当成命名空间包 |
| `ModuleNotFoundError: aidd` | 不在项目根执行；或加 `pytest.ini` 的 `pythonpath = .` |
| `relative import with no known parent package` | 包内模块不能单独 `python aidd/chem.py` 运行 |
| 终端刷屏 `RDKit ERROR` | `RDLogger.DisableLog("rdApp.*")` 必须在解析前 |
| `[Na+].[Cl-]` 输出 `Cl` | RDKit 2026.03 实测行为，去盐只留一个片段；不要记成固定 `[Na+]` |
| `pytest` 找到 0 个测试 | 文件名必须 `test_*.py`，函数名 `test_*` |
| `git status` 出现 CSV | `.gitignore` 写 `data/` 或 `*.csv` |
| category 反而更占内存 | 该列几乎全唯一；只对低基数列用 category |
