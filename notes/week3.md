# W3 复盘：数据工程

> 周期：2026-11-14 ～ 2026-11-26
> 主线：模块化 → 化学标准化 → dtype/向量化 → `aidd` 包 → pytest 交付

## 一、完成度对照

| 天 | 计划 | 实际 | 验收证据 |
|---|---|---|---|
| Day 1 | 模块化与 import | 完成 | 3 项验收通过；`mean([])` 已加空列表兜底 |
| Day 2 | 化学标准化 | 完成 | 9 条基础用例 + 5 条补充用例符合期望；无效 1/9；相似度 0.96 → 1.0 |
| Day 3 | dtype 与内存 | 完成 | 163.84 / 81.92 / 20.48 MB；向量化提速约 136 倍；元数据 2.08 → 1.88 MB |
| Day 4 | `aidd` 包与 CLI | 完成 | 500 条跑通；`data/clean.csv` + 8 项质量报告 |
| Day 5 | pytest 与交付 | 完成 | `7 passed`；requirements 版本锁定；README 增补 W3 段 |

计划外完成：W2 遗留文件整理入库、README 全面更新、`.trae` 项目规则入库。

## 二、产出清单

**代码**
- `aidd/`：`__init__.py`、`chem.py`（standardize / is_valid）、`data_utils.py`（load/save/clean/dedup/report）
- `pipeline.py`：CLI，`--input / --out / --count`
- `tests/`：`test_chem.py`（4 例）、`test_data_utils.py`（3 例）
- `pytest.ini`、`requirements.txt`、`.gitignore`

**文档**
- `PLAN/week3.md`、`docs/week3_handbook.md`、`docs/week3_day3_day4_study_guide.md`
- `docs/reference/w3_standardize_reference.py`（参考答案，练习前先不看）
- `STATUS.md` 持续更新

**提交**
```
9282e83 docs: add project rules
702aeb1 docs: update README for W1-W3 structure and progress
adf81e8 add W2 notes and dataset build script
b03c7ad docs: W3 plan, handbook and progress status
3815a2e add pytest suite and delivery docs
678e7ff add aidd package and clean pipeline
```

## 三、时间投入

⟨待填：按实际学习时长填写，建议区分"看讲解"与"自己敲代码"⟩

## 四、踩坑清单

| 现象 | 根因 | 结论 |
|---|---|---|
| `AttributeError: 'Uncharger' object has no attribute 'uncharger'` | 类名 `Uncharger`，方法名 `uncharge` | 读报错里的 `Did you mean` 提示 |
| `is_valid` 把 9 条全判为无效 | 合法分支没有 return，隐式返回 `None` | 声明 `-> bool` 就只返回 True/False |
| 输出多一行 `None` | `print(print(...))` 嵌套 | `print` 返回 `None`，不要当值再传 |
| int8 求和结果错误 | NEP 50：`Python int + np.int8` 仍为 int8，溢出回绕 | 累加用 `int(v)`；NumPy `sum` 内部自动升 int64 |
| `ModuleNotFoundError: aidd` | `pipeline.py` 建在了 `aidd/` 包内 | 调用方放项目根目录；包内用相对导入 |
| 改了代码运行结果不变 | 文件未保存 | `Ctrl+S` 后再跑；编辑器标题无圆点 |
| 中文用例名乱码 | 终端按 GBK 解码 UTF-8 输出 | `conda run --no-capture-output` 或 `chcp 65001` |
| `conda run` 报 ERROR 但测试正常 | pytest 退出码 5 = 未收集到测试 | 退出码 5 不是失败；写满用例后自然消失 |
| `pytest` 找不到 `aidd` | 根目录不在模块搜索路径 | `pytest.ini` 里 `pythonpath = .` |
| `git` 提交报 `index.lock` 权限 | 沙箱对 `.git` 写入的限制 | 提交时放开沙箱执行 |

## 五、三个口述题

**Q1：`MolToSmiles(canonical=True)` 已经能统一写法，为什么还要标准化？**
canonical 只统一"写法"，不处理"内容"。盐酸盐 `...C(=O)O.Cl` 与游离酸是不同字符串，canonical 后仍不同，指纹相似度只有 0.96。标准化（Cleanup → 去盐 → 去电荷）把内容归一后，两者 SMILES 完全一致，相似度才等于 1。顺序也不能乱：先去盐再去电荷，否则电荷中和后可能影响片段选择。

**Q2：包和模块的区别是什么？为什么需要 `__init__.py`？**
模块是一个 `.py` 文件，包是带 `__init__.py` 的目录。`__init__.py` 在 `import 包名` 时执行一次，用来暴露版本号、公共接口。没有它，Python 3 会把目录当命名空间包，能导入但拿不到你定义的属性——Day 1 的 `AttributeError: __version__` 就是这么来的。

**Q3：为什么 dtype 和向量化是数据工程问题，而不是性能洁癖？**
10000×2048 的指纹矩阵，float64 占 163.84 MB，int8 只占 20.48 MB，差 8 倍，直接决定能否放进内存。向量化把 Python 逐元素循环换成 C 层整块计算，实测提速约 136 倍。但 dtype 不能盲目调小：int8 累加会溢出，结果算错还不报错。

## 六、W4 衔接

- 清洗直接复用 `aidd.data_utils`，不重写
- 指纹矩阵沿用 `int8`
- 新模块（features / model）按 Day 4 的包结构添加
- 新功能先写测试，沿用 `pytest.ini` 与 `tmp_path`
- 草案已出：sklearn 随机森林预测 ESOL 溶解度，验收测试集 RMSE < 1.5
