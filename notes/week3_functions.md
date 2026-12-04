# 第三周函数速查与深度复习手册

> 归属：W3（数据处理工程化）总结
> 覆盖范围：W3 首次使用的接口——`rdMolStandardize`、`numpy` 的 dtype/内存 API、`argparse`、`logging`、`pathlib`、`pytest`，以及模块与包机制。
> 使用方式：写代码查 §1；复习看 §2；搞混了看 §3；自测做 §4；验收对 §5。

---

## 0. 函数地图

W3 的主线：**把脚本变成可复用、可验证的包**。

```
smiles 字符串集
   │  Chem.MolFromSmiles
   ▼
Mol ──rdMolStandardize.Cleanup──► rdMolStandardize.LargestFragmentChooser().choose
   │                                    │
   │                                    ▼
   │                          rdMolStandardize.Uncharger().uncharge
   │                                    │
   │                          Chem.MolToSmiles(mol, canonical=True)
   ▼                                    ▼
统一字符串 ──packages──► aidd/chem.py ─► aidd/data_utils.py ─► pipeline.py（argparse + logging）
   │
   └─ 矩阵层：np.zeros((n, 2048), dtype=np.int8) → .nbytes / .sum(axis=1)
                 │
                 └─ 验证层：pytest.ini → tests/ → parametrize / tmp_path / approx
```

一句话记住：**标准化负责"同一个分子只有一种写法"，dtype 负责"存得下"，包负责"调得动"，pytest 负责"改不坏"。**

---

## 1. 速查表（写代码时只看这一节）

### 1.1 模块与包（W3 Day 1）

| 写法 | 作用 | 备注 |
|---|---|---|
| `import mypkg.mathx` | 导入模块，通过 `mypkg.mathx.add` 调用 | 名字带层级 |
| `from mypkg.mathx import add` | 直接拿到函数名 | 名字冲突风险高 |
| `from .chem import standardize` | 包内相对导入 | 只能在包内使用 |
| `if __name__ == "__main__":` | 仅直接运行时执行 | import 时不触发 |
| `__init__.py` | 包的标识，import 包时执行一次 | 只放版本号等轻量内容 |
| `pkg.__version__` | 读取包属性 | 需在 `__init__.py` 定义 |
| `func.__doc__` | 读取 docstring | 三引号第一行 |
| `importlib.reload(mod)` | 重新加载已导入模块 | 改代码后交互式验证用 |

### 1.2 化学标准化与相似度（W3 Day 2）

| 函数 | 关键参数 | 返回 | 本项目用法 |
|---|---|---|---|
| `rdMolStandardize.Cleanup(mol)` | — | 新 Mol | 修正常见"脏"官能团写法 |
| `rdMolStandardize.LargestFragmentChooser().choose(mol)` | 实例复用 | 新 Mol | 去盐、去溶剂，只留最大片段 |
| `rdMolStandardize.Uncharger().uncharge(mol)` | 实例复用 | 新 Mol | 中和 `[O-]`/`[NH3+]` |
| `Chem.MolToSmiles(mol, canonical=True)` | `canonical` 默认 `True` | `str` | 输出唯一写法 |
| `RDLogger.DisableLog("rdApp.*")` | 标签模式 | `None` | 关掉解析报错刷屏 |
| `DataStructs.TanimotoSimilarity(fp1, fp2)` | 同位数指纹 | `float` 0~1 | 标准化前后对比 |

顺序不可调换：**Cleanup → 去盐 → 去电荷 → canonical**。去盐必须在去电荷之前，否则离子被中和后仍留在片段里。

### 1.3 dtype、内存与耗时（W3 Day 3）

| 函数/属性 | 关键参数 | 说明 |
|---|---|---|
| `np.zeros(shape, dtype=np.float64)` | `dtype` 默认 `float64` | 全 0 数组，立即分配 |
| `arr.nbytes` | — | 总字节数；`/1e6` 是十进制 MB |
| `arr.dtype.itemsize` | — | 每元素字节数 |
| `np.random.default_rng(seed)` | `seed` 固定可复现 | 新式随机数生成器 |
| `rng.integers(low, high, size, dtype=np.int8)` | `high` 不含 | 生成 0/1 矩阵 |
| `time.perf_counter()` | — | 高精度计时，区间内不要 print |
| `arr.sum(axis=1)` | `axis=1` 按行求和 | 内部累加器自动升 int64 |
| `df.memory_usage(deep=True)` | `deep` 统计字符串内容 | 返回 Series，需 `.sum()` |
| `df.astype({"mw": "float32"})` | 传 dict 按列转换 | 返回新表，无 `inplace` |

### 1.4 CLI、日志与文件路径（W3 Day 4）

| 函数 | 关键参数 | 说明 |
|---|---|---|
| `argparse.ArgumentParser(description=...)` | `description` | 参数解析器 |
| `parser.add_argument("--count", type=int, default=500)` | `type`/`default`/`help`/`required` | `--n-estimators` → `args.n_estimators` |
| `parser.parse_args()` | — | 必须在所有 add 之后 |
| `logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")` | `level`/`format` | 只生效一次 |
| `logging.getLogger(__name__)` | — | 模块级 logger |
| `logger.info("读入 %d 行", n)` | `%` 占位符 | 懒格式化 |
| `Path("data/clean.csv").parent` | — | 取目录部分 |
| `Path("data").mkdir(parents=True, exist_ok=True)` | `parents`/`exist_ok` | 等价 `mkdir -p` |
| `pd.DataFrame([dict, dict]).to_csv(path, index=False)` | `index=False` | 不写行号 |
| `list(d)` / `list(d.values())` | — | 键列表 / 值列表，顺序一致 |

### 1.5 测试（W3 Day 5）

| 项 | 写法 | 说明 |
|---|---|---|
| 配置文件 | `pytest.ini` 里 `pythonpath = .` + `testpaths = tests` | 保证 `import aidd` 可用 |
| 运行 | `python -m pytest -q` | 用当前环境的解释器 |
| 用例发现 | 文件 `test_*.py`，函数 `test_*` | 名字不符则 `collected 0 items` |
| 断言 | `assert cond, "失败说明"` | 失败信息越具体越好 |
| 参数化 | `@pytest.mark.parametrize("a,b", [(1,2),(3,4)])` | 每组值生成一个用例 |
| 临时目录 | `def test_x(tmp_path): path = tmp_path / "f.csv"` | 自动清理，不污染项目 |
| 浮点断言 | `assert v == pytest.approx(0.0, abs=1e-12)` | 默认 `rel=1e-6` |
| DataFrame 断言 | `pd.testing.assert_frame_equal(a, b)` | 检查值、列名、列序、dtype |
| 退出码 | 0 全过；1 有失败；**5 = 未收集到测试** | 5 不是失败 |

---

## 2. 深度复习（重点接口逐个拆）

### 2.1 `rdMolStandardize.Cleanup`

来源：<https://www.rdkit.org/docs/source/rdkit.Chem.MolStandardize.rdMolStandardize.html>

```python
mol = rdMolStandardize.Cleanup(mol)
```

| 项 | 说明 |
|---|---|
| 输入 | RDKit Mol |
| 输出 | **新的** Mol（必须接返回值） |
| 作用 | 规范化硝基、亚砜、互变异构等常见写法 |
| 不做 | 不去盐、不去电荷、不输出字符串 |

**示例**

```python
mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O.Cl")
mol = rdMolStandardize.Cleanup(mol)
# 仍然带 .Cl
```

**陷阱**：以为 Cleanup 会顺便去盐。它只做"结构清洗"，去盐是下一步的事。

### 2.2 `LargestFragmentChooser` 与 `Uncharger`

```python
_lfc = rdMolStandardize.LargestFragmentChooser()
_uncharger = rdMolStandardize.Uncharger()

mol = _lfc.choose(mol)
mol = _uncharger.uncharge(mol)
```

| 项 | 说明 |
|---|---|
| `choose` | 多片段只保留最大片段，去掉盐/溶剂/水 |
| `uncharge` | 中和残留电荷，只改电荷不删片段 |
| 实例位置 | **模块级复用**，不要每次调用新建 |

**示例**

```python
_lfc.choose(Chem.MolFromSmiles("[Na+].[Cl-]"))          # → Cl（本机实测）
_uncharger.uncharge(Chem.MolFromSmiles("C[NH3+]"))      # → CN
```

**陷阱**

1. `[Na+].[Cl-]` 两个片段等大，实测保留 `Cl`，不要凭直觉猜保留钠。
2. 方法名是 `uncharge`，类名是 `Uncharger`——写成 `uncharger.uncharger()` 会 `AttributeError`。
3. 去电荷必须在去盐之后：先中和会把离子变成中性小分子，仍留在多片段里。

### 2.3 `Chem.MolToSmiles(..., canonical=True)`

```python
Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
```

| 参数 | 含义 |
|---|---|
| `canonical` | 输出唯一写法，默认 `True` |
| `isomericSmiles` | 保留立体化学，默认 `True` |
| `kekuleSmiles` | 输出 Kekulé 形式 |

**示例**

```python
Chem.MolToSmiles(Chem.MolFromSmiles("C1=CC=CC=C1"))   # 'c1ccccc1'
```

**陷阱**：canonical 只统一"同一结构的写法"，不处理盐、电荷、水合物。**它能做归一的最后一公里，做不了标准化**。

### 2.4 `arr.nbytes` 与 `dtype.itemsize`

```python
arr.nbytes            # 元素数 × itemsize
arr.nbytes / 1e6      # 十进制 MB
arr.nbytes / 1024**2  # MiB
```

**示例**（10000 × 2048）

| dtype | itemsize | nbytes/1e6 |
|---|---|---|
| float64 | 8 | 163.84 MB |
| float32 | 4 | 81.92 MB |
| int8 | 1 | 20.48 MB |

**陷阱**：`nbytes` 是字节；MB 与 MiB 差 4.9%，文档里混用很常见，写报告时注明口径。

### 2.5 `df.memory_usage(deep=True)`

```python
df.memory_usage(deep=True).sum() / 1e6
```

| 参数 | 含义 |
|---|---|
| `deep=True` | 统计 object 列的真实内容占用 |
| `index` | 是否包含索引 |

**示例**：ChEMBL 元数据 1.98 MB → 把四列数值降 dtype 后 1.88 MB（只省 9.6%，因为字符串占大头）。

**陷阱**

- 不加 `deep=True` 只算指针，严重低估字符串列。
- 把几乎每行唯一的列（`smiles`、`chembl_id`）转 `category`，会额外存类别表，内存反而**涨**（实测 1.98 → 2.33 MB）。

### 2.6 `time.perf_counter`

```python
from time import perf_counter
t0 = perf_counter()
result = arr.sum(axis=1)
elapsed = perf_counter() - t0
```

| 项 | 说明 |
|---|---|
| 精度 | 纳秒级，单调递增 |
| 与 `time.time()` 区别 | 不受系统时钟调整影响 |
| 对比 | `timeit` 适合微基准，`perf_counter` 适合包裹一段流程 |

**陷阱**：计时区间内不要 `print`，否则测到的是终端 IO。

### 2.7 `argparse`

```python
parser = argparse.ArgumentParser(description="数据清洗流水线")
parser.add_argument("--input", default="chembl_dataset.csv")
parser.add_argument("--count", type=int, default=500)
args = parser.parse_args()
```

| 参数 | 含义 |
|---|---|
| `type` | 类型转换，漏写则全是字符串 |
| `default` | 缺省值 |
| `help` | `--help` 中的说明 |
| `required` | 可选参数也可设为必填 |
| `choices` | 限定取值 |

**示例**

```powershell
python pipeline.py --count 10
# args.count == 10（int）
```

**陷阱**：`--n-estimators` 的属性名是 `args.n_estimators`；参数给错时 argparse 以退出码 2 终止，这是**正确行为**（在训练前就拦住）。

### 2.8 `logging`

```python
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)
logger.info("读入 %d 行", len(df))
```

| 级别 | 用途 |
|---|---|
| DEBUG | 调试细节 |
| INFO | 正常流程节点 |
| WARNING | 可继续的异常 |
| ERROR | 失败但程序可能继续 |

**陷阱**

1. `basicConfig` 只生效一次，且要在第一条日志前调用。
2. 用 `%` 占位符而非 f-string：级别关闭时不做格式化。
3. 库代码不要自己调 `basicConfig`，交给入口脚本配置。

### 2.9 `@pytest.mark.parametrize`

```python
@pytest.mark.parametrize("smiles,expected", [
    ("CC(=O)Oc1ccccc1C(=O)O.Cl", "CC(=O)Oc1ccccc1C(=O)O"),
    ("CC(=O)Oc1ccccc1C(=O)[O-].[Na+]", "CC(=O)Oc1ccccc1C(=O)O"),
])
def test_remove_salt(smiles, expected):
    assert standardize(smiles) == expected
```

| 项 | 说明 |
|---|---|
| 第一个参数 | 逗号分隔的参数名，必须与函数形参一致 |
| 第二个参数 | 可迭代对象，每个元素生成一个用例 |
| ID | 可用 `ids=[...]` 自定义用例名 |

**陷阱**：参数个数不匹配会报 `uses no argument 'x'`；参数化后失败定位到具体那一组，比复制函数更清晰。

### 2.10 `tmp_path`

```python
def test_roundtrip(tmp_path):
    path = tmp_path / "clean.csv"
    save_csv(df, str(path))
    assert load_csv(str(path)).shape == df.shape
```

| 项 | 说明 |
|---|---|
| 类型 | `pathlib.Path` |
| 生命周期 | 每个用例独立目录，自动清理（保留最近 3 次） |
| 参数名 | 必须写 `tmp_path`，写 `tmpdir` 是旧接口 |

**陷阱**：不要把需要跨用例共享的文件放这里——每个用例拿到的目录不同。

---

## 3. 易混淆对照

### 3.1 `canonical SMILES` vs `standardize`

| | canonical | standardize（本项目的四步） |
|---|---|---|
| 解决 | 同一结构的不同写法 | 盐、水合物、电荷、写法 |
| 输入 | 同一连通结构 | 任意合法 SMILES |
| 能否互相替代 | 不能 | canonical 是其中最后一步 |

证据：`阿司匹林.Cl` 与 `阿司匹林` 的 canonical 不同，相似度 0.96；标准化后一致，相似度 1.0。

### 3.2 `nbytes` 的 MB vs MiB

| 口径 | 除数 | 10000×2048 float64 |
|---|---|---|
| MB（十进制） | `1e6` | 163.84 |
| MiB（二进制） | `1024**2` | 156.25 |

计划表统一用十进制，写结论时注明口径。

### 3.3 就地修改 vs 返回值

| 调用 | 返回 | 正确写法 |
|---|---|---|
| `list.append(x)` | `None` | `lst.append(x)` |
| `print(x)` | `None` | `print(x)`，不要嵌套 |
| `DataStructs.ConvertToNumpyArray(fp, arr)` | `None` | 不接返回值 |
| `df.astype({...})` | 新 DataFrame | 必须赋值 |
| `rdMolStandardize.Cleanup(mol)` | 新 Mol | 必须赋值 |

规律：**函数名像动词且文档说 "in place"，通常不返回有用值；函数名像 "astype/cleanup" 的，通常返回新对象。**

### 3.4 int64 默认累加 vs int8 存值

| 场景 | 类型 | 说明 |
|---|---|---|
| 存储 0/1 指纹 | `int8` | 省 8 倍内存 |
| 对 int8 数组求和 | 内部升 `int64` | `arr.sum(axis=1)` 安全 |
| Python 循环里 `s += np.int8` | 结果仍是 `int8` | 会溢出回绕（>127），必须 `int(v)` |

### 3.5 `pytest` 直接调用 vs `python -m pytest`

| 写法 | 风险 |
|---|---|
| `pytest` | 可能调到全局环境的 pytest，`import aidd` 失败 |
| `python -m pytest` | 用当前解释器，工作目录进入 `sys.path`，最稳 |

### 3.6 脚本放包内 vs 放根目录

| 位置 | 后果 |
|---|---|
| `aidd/pipeline.py` | 运行时报 `ModuleNotFoundError: aidd`，且被 `import aidd` 时连带执行 |
| 根目录 `pipeline.py` | 正常；包内文件改用 `from .chem import` |

---

## 4. 自测题

1. 为什么 `Cleanup` 之后 `阿司匹林.Cl` 仍然带 `.Cl`？
2. `LargestFragmentChooser` 和 `Uncharger` 的顺序能互换吗？为什么？
3. `is_valid` 里漏写 `return True`，为什么会使 9 条用例全部被统计成无效？
4. 10000 × 2048 的指纹矩阵，`float64` 和 `int8` 各占多少 MB？换成 100 万分子呢？
5. 为什么 Python 循环里 `s = 0; s += np.int8(100)` 会算错？
6. `pipeline.py` 放在 `aidd/` 里为什么不能运行？
7. `pytest` 退出码 5 代表什么？是失败吗？
8. `smiles` 列能直接转 `category` 省内存吗？为什么？

### 参考答案

1. `Cleanup` 只做结构层面的写法规范，不删除片段；去盐是 `LargestFragmentChooser` 的职责。
2. 不能。先 `uncharge` 会把 `[Na+]`、`Cl-` 之类中和成中性小分子，它们仍留在多片段里；必须先 `choose` 去盐，再 `uncharge` 中和剩余电荷。
3. 合法输入走到函数末尾隐式返回 `None`，`not None` 为 `True`，于是所有分子都被判为无效。这也是"函数必须每条路径都有返回值"的典型反例。
4. 163.84 MB 与 20.48 MB；100 万分子时为 16.38 TB 与 2.05 TB（十进制）。可用 `nbytes` 直接验证。
5. NumPy 2.x 的弱类型提升规则下，Python `int` 与 `np.int8` 相加结果仍是 `int8`，超过 127 就回绕；要写 `s += int(v)`。
6. 运行时脚本所在目录会进入搜索路径，项目根目录不在其中，`import aidd` 找不到包；入口脚本应放根目录，包内用相对导入。
7. 表示"没有收集到任何测试"，不是失败。常见原因：目录/文件名/函数名不以 `test_` 开头。
8. 不能。`smiles` 几乎每行唯一，`category` 需额外保存类别表与映射，实测内存从 1.98 MB 涨到 2.33 MB。

---

## 5. 验收清单（W3 收尾）

- [x] `python pipeline.py --count 500` 跑通，产出 `data/clean.csv` 与 `data/quality_report.csv`
- [x] 标准化前后相似度 0.96 → 1.0
- [x] 指纹矩阵用 `int8`，内存从 156.25 MB（float64 MiB 口径）降到 19.53 MB
- [x] `python -m pytest -q` → 7 passed（W3 阶段）
- [x] 能口述：canonical 为什么替代不了标准化、包与模块的区别、int8 溢出为何是正确性问题
