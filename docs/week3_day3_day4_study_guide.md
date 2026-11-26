# W3 Day 3 收尾 + Day 4（周末上午）学习手册

> 生成日期：2026-11-19
> 适用对象：已完成 W3 Day 1、Day 2，Day 3 进行到 3.3 的学习者
> 学习方式：零基础模式——每轮只推进不超过 3 个 TODO，先运行看结果，再解释原理

---

## 零、当前进度快照

| 步骤    | 内容               | 状态   | 实测结果                                                 |
| ----- | ---------------- | ---- | ---------------------------------------------------- |
| 3.1   | dtype 与 `nbytes` | 完成   | float64 163.84 MB / float32 81.92 MB / int8 20.48 MB |
| 3.2   | 循环 vs 向量化        | 部分完成 | 1.66 s vs 0.0122 s，136 倍；但求和有 int8 溢出，需修             |
| 3.3   | 真实 CSV 降 dtype   | 完成   | 2.08 MB → 1.88 MB（约省 9.6%）                           |
| 3.4   | 指纹矩阵转 int8       | 待开始  | 目标 156.25 MiB → 19.53 MiB                            |
| 3.5   | 结论笔记 + STATUS    | 待开始  | 三组数字齐全                                               |
| Day 4 | `aidd` 包 + CLI   | 未开始  | 周末上午 5h                                              |

两个单位要分清：

- **MB（十进制）**：`字节数 / 1e6`
- **MiB（二进制）**：`字节数 / 1024**2`

`PLAN/week3.md` 里 3.4 的 156.25 是 MiB；3.1 的 163.84 是 MB。同一个数据，两种写法。

---

## 一、Day 3 剩余内容（约 55 分钟）

### 1.1 修复 3.2 的 int8 溢出（10 分钟）

**现象**

```
RuntimeWarning: overflow encountered in scalar add
  s += v
```

**原因**

```python
s = 0          # Python int
s += v         # v 是 np.int8
```

NumPy 2.x 的 NEP 50 规则：Python 的 `int` 是"弱类型"，运算结果跟随 NumPy 操作数，所以 `s` 变成 `np.int8`，范围只有 -128~127。一行约 1024 个 1，必然溢出回绕。

**修复**

```python
s = 0
for v in row:
    s += int(v)      # 转成 Python int，不再受 int8 限制
```

**自检**

```python
assert np.array_equal(np.array(row_sums_loop), fp.sum(axis=1))
```

`fp.sum(axis=1)` 内部会把累加器升到 int64，所以向量化那条一直是对的。

**验收**

- 不再出现 RuntimeWarning
- `assert` 通过
- 提速仍在 50 倍以上（Python 循环变慢一点是正常的）

**要记住的一句话**

> dtype 选小了不只省内存，还可能算错；求和、累加这类操作要留意溢出。

---

### 1.2 3.4 指纹矩阵转 int8（20 分钟）

**数据事实**

`E:\aidd-learning\chembl_fingerprints.csv`：

- 10000 行 × 2049 列
- 第 1 列 `chembl_id` 是字符串
- `fp_0` ~ `fp_2047` 是 2048 个 0/1 值，pandas 默认读成 `int64`

**新函数**

`DataFrame.drop(columns=[...])`

```python
fp_df = fp_df.drop(columns=["chembl_id"])   # 返回新表
```

- 陷阱：默认返回新对象，不修改原表。

`DataFrame.to_numpy(dtype=...)`

```python
matrix = fp_df.to_numpy(dtype="int8")
```

- 一次性把整张表转成 NumPy 数组，并指定目标 dtype。
- 陷阱：不加 `dtype` 会保留 int64；转 int8 会复制一份，内存峰值会短暂升高。

**TODO（2 个）**

新建 `w3_day3.4.py`：

```python
import pandas as pd

fp_df = pd.read_csv(r"E:\aidd-learning\chembl_fingerprints.csv")

print("shape:", fp_df.shape)
print("DataFrame 内存:", round(fp_df.memory_usage(deep=True).sum() / 1024**2, 2), "MiB")

# TODO 3.4-1：去掉 chembl_id，转成 int8 的 numpy 数组
# TODO 3.4-2：打印数组 shape、dtype、nbytes / 1024**2
```

**期望**

```
shape: (10000, 2049)
DataFrame 内存: 156.25 MiB 左右
数组: (10000, 2048)
dtype: int8
矩阵内存: 19.53 MiB
```

**常见错误**

| 现象                 | 原因                               |
| ------------------ | -------------------------------- |
| 矩阵变成 (10000, 2049) | 忘了 `drop(columns=["chembl_id"])` |
| dtype 还是 int64     | `to_numpy()` 忘了写 `dtype="int8"`  |
| 内存没降               | 打印的是 `fp_df` 而不是 `matrix`        |

**要记住的一句话**

> 指纹每一位只有 0/1，int8 足够；用 float64 存是 8 倍浪费。

---

### 1.3 3.5 写结论并更新 STATUS（25 分钟）

把三组数字写进 `notes/week3.md`（没有就新建）：

| 结论         | 数字                                                |
| ---------- | ------------------------------------------------- |
| dtype 决定内存 | 同形状 float64 → int8，163.84 MB → 20.48 MB，8 倍       |
| 向量化决定速度    | Python 循环 1.66 s vs NumPy 0.0122 s，约 136 倍        |
| 真实数据要分列处理  | 元数据 2.08 MB → 1.88 MB；指纹矩阵 156.25 MiB → 19.53 MiB |

再回答三个问题，每个写 1~2 句：

1. 为什么指纹矩阵不用 float64？
2. 为什么 `chembl_id`、`smiles` 不适合转 category？
3. Python 循环和 `sum(axis=1)` 的差距来自哪里？

最后更新 `STATUS.md`：Day 3 标为完成，写一条踩坑记录（int8 溢出）。

---

## 二、Day 4（周末上午 5 小时）：把练习变成 `aidd` 包

### 2.1 目标与产物

把 Day 2 的 `standardize`、Day 3 的 dtype 经验，固化成一个可导入、可命令行的包。

最终结构：

```
E:\aidd-learning\
├─ aidd\
│  ├─ __init__.py         版本号
│  ├─ chem.py             化学标准化
│  └─ data_utils.py       读写、清洗、去重、质量报告
├─ pipeline.py            命令行入口
├─ data\
│  ├─ clean.csv
│  └─ quality_report.csv
└─ chembl_dataset.csv     原始数据
```

### 2.2 时间表

| 步骤  | 内容                         | 时间     |
| --- | -------------------------- | ------ |
| 4.1 | 建包骨架                       | 20 min |
| 4.2 | `aidd/chem.py`             | 50 min |
| 4.3 | `aidd/data_utils.py` 读写与清洗 | 60 min |
| 4.4 | 去重与质量报告                    | 60 min |
| 4.5 | `pipeline.py` 命令行 + 日志     | 60 min |
| 4.6 | 跑 500 条并产出文件               | 50 min |

每完成一步，在对话里汇报一次，再进入下一步。

---

### 4.1 建包骨架（20 分钟）

**操作**

1. 在 `E:\aidd-learning` 下新建目录 `aidd`
2. 新建 `aidd/__init__.py`
3. 新建空文件 `aidd/chem.py`、`aidd/data_utils.py`
4. 新建 `data` 目录

**`aidd/__init__.py`**

```python
"""aidd：AI 制药数据处理小工具包。"""

__version__ = "0.1.0"
```

**验收**

```powershell
cd E:\aidd-learning
conda run --no-capture-output -n aidd python -c "import aidd; print(aidd.__version__)"
```

期望输出 `0.1.0`。

**常见错误**

| 现象                            | 原因                          |
| ----------------------------- | --------------------------- |
| `ModuleNotFoundError: aidd`   | 不在 `E:\aidd-learning` 根目录执行 |
| `AttributeError: __version__` | 缺 `__init__.py`，被当成命名空间包    |

---

### 4.2 `aidd/chem.py`（50 分钟）

把 `w3_day2.py` 里已经验证过的逻辑搬进来，只做整理，不改算法。

**需要提供的函数**

```python
def standardize(smiles: str) -> str | None: ...
def is_valid(smiles: str) -> bool: ...
```

**骨架**

```python
from rdkit import Chem
from rdkit import RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

_lfc = rdMolStandardize.LargestFragmentChooser()
_uncharger = rdMolStandardize.Uncharger()

def standardize(smiles: str) -> str | None:
    """标准化 SMILES：清洗 → 去盐 → 去电荷 → canonical；无效输入返回 None。"""
    # TODO 4.2-1：把已验证的四步搬进来

def is_valid(smiles: str) -> bool:
    """SMILES 能否被 RDKit 解析。"""
    # TODO 4.2-2：一行实现
```

**要点**

- `_lfc`、`_uncharger` 放在模块级，只创建一次；名字前加下划线表示"模块内部使用"。
- 这里不要写 `print`，函数只返回结果；输出交给 `pipeline.py`。

**验收**

```powershell
conda run --no-capture-output -n aidd python -c "from aidd.chem import standardize; print(standardize('CC(=O)Oc1ccccc1C(=O)O.Cl'))"
```

期望：`CC(=O)Oc1ccccc1C(=O)O`

再验证坏输入：

```powershell
conda run --no-capture-output -n aidd python -c "from aidd.chem import standardize; print(standardize('xxx'))"
```

期望：`None`

**常见错误**

| 现象                          | 原因                  |
| --------------------------- | ------------------- |
| `ModuleNotFoundError: aidd` | 不在项目根目录执行           |
| 导入就报错                       | 模块顶层写了测试代码，导入时应无副作用 |

---

### 4.3 `aidd/data_utils.py`：读写与清洗（60 分钟）

**需要提供的函数**

```python
def load_csv(path: str) -> pd.DataFrame: ...
def save_csv(df: pd.DataFrame, path: str) -> None: ...
def clean_smiles(df: pd.DataFrame, col: str = "smiles") -> pd.DataFrame: ...
```

**骨架**

```python
import pandas as pd

from .chem import standardize

def load_csv(path: str) -> pd.DataFrame:
    """读取 CSV。"""
    # TODO 4.3-1

def save_csv(df: pd.DataFrame, path: str) -> None:
    """保存 CSV（不写索引）。"""
    # TODO 4.3-2

def clean_smiles(df: pd.DataFrame, col: str = "smiles") -> pd.DataFrame:
    """新增 smiles_std 列；不修改传入的 df。"""
    # TODO 4.3-3：先 df.copy()
    # TODO 4.3-4：df["smiles_std"] = df[col].map(standardize)
    # TODO 4.3-5：返回新 df
```

**三个关键点**

1. **必须先 `df.copy()`**。直接改传入对象，会让调用方的数据被悄悄修改，后面写测试一定会考这一点。
2. `.map(standardize)` 会把每一行 SMILES 交给 `standardize`，无效行得到 `None`。
3. `from .chem import ...` 是包内相对导入，只能在"以包的方式导入"时使用；单独 `python aidd/data_utils.py` 会报 `attempted relative import with no known parent package`。

**验收**

```powershell
cd E:\aidd-learning
conda run --no-capture-output -n aidd python -c "from aidd.data_utils import load_csv, clean_smiles; df=load_csv('chembl_dataset.csv'); out=clean_smiles(df.head(5)); print(out[['smiles','smiles_std']]); print('原表列数', df.shape[1], '新表列数', out.shape[1])"
```

期望：新表多出 `smiles_std` 列，原表列数不变。

---

### 4.4 去重与质量报告（60 分钟）

**需要提供的函数**

```python
def dedup(df: pd.DataFrame, col: str = "smiles_std") -> pd.DataFrame: ...
def quality_report(df: pd.DataFrame) -> dict: ...
```

**`dedup` 要求**

- 按标准化后的 SMILES 去重，保留第一行
- 去掉 `smiles_std` 为空的行
- 返回新表

**`quality_report` 至少 6 项**

可从下面挑满 6 项：

| 键名             | 含义                 |
| -------------- | ------------------ |
| `n_rows`       | 总行数                |
| `n_invalid`    | `smiles_std` 为空的行数 |
| `invalid_rate` | 无效比例               |
| `n_unique`     | 去重后行数              |
| `n_duplicates` | 重复行数               |
| `mw_mean`      | 分子量均值              |
| `mw_max`       | 分子量最大值             |
| `logp_median`  | logP 中位数           |
| `hbd_max`      | 氢键供体最大值            |

**骨架**

```python
def dedup(df: pd.DataFrame, col: str = "smiles_std") -> pd.DataFrame:
    """按标准化 SMILES 去重并剔除空值；返回新表。"""
    # TODO 4.4-1

def quality_report(df: pd.DataFrame) -> dict:
    """返回至少 6 项质量指标。"""
    # TODO 4.4-2
```

**验收**

```powershell
conda run --no-capture-output -n aidd python -c "from aidd.data_utils import *; df=clean_smiles(load_csv('chembl_dataset.csv').head(100)); r=quality_report(dedup(df)); print(r)"
```

期望：打印出至少 6 个键，`n_invalid` 为 0。

**常见错误**

| 现象                       | 原因                                    |
| ------------------------ | ------------------------------------- |
| `KeyError: 'smiles_std'` | 没先调用 `clean_smiles`                   |
| 原表行数变少                   | `dedup` 里用了 `inplace=True` 或直接改了传入 df |

---

### 4.5 `pipeline.py`（60 分钟）

**目标**

一个命令完成：读数据 → 清洗 → 去重 → 报告 → 保存。

**参数**

| 参数        | 默认值                  | 含义            |
| --------- | -------------------- | ------------- |
| `--input` | `chembl_dataset.csv` | 输入文件          |
| `--out`   | `data/clean.csv`     | 清洗后输出         |
| `--count` | `500`                | 只处理前 N 行，方便调试 |

**骨架**

```python
import argparse
import logging

from aidd.data_utils import load_csv, save_csv, clean_smiles, dedup, quality_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

def main() -> None:
    parser = argparse.ArgumentParser(description="Chembl 数据清洗流水线")
    parser.add_argument("--input", default="chembl_dataset.csv")
    parser.add_argument("--out", default="data/clean.csv")
    parser.add_argument("--count", type=int, default=500)
    args = parser.parse_args()

    # TODO 4.5-1：读入 + 截取前 args.count 行，打日志
    # TODO 4.5-2：clean_smiles → dedup
    # TODO 4.5-3：quality_report，保存 clean.csv 与 data/quality_report.csv

if __name__ == "__main__":
    main()
```

**要点**

- `logging.basicConfig` 只配置一次；不要用 `print` 当日志。
- 写文件前确认 `data` 目录存在：`Path("data").mkdir(exist_ok=True)`。
- 质量报告保存为两列 CSV：`metric,value`。

**验收**

先小样本：

```powershell
conda run --no-capture-output -n aidd python pipeline.py --count 10
```

期望：日志至少 3 行，`data/clean.csv` 与 `data/quality_report.csv` 生成。

**常见错误**

| 现象                                  | 原因                                   |
| ----------------------------------- | ------------------------------------ |
| `ModuleNotFoundError: aidd`         | 不在项目根目录执行                            |
| `FileNotFoundError: data/clean.csv` | `data` 目录不存在                         |
| 中文日志乱码                              | 用 `conda run --no-capture-output` 运行 |

---

### 4.6 跑 500 条并产出（50 分钟）

```powershell
conda run --no-capture-output -n aidd python pipeline.py --count 500
```

**检查产物**

```powershell
Get-Content data\quality_report.csv
(Get-Content data\clean.csv | Measure-Object -Line).Lines
```

**验收**

- `clean.csv` 含 `smiles` 与 `smiles_std` 两列
- `quality_report.csv` 至少 6 行
- 日志能看出总行数、无效数、去重后行数

---

## 三、Day 3 + Day 4 验收清单

### Day 3

- [ ] 3.2 溢出已修，`assert` 通过
- [ ] 能说出 int8 比 float64 省 8 倍的原因
- [ ] 有循环 vs 向量化的实测倍数
- [ ] 指纹矩阵实测约 1/8 内存（156.25 MiB → 19.53 MiB）
- [ ] `notes/week3.md` 有三组数字和三个回答

### Day 4

- [ ] `import aidd` 输出 `0.1.0`
- [ ] `standardize` 对盐酸盐输出游离酸
- [ ] `standardize("xxx")` 返回 `None`
- [ ] `clean_smiles` 不修改传入 DataFrame
- [ ] `quality_report` 返回至少 6 个键
- [ ] `pipeline.py --count 10` 跑通
- [ ] `--count 500` 生成 `data/clean.csv` 与 `data/quality_report.csv`

---

## 四、速查：本阶段常见错误

| 现象                                                       | 原因与处理                                 |
| -------------------------------------------------------- | ------------------------------------- |
| `NameError: name 'standardize' is not defined`           | 函数被注释或定义在调用之后                         |
| `RuntimeWarning: overflow encountered in scalar add`     | int8 累加溢出，`s += int(v)`               |
| `ModuleNotFoundError: aidd`                              | 不在 `E:\aidd-learning` 根目录执行           |
| `attempted relative import with no known parent package` | 不要单独运行 `python aidd/xxx.py`           |
| 原 DataFrame 被修改                                          | `clean_smiles` 内漏了 `df.copy()`        |
| `KeyError: 'smiles_std'`                                 | 忘记先 `clean_smiles`                    |
| `FileNotFoundError: data/...`                            | 先 `Path("data").mkdir(exist_ok=True)` |
| 终端中文乱码                                                   | 用 `conda run --no-capture-output`     |
| 莫名输出 `None`                                              | 检查是否嵌套了 `print(print(...))`           |

---

## 五、学习节奏提醒

1. 一次只做一节（3.2、3.4、3.5、4.1 …），做完汇报再继续。
2. 遇到报错先读最后一行，再往上找自己代码的文件与行号。
3. 每节的"骨架"只给结构，函数体自己写；写不出来时先描述思路，再要提示。
4. Day 5（周末下午）另见 `PLAN/week3.md` 第六节，本手册不展开。
