# W3 学习框架与分步计划：数据工程

- 当前进度：**Day 1–5 全部完成，W3 收官**
- 总时长：15h（工作日 3 晚 × 1.5h + 周末 2 段 × 5h）
- 目录约定：交付物 → `E:\aidd-learning`；跟敲练习 → `E:\Eaidd-learning.hyx3200`
- 详细讲解（来源/示例/解释）→ `docs/week3_handbook.md`；本文件只负责**框架、步骤、验收**

---

## 〇、本周与目标岗位的对应关系（Day 1 先看）

| 项 | 内容 |
|---|---|
| 岗位实际工作 | 把脏数据变成可用数据：去重、标准化、处理缺失/异常、出质量报告、保证可追溯 |
| 对应技能 | pandas 链式处理、质量体检、幂等、可复现（`random_state`） |
| JD 用语 | 君实生物："对数据质量、可追溯性有较强意识，愿意做 data curation 工作" |
| 前置要求 | 数据字典、元数据、唯一键概念 |
| 这周最值钱的产出 | "能说清一份数据能不能用"——比"会跑 pandas"值钱得多 |
| 缺口提醒 | 真实去重靠数据库唯一键，不是 pandas——W7 补 |

完整对照见 [job_mapping.md](job_mapping.md#w3--数据清洗与质量报告)。

## 一、整体框架：三层能力，一条依赖链

```
复用层  Day 1  模块 / 包 / import          ── 让代码能被复用
正确层  Day 2  化学标准化（去盐/电荷/写法） ── 让数据"同一物质同一字符串"
        Day 3  dtype / 内存 / 向量化       ── 让数据"存得下、算得快"
交付层  Day 4  aidd 包 + pipeline CLI      ── 把能力装进可调用接口
        Day 5  pytest + 文档 + 提交        ── 让代码可验证、可交付
```

依赖关系（后面的天会用到前面的产物）：

```
Day1 包/import ──→ Day4 aidd 包 ──→ Day5 单测
Day2 standardize ──→ Day4 aidd/chem.py ──→ Day5 test_chem.py
Day3 dtype/内存 ──→ Day4 data_utils / pipeline 的读写与报告
```

**一句话主线**：把 W2 的"一次性脚本"改造成"有清洗规则、有测试、能命令行调用"的包。

| 层 | 要回答的问题 | 衡量方式 |
|---|---|---|
| 复用层 | 为什么 W2 脚本不能复用？ | 能解释 import 副作用与 `__main__` |
| 正确层 | 同一分子多种写法怎么归一？ | `.Cl` → 游离酸；相似度 0.x → 1.0 |
| 效率层 | 10000×2048 指纹矩阵怎么省内存？ | int8 比 float64 省 8 倍 |
| 交付层 | 别人怎么用你的代码？ | `pipeline.py --count 500` 跑通 + `pytest` 全绿 |

---

## 二、五天总览

| 天 | 时间 | 主题 | 当天产物 | 验收关键词 |
|---|---|---|---|---|
| Day 1 ✅ | 周一 1.5h | 模块化与 import | `w3_module_demo.py`、`w3_caller.py`、`mypkg/` | import 无副作用、`__main__`、名字遮蔽 |
| Day 2 | 周二 1.5h | 化学标准化 | `w3_standardize.py` | 去盐、芳香归一、坏输入不崩、相似度 1.0 |
| Day 3 | 周三 1.5h | dtype 与内存 | `w3_dtype.py` | 8 倍内存差、向量化提速、int8 实测 |
| Day 4 | 周末上午 5h | 搭建 `aidd` 包 | `aidd/` + `pipeline.py` | 导入可用、CLI 跑通、质量报告 |
| Day 5 | 周末下午 5h | 单测 + 文档 + 提交 | `tests/` + `requirements.txt` + README | `7 passed`、不改入参、无 CSV |

### 每天固定动作

**开始（5 min）**
1. 读 `STATUS.md` 的"下一步"。
2. 打开本文件对应 Day，只做第一个步骤，不看后面的。

**结束（5 min）**
1. 把当天实际产出与卡点写进 `STATUS.md`。
2. 勾掉本文件的验收项。
3. 交付物有变更才 commit；练习区不提交。

---

## 三、Day 2 分步计划（周二晚 1.5h）

> 目标：解决"同一分子多种写法导致重复"。只建一个文件：`E:\Eaidd-learning.hyx3200\w3_standardize.py`。
> 参考实现已存在于练习区（上一轮生成）。**建议先不要打开**，自己写完 2.3 后再对照。

### 2.1 先看见问题（10 min）

做什么：不看标准化，先用 canonical SMILES 处理 3 组输入。

```python
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")

pairs = [
    ("苯 Kekulé", "C1=CC=CC=C1", "苯 芳香", "c1ccccc1"),
    ("阿司匹林", "CC(=O)Oc1ccccc1C(=O)O", "阿司匹林盐酸盐", "CC(=O)Oc1ccccc1C(=O)O.Cl"),
    ("阿司匹林", "CC(=O)Oc1ccccc1C(=O)O", "阿司匹林水合物", "CC(=O)Oc1ccccc1C(=O)O.O"),
]
for n1, s1, n2, s2 in pairs:
    a = Chem.MolToSmiles(Chem.MolFromSmiles(s1), canonical=True)
    b = Chem.MolToSmiles(Chem.MolFromSmiles(s2), canonical=True)
    print(f"{n1}: {a}  |  {n2}: {b}  |  相同: {a == b}")
```

完成标志：能说出"苯两种写法相同，但盐/水合物不同 → canonical 只统一写法，不够用"。

### 2.2 四步标准化跑通（20 min）

做什么：手敲 `standardize()`，先只测盐酸盐一条。

顺序（不可调换）：

```
MolFromSmiles → Cleanup → LargestFragmentChooser.choose → Uncharger.uncharge → MolToSmiles(canonical=True)
```

完成标志：`standardize("CC(=O)Oc1ccccc1C(=O)O.Cl")` 输出 `CC(=O)Oc1ccccc1C(=O)O`。

卡住时：确认导入是 `from rdkit.Chem.MolStandardize import rdMolStandardize`；确认 `RDLogger.DisableLog` 在解析前。

### 2.3 跑 9 个基础用例（25 min）

做什么：用 `(名称, SMILES)` 列表循环打印，覆盖 9 类：

| # | 用例 | 期望 |
|---|---|---|
| 1 | 阿司匹林 Kekulé | 原样 |
| 2 | 阿司匹林盐酸盐 | 游离酸 |
| 3 | 阿司匹林钠盐 | 游离酸 |
| 4 | 苯 Kekulé | `c1ccccc1` |
| 5 | 苯 芳香 | `c1ccccc1` |
| 6 | 阿司匹林一水合物 | 游离酸 |
| 7 | 食盐 `[Na+].[Cl-]` | 只剩一个片段（实测 `Cl`，不是固定 `[Na+]`） |
| 8 | 甲胺盐酸盐 `C[NH3+].[Cl-]` | `CN` |
| 9 | 坏输入 `xxx` | `None` |

完成标志：9 行输出全部符合期望；把结果贴进笔记。

### 2.4 加 `is_valid()`（10 min）

做什么：`Chem.MolFromSmiles(smiles) is not None`，对 9 条统计无效条数。

完成标志：输出"无效 1 / 9"。

### 2.5 补 4 个用例（15 min）

| 用例 | 输入 | 期望 |
|---|---|---|
| 水杨酸钾 | `O=C([O-])c1ccccc1O.[K+]` | `O=C(O)c1ccccc1O` |
| 氯化铵 | `[NH4+].[Cl-]` | `N` |
| 双醋酸钙 | `CC(=O)[O-].CC(=O)[O-].[Ca+2]` | `CC(=O)O` |
| 吡啶两种写法 | `n1ccccc1` / `c1ccncc1` | 都输出 `c1ccncc1` |

完成标志：5 行输出（吡啶两行）全部符合期望。

### 2.6 练习 3：标准化前后指纹相似度（15 min）

做什么：

1. 用**原始** SMILES 算 Morgan 指纹（`radius=2, fpSize=2048`）→ Tanimoto。
2. 两条都过 `standardize()` 再算一次。

完成标志：得到 `0.9600 → 1.0000`（数值可有小数差异，但必须是"小于 1 → 等于 1"），并确认标准化后两条 SMILES 相同。

### 2.7 收尾（5 min）

写 3 行笔记并更新 `STATUS.md`：

1. canonical 只统一写法，不解决盐/电荷/水合物。
2. 四步顺序为什么不能换（Cleanup 先修结构 → 去盐 → 中和主片段 → 最后 canonical）。
3. 标准化必须在算指纹之前。

### Day 2 验收

- [ ] `.Cl` 盐形式输出等于游离酸
- [ ] `C1=CC=CC=C1` 与 `c1ccccc1` 输出相同
- [ ] `standardize("xxx")` 返回 `None`
- [ ] 练习 3 两个相似度数值已记录

**时间不够的最小路径**：只做 2.1 → 2.2 → 2.3（45 min），2.4–2.6 顺延到下次；但 2.6 必须在 Day 4 前补完。

---

## 四、Day 3 分步计划（周三晚 1.5h）

> 目标：理解"为什么指纹矩阵必须用 int8"。只建 `w3_dtype.py`。

| 步骤 | 做什么 | 完成标志 | 时间 |
|---|---|---|---|
| 3.1 | 对 `np.zeros((10000, 2048))` 分别用 float64/float32/int8 打印 `nbytes` | 163.84 / 81.92 / 20.48 MB | 15 min |
| 3.2 | 随机 0/1 矩阵，比较 Python 循环求和 vs `fp.sum(axis=1)` 耗时 | 记录两个耗时与倍数（预期 50~200×） | 20 min |
| 3.3 | 读 `chembl_dataset.csv`，只对 `mw/logp → float32`、`hbd/hba → int16`，打印前后内存 | 能解释"为什么不全列 category" | 20 min |
| 3.4 | 读 `chembl_fingerprints.csv`，`drop(chembl_id).to_numpy()` 后转 `int8` | 156.25 MB → 19.53 MB | 20 min |
| 3.5 | 写结论笔记 + 更新 STATUS | 三组数字齐全 | 15 min |

**验收**

- [ ] 能说出 int8 比 float64 省 8 倍及原因
- [ ] 有向量化 vs 循环的实测倍数
- [ ] 指纹矩阵实测约 1/8 内存

---

## 五、Day 4 分步计划（周末上午 5h）

> 目标：把 Day 2/3 练习变成 `E:\aidd-learning` 里的可复用包。

| 步骤 | 做什么 | 完成标志 | 时间 |
|---|---|---|---|
| 4.1 | 建 `aidd/__init__.py`（`__version__ = "0.1.0"`）、`chem.py`、`data_utils.py` | `import aidd` 不报错 | 20 min |
| 4.2 | 写 `aidd/chem.py`：`standardize` + `is_valid`，类型标注/docstring，复用 LFC/Uncharger 实例 | 导入命令输出游离酸 | 50 min |
| 4.3 | 写 `load_csv` / `save_csv` / `clean_smiles`（必须先 `df.copy()`） | 清洗后新增 `smiles_std` 列，原 df 不变 | 60 min |
| 4.4 | 写 `dedup` 与 `quality_report`（≥6 项指标） | 报告能打印出 6 个键 | 60 min |
| 4.5 | 写 `pipeline.py`：`--input/--out/--count` + `logging` | `--count 10` 能跑通 | 60 min |
| 4.6 | 跑 `--count 500`，生成 `data/clean.csv` 与 `data/quality_report.csv` | 日志 + 报告 + 两个文件 | 50 min |

**验收**

- [ ] `python -c "from aidd.chem import standardize; print(standardize('CC(=O)Oc1ccccc1C(=O)O.Cl'))"` 输出游离酸
- [ ] `python pipeline.py --count 500` 打印日志 + 质量报告
- [ ] `data/quality_report.csv` 含 ≥6 项指标

**卡住时**：`ModuleNotFoundError: aidd` → 必须在 `E:\aidd-learning` 根目录执行；包内模块不能单独 `python aidd/chem.py`。

---

## 六、Day 5 分步计划（周末下午 5h）

> 目标：用测试锁住清洗逻辑，完成交付。

| 步骤 | 做什么 | 完成标志 | 时间 |
|---|---|---|---|
| 5.1 | 建 `pytest.ini`（`pythonpath = .`），跑一次空测试确认能发现用例 | `collected 0 items` 而非 import 错误 | 20 min |
| 5.2 | `tests/test_chem.py`：去盐 2 组参数化 + 芳香归一 1 个 + 无效 1 个 | 4 个用例通过 | 60 min |
| 5.3 | `tests/test_data_utils.py`：剔除无效、去重、不改入参 | 3 个用例通过，含 `assert_frame_equal` | 60 min |
| 5.4 | `requirements.txt` 六项 + `.gitignore` 增加 `data/`、`*.csv`、`.pytest_cache/` | `git status` 无 CSV | 25 min |
| 5.5 | 更新 README（结构/安装/用法/测试）+ 写 `notes/week3.md` 三问 | 三问都有具体例子 | 75 min |
| 5.6 | `pytest -q` 全绿 → commit → push → 对照全周清单 | `7 passed`，远端无 CSV | 60 min |

**验收**

- [ ] `pytest -q` 输出 `7 passed`
- [ ] 有"不改入参"的测试且通过
- [ ] GitHub 上 CSV 未被提交

**测试数量对不上时**：以覆盖点齐全为准，再同步改本文件的 `7 passed`，不要写空断言凑数。

---

## 七、全周验收清单

| # | 项 | 验证 |
|---|---|---|
| 1 | 包结构正确 | `dir aidd` 见 `__init__.py`/`chem.py`/`data_utils.py` |
| 2 | 去盐生效 | `.Cl` → 游离酸 |
| 3 | 芳香归一 | 两种苯写法输出相同 |
| 4 | 坏输入不崩 | `standardize("xxx")` → `None` |
| 5 | CLI 可用 | `pipeline.py --count 500` 正常 |
| 6 | 质量报告 | `quality_report.csv` ≥6 项 |
| 7 | 单测全绿 | `pytest -q` → 7 passed |
| 8 | 不改入参 | 对应测试存在并通过 |
| 9 | 依赖清单 | `requirements.txt` 六项 |
| 10 | 已推送 | 远端可见 `aidd/` `tests/` `pipeline.py`，无 CSV |

---

## 八、常见坑速查

| 现象 | 解决 |
|---|---|
| `ModuleNotFoundError: aidd` | 不在项目根执行，或 `pytest.ini` 设 `pythonpath = .` |
| `relative import with no known parent package` | 包内模块不能单独 `python aidd/chem.py` 运行 |
| 终端刷屏 `RDKit ERROR` | `RDLogger.DisableLog("rdApp.*")` 必须在解析前 |
| `[Na+].[Cl-]` 输出 `Cl` | 预期行为，去盐只保留一个片段 |
| `python pipeline.py --count 500` 很慢 | 先 `--count 10` 调通，再放大 |
| 测试改坏了原始 DataFrame | `clean_smiles` 内必须先 `df.copy()` |
| `git status` 出现 CSV | `.gitignore` 写 `data/` 或 `*.csv` |

## 九、进度台账

| 天 | 状态 | 完成日期 | 卡点 |
|---|---|---|---|
| Day 1 | ✅ 已完成 | 2026-11-14 | 无 `__init__.py` 时命名空间包无属性 |
| Day 2 | ✅ 已完成 | 2026-11-19 | 曾把 `standardize` 整段注释导致 NameError；`is_valid` 漏写 `return True` |
| Day 3 | ✅ 已完成 | 2026-11-23 | int8 累加溢出（`s += v`）导致结果错误 |
| Day 4 | ✅ 已完成 | 2026-11-24 | `pipeline.py` 误建在包内导致 `ModuleNotFoundError`，应放项目根目录 |
| Day 5 | ✅ 已完成 | 2026-11-26 | 退出码 5 = 未收集到测试，不是失败；`python -m pytest` 保证用对环境 |
