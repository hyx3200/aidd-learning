# 第二周函数速查与深度复习手册

> 归属：W2（分子表示与数据集）总结 · 附录 A
> 覆盖范围：① W2 实际写代码时查过的 Python / pandas 函数；② W2 学习计划中出现的全部 RDKit API。
> 使用方式：写代码时查 §1；复习和面试前看 §2；搞混了看 §3；验收前做 §5。

---

## 0. 先建立一张"函数地图"

W2 的 `build_dataset.py` 一共就干了 5 件事，每件事对应的函数如下。**先记住这张图，比背函数名有用 10 倍。**

```
ChEMBL REST API
      │  requests.get(url, params, timeout)
      │  resp.raise_for_status() → resp.json()
      ▼
  list[dict]  ──rows.append(...)──►  pd.DataFrame(rows)
                                          │
                                          ▼
                              Chem.MolFromSmiles  →  mol / None
                                          │  df["mol"].isna().sum()
                                          │  df.dropna(subset=["mol"]).reset_index(drop=True)
                                          ▼
                    ┌─────────────────────┴─────────────────────┐
                    ▼                                           ▼
        Descriptors.MolWt / MolLogP …              AllChem.GetMorganFingerprintAsBitVect
        df["mw"] = df["mol"].apply(…)              DataStructs.ConvertToNumpyArray → np.ndarray
                    │                                           │
                    └─────────────────────┬─────────────────────┘
                                          ▼
                    df.to_csv(path, index=False)   /   fp_df.insert(0, "chembl_id", …)
```

---

## 1. 速查表（写代码时只看这一节）

### 1.1 Python 容器与累加器

| 写法 | 作用 | 返回 / 陷阱 |
|---|---|---|
| `rows.append(x)` | 把 `x` **整体**作为一个元素追加到末尾 | 原地修改，返回 `None`（别写 `rows = rows.append(x)`） |
| `rows.extend(iterable)` | 把可迭代对象**逐个元素**展开追加 | 参数必须是可迭代；`extend("abc")` 会拆成 3 个字符 |
| `rows, seen = [], set()` | 并行赋值，一次创建"结果列表 + 去重集合" | 两个变量类型不同，别写混 |
| `key in seen` | 集合成员判断，平均 O(1) | 集合里不能放 list/dict（不可哈希） |
| `seen.add(key)` | 加入集合，重复添加无副作用 | 集合自动去重，`len(seen)` 就是去重后数量 |
| `len(rows)` | 当前已收集条数 | 常用来判断是否达到 `TARGET_COUNT` |

### 1.2 pandas：读入 / 检查 / 清洗 / 落盘

| 函数 | 一句话作用 | 典型写法 | 关键参数 |
|---|---|---|---|
| `pd.DataFrame` | 由 list[dict] 造表 | `pd.DataFrame(rows)` | `columns=` 显式指定列序 |
| `pd.read_csv` | 读 CSV | `pd.read_csv("data/x.csv")` | `dtype=` 可提前省内存 |
| `df.shape` | 行数、列数 | `df.shape` → `(10000, 6)` | 无括号，是属性 |
| `df.dtypes` | 每列类型 | `df.dtypes` | 属性，不是方法 |
| `Series.apply` | 对每个元素调用函数 | `df["mol"] = df["smiles"].apply(Chem.MolFromSmiles)` | `args=(...)` 传额外位置参数 |
| `Series.map` | 逐元素映射（字典或函数） | `df["c"] = df["a"].map({1: "x"})` | 比 `apply` 快，但只做映射 |
| `Series.isna()` | 判缺失 → 布尔 Series | `df["mol"].isna()` | `isnull()` 是同义别名 |
| `Series.sum()` | 布尔求和 = 计数 | `df["mol"].isna().sum()` | `True` 当 1 |
| `Series.mean()` | 布尔求比例 | `df["mol"].notna().mean()` | 得 0~1 的比例 |
| `df.dropna` | 删含缺失的行/列 | `df.dropna(subset=["mol"])` | **必须给 `subset`**，否则任何列缺失都删行 |
| `df.drop_duplicates` | 去重 | `df.drop_duplicates(subset=["smiles_std"], keep="first")` | `keep="first"/"last"/False` |
| `df.reset_index` | 重建 0..n-1 连续索引 | `df.reset_index(drop=True)` | `drop=True` 否则多一列 `index` |
| `df.copy()` | 显式复制，避免改到原表 | `out = df.copy()` | 深拷贝 |
| `df.nlargest` | 取某列最大的 n 行 | `df.nlargest(5, "mw")` | `keep="all"` 处理并列 |
| `df.describe()` | 数值列统计八件套 | `df[["mw","logp"]].describe()` | `include="all"` 含非数值 |
| `Series.value_counts()` | 频次统计 | `df["logp"].round(0).value_counts()` | `normalize=True` 得占比 |
| `Series.str.len()` | 字符串长度 | `df["smiles"].str.len()` | 仅 object/category(string) 列 |
| `df.astype` | 转 dtype | `df["mw"] = df["mw"].astype("float32")` | 可传 dict 批量转 |
| `df.memory_usage` | 内存占用 | `df.memory_usage(deep=True).sum()` | `deep=True` 才算清字符串 |
| `df.insert` | 指定位置插列 | `fp_df.insert(0, "chembl_id", df["chembl_id"].values)` | 位置 0 = 最左 |
| `df.to_csv` | 落盘 | `df.to_csv("data/x.csv", index=False)` | **`index=False` 必加** |
| `pd.concat` | 上下/左右拼接 | `pd.concat([a, b], axis=0, ignore_index=True)` | 与 `merge` 用途不同 |
| `df.merge` / `pd.merge` | 按 key 关联两表 | `df.merge(fp_df, on="chembl_id", how="inner")` | 对应你笔记里的"Join" |

### 1.3 RDKit：解析与格式转换（`rdkit.Chem`）

| 函数 | 作用 | 典型写法 | 返回值 / 陷阱 |
|---|---|---|---|
| `Chem.MolFromSmiles` | SMILES → 分子对象 | `mol = Chem.MolFromSmiles(smi)` | 失败返回 **`None`**，不抛异常；必须判空 |
| `Chem.MolToSmiles` | 分子 → SMILES | `Chem.MolToSmiles(mol, canonical=True)` | 默认 `isomericSmiles=True`，保留手性 |
| `Chem.MolFromSmarts` | SMARTS → 查询模式 | `Chem.MolFromSmarts("[OX2H]")` | 用于子结构匹配 |
| `Chem.MolToSmarts` | 分子 → SMARTS | `Chem.MolToSmarts(mol)` | 少见，调试用 |
| `Chem.MolFromInchi` | InChI → 分子 | `Chem.MolFromInchi(inchi)` | 失败返回 `None` |
| `Chem.MolToInchi` | 分子 → InChI | `Chem.MolToInchi(mol)` | 唯一标识，跨库去重用 |
| `Chem.MolToInchiKey` | 分子 → InChIKey | `Chem.MolToInchiKey(mol)` | 27 字符哈希，适合做主键 |
| `Chem.MolFromMolBlock` | MolBlock 文本 → 分子 | `Chem.MolFromMolBlock(block)` | 读 SDF 时偶用 |
| `Chem.SDMolSupplier` | 流式读 SDF 文件 | `[m for m in Chem.SDMolSupplier("a.sdf")]` | 坏记录会是 `None`，同样要过滤 |
| `Chem.AddHs` | 补全显式氢 | `Chem.AddHs(mol)` | 生成 3D 构象前必做 |
| `Chem.RemoveHs` | 去掉显式氢 | `Chem.RemoveHs(mol)` | 2D 展示/指纹前清理 |
| `mol.GetNumAtoms()` | 原子数 | `mol.GetNumAtoms()` | **含氢与否取决于当前分子** |
| `mol.GetNumBonds()` | 键数 | `mol.GetNumBonds()` | 同上 |
| `mol.GetAtoms()` | 原子迭代器 | `for a in mol.GetAtoms():` | 元素是 `Atom` |
| `atom.GetSymbol()` | 元素符号 | `a.GetSymbol()` → `"C"` | 字符串 |
| `atom.GetIdx()` | 原子索引 | `a.GetIdx()` | 从 0 开始 |
| `atom.GetTotalValence()` | 总价态 | `a.GetTotalValence()` | 整数 |
| `mol.GetBonds()` | 键迭代器 | `for b in mol.GetBonds():` | 元素是 `Bond` |
| `bond.GetBondType()` | 键类型 | `b.GetBondType()` → `Chem.BondType.SINGLE` | 枚举 |

### 1.4 RDKit：分子描述符（`rdkit.Chem.Descriptors`）

| 函数 | 含义 | Lipinski 阈值 | 说明 |
|---|---|---|---|
| `Descriptors.MolWt(mol)` | 平均分子量 | ≤ 500 | 用同位素平均原子量 |
| `Descriptors.ExactMolWt(mol)` | 精确分子量 | — | 单同位素质量，质谱场景用 |
| `Descriptors.MolLogP(mol)` | Crippen LogP（脂溶性） | ≤ 5 | 越大越"油" |
| `Descriptors.NumHDonors(mol)` | 氢键供体数 | ≤ 5 | Lipinski 定义 |
| `Descriptors.NumHAcceptors(mol)` | 氢键受体数 | ≤ 10 | Lipinski 定义 |
| `Descriptors.TPSA(mol)` | 拓扑极性表面积 | — | 影响膜通透性，经验值 ≤ 140 Å² |
| `Descriptors.NumRotatableBonds(mol)` | 可旋转键数 | ≤ 10 | 越大越柔性 |
| `Descriptors.RingCount(mol)` | 环总数 | — | |
| `Descriptors.NumAromaticRings(mol)` | 芳香环数 | — | |
| `Descriptors.NumAliphaticRings(mol)` | 脂肪环数 | — | |
| `Descriptors.HeavyAtomCount(mol)` | 重原子数 | — | 不含氢 |
| `Descriptors.NumHeteroatoms(mol)` | 杂原子数 | — | 非 C/H |
| `Descriptors.FractionCSP3(mol)` | sp³ 碳占比 | — | 越高通常越易溶、越少毒性 |
| `Descriptors.MolMR(mol)` | 摩尔折射率 | — | |
| `Descriptors.CalcMolDescriptors(mol)` | **一次算出全部**描述符 | — | 返回 `dict`，探索期很方便 |

> 用法统一是 `df["mw"] = df["mol"].apply(Descriptors.MolWt)`。`Descriptors` 里的函数**只接受一个分子参数**，所以 `apply` 不用传 `args`。

### 1.5 RDKit：指纹与相似度

| 函数 | 作用 | 典型写法 |
|---|---|---|
| `AllChem.GetMorganFingerprintAsBitVect` | Morgan / ECFP 位向量 | `AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)` |
| `AllChem.GetHashedMorganFingerprint` | Morgan 计数版（哈希折叠） | `AllChem.GetHashedMorganFingerprint(mol, 2, nBits=2048)` |
| `AllChem.GetMorganFingerprint` | Morgan 计数版（不折叠成固定长度） | `AllChem.GetMorganFingerprint(mol, 2)` |
| `Chem.RDKFingerprint` | 路径指纹（老式，仍常用于对照） | `Chem.RDKFingerprint(mol, fpSize=2048)` |
| `AllChem.GetMACCSKeysFingerprint` | 166 位 MACCS 结构键 | `AllChem.GetMACCSKeysFingerprint(mol)` |
| `DataStructs.ConvertToNumpyArray` | RDKit 指纹 → NumPy 数组 | `DataStructs.ConvertToNumpyArray(fp, arr)` |
| `DataStructs.TanimotoSimilarity` | 位向量相似度（0~1） | `DataStructs.TanimotoSimilarity(fp1, fp2)` |
| `DataStructs.DiceSimilarity` | Dice 系数 | `DataStructs.DiceSimilarity(fp1, fp2)` |
| `DataStructs.CosineSimilarity` | 余弦相似度 | `DataStructs.CosineSimilarity(fp1, fp2)` |
| `DataStructs.BulkTanimotoSimilarity` | 一对多批量计算 | `DataStructs.BulkTanimotoSimilarity(q, fps)` |

**Morgan 关键参数：**

| 参数 | 默认 | 含义 |
|---|---|---|
| `radius` | 2 | 半径 2 → **ECFP4**（直径 4）；radius 3 → ECFP6 |
| `nBits` | 2048 | 折叠后的向量长度，越大冲突越少、越占内存 |
| `useChirality` | False | 是否区分手性，做立体异构相关任务要开 |
| `useFeatures` | False | 用官能团特征代替原子环境（FCFP） |

**转 NumPy 的标准写法：**

```python
import numpy as np
from rdkit import DataStructs

fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
arr = np.zeros((2048,), dtype=np.int8)     # 长度必须等于 nBits
DataStructs.ConvertToNumpyArray(fp, arr)   # 结果写进 arr，函数返回 None
```

> 若遇到 dtype 相关报错，把 `int8` 换成 `float32` 或 `float64` 即可（不同 RDKit 版本校验略有差异）。

### 1.6 RDKit：可视化（`rdkit.Chem.Draw`）

| 函数 | 作用 | 典型写法 |
|---|---|---|
| `Draw.MolToImage` | 单分子 2D 图 → PIL Image | `Draw.MolToImage(mol, size=(300, 300)).save("a.png")` |
| `Draw.MolsToGridImage` | 多分子拼图 | `Draw.MolsToGridImage(mols, molsPerRow=4, subImgSize=(200, 200))` |
| `Draw.MolToFile` | 直接存文件（不经过 PIL） | `Draw.MolToFile(mol, "a.png", size=(300, 300))` |

> `MolsToGridImage` 可传 `legends=["阿司匹林", ...]` 加下标；返回 PIL Image，在 Jupyter 里可直接显示，存盘要 `.save()`。

### 1.7 网络、进度条与数组

| 函数 | 作用 | 典型写法 | 注意 |
|---|---|---|---|
| `requests.get` | 发 GET 请求 | `requests.get(url, params=..., timeout=60)` | **必须给 `timeout`** |
| `resp.raise_for_status()` | 4xx/5xx 抛异常 | 紧跟 `get` 之后 | 不加会拿到错误页当 JSON 解析 |
| `resp.json()` | 解析响应为 dict | `data = resp.json()` | 依赖 Content-Type |
| `requests.Session()` | 复用 TCP 连接 | `with requests.Session() as s:` | 批量请求快 2~3 倍 |
| `time.sleep(0.2)` | 限速，礼貌访问 | 每页之间调用 | 公共 API 必备 |
| `tqdm(iterable, desc=...)` | 进度条 | `for x in tqdm(df["smiles"], desc="指纹"):` | `total=` 无 `len` 时必传 |
| `np.zeros` | 预分配数组 | `np.zeros((2048,), dtype=np.int8)` | 比 `np.array([])` 追加快得多 |
| `np.stack` | 列表堆成矩阵 | `np.stack(fp_list)` → `(N, 2048)` | 各元素形状要一致 |
| `np.linalg.norm` | 向量模长 | `np.linalg.norm(a)` | 手写余弦相似度时用 |
| `arr.sum(axis=1)` | 按行求和 | `fp.sum(axis=1)` → 每行置位数 | 向量化，别写 for 循环 |

---

## 2. 深度复习（按"为什么"组织，不是按 API 罗列）

### 专题 1：三种"往容器里加东西"的模式，选错就出 bug

**一句话结论：** 单个对象用 `append`，一批元素用 `extend`，批量收集 + 去重用 `rows + seen`。

**原理对照：**

```python
rows = []
rows.append([1, 2, 3])    # [[1, 2, 3]]      整个 list 成一个元素
rows.extend([1, 2, 3])    # [1, 2, 3, …]     逐个展开
rows.extend("abc")        # 追加 'a','b','c'  ← 字符串也是可迭代，最常见的坑
```

`append` 不关心参数是否可迭代，它只是把引用塞进列表尾部；`extend` 要求参数可迭代，内部逐个 `append`。

**`rows, seen` 双累加器模式**（伪代码）：

```python
rows, seen = [], set()
for item in data:
    key = item["id"]
    if key in seen:      # O(1) 判断，比 list 的 O(n) 快几个数量级
        continue
    seen.add(key)
    rows.append(item)
```

为什么不用 `if item not in rows`？
- `list` 的 `in` 是线性扫描，1 万条时最坏 5000 万次比较
- `set` 用哈希表，平均 O(1)

**自测：** 为什么 `seen` 不能存 `dict` 或 `list`？（提示：哈希）

---

### 专题 2：pandas 缺失值三步曲 —— `isna` → `dropna` → `reset_index`

**一句话结论：** 先数、再删、最后重建索引，三步缺一不可。

**① `df["mol"].isna().sum()`**

- `isna()` 返回布尔 Series，`None` / `np.nan` / `pd.NA` / `pd.NaT` 都算缺失
- `.sum()` 把 `True` 当 1 相加 → 缺失条数
- 等价写法：`isnull()`、`len(df) - df["mol"].notna().sum()`、`df["mol"].isna().value_counts()`

**② `df.dropna(subset=["mol"])`**

| 参数 | 默认 | 用错会怎样 |
|---|---|---|
| `axis` | 0（按行删） | 设成 1 会删整列 |
| `how` | `"any"` | 与 `subset` 组合：几列里任一缺失就删 |
| `subset` | `None` | **不给就检查全部列**，`pref_name` 为 `None` 的行会被误删 |
| `inplace` | `False` | 用了 `inplace=True` 就没有返回值可接 |

这就是为什么必须写 `subset=["mol"]`：我们只想剔除"分子解析失败"的行，其他列缺不缺不影响。

**③ `.reset_index(drop=True)`**

删行后索引会留空洞（0,1,3,4…）。不重建索引，后面 `df.iloc[i]`、`fp_df.insert(..., df["chembl_id"].values)` 这类按位置对齐的操作就可能错位。`drop=True` 是为了不把旧索引变成新列。

**自测：** 如果 `dropna` 后不 `reset_index`，`pd.concat` 会出现什么问题？

---

### 专题 3：`Series.apply` 的本质，以及为什么 RDKit 无法向量化

**一句话结论：** `apply` 就是"帮你写 for 循环"，它不是加速器。

**它做了什么：**

```python
df["mol"] = df["smiles"].apply(Chem.MolFromSmiles)
# 本质等价于：
mols = []
for smi in df["smiles"]:
    mols.append(Chem.MolFromSmiles(smi))
df["mol"] = mols
```

**为什么不能向量化？**
NumPy 的向量化要求数组元素是**同构、可批量运算的标量**。RDKit 的 `Mol` 是 C++ 对象，每个分子的原子数、拓扑都不同，不存在"统一的数学运算"。所以 `apply` 已经是最优写法之一。

**性能常识（别记错）：**
- `apply` 比手写 for 快 10%~30%（省了 Python 层循环开销），但**仍是逐元素调用**
- 真正快的是：① 用 `rdkit.Chem.rdMolDescriptors` 的原生批量函数；② 多进程 `multiprocessing.Pool`；③ 改用指纹矩阵后所有后续计算都在 NumPy 里批量做

**`apply` vs `map`：**
- `map` 只做逐元素映射，参数是 dict/Series/函数，速度最快
- `apply` 支持 `args=(...)` 传额外参数，能访问 `Series.name` 等元信息

**陷阱：** `df["mol"]` 里如果混着 `None`，`apply` 会把 `None` 传进函数，所以要么先 `dropna`，要么函数内部判空。

---

### 专题 4：把分子变成数字的三条路（描述符 / 指纹 / 图）

这是 W2 最核心的认知，也是面试最爱问的"你懂不懂分子表征"。

| 路径 | 代表 API | 输出 | 优点 | 缺点 |
|---|---|---|---|---|
| **描述符** | `Descriptors.MolWt` 等 | 几十个可解释标量 | 可解释、可做规则筛选 | 信息有损，需人工选特征 |
| **指纹** | `AllChem.GetMorganFingerprintAsBitVect` | 2048 位 0/1 向量 | 无需特征工程、捕捉局部子结构 | 不可解释、固定长度会哈希冲突 |
| **图** | PyG（W7 内容） | 节点 + 边 | 保留完整拓扑、端到端学习 | 实现复杂、需 GPU |

**记忆锚点：**
- 描述符回答"这个分子**多大多油多极性**"（全局性质）
- 指纹回答"这个分子**包含哪些局部结构片段**"（局部环境）
- 图回答"原子之间**怎么连**"（完整拓扑）

**Lipinski 五规则就是把描述符变成可用规则：**

```
MW ≤ 500, LogP ≤ 5, HBD ≤ 5, HBA ≤ 10   （可旋转键 ≤ 10 为扩展规则）
违规数 = sum([mw>500, logp>5, hbd>5, hba>10])
```

注意 `sum([True, False, ...])` 在 Python 里直接得整数，这是最简洁的写法。

---

### 专题 5：Tanimoto、Dice、Cosine 到底用哪个

**一句话结论：** 位向量（0/1）用 Tanimoto；计数向量用 Cosine；Dice 用于和某些论文对齐。

| 指标 | 公式（a、b 为 1 的个数，c 为共同为 1 的个数） | 适用 |
|---|---|---|
| Tanimoto | `c / (a + b - c)` | **化学信息学默认**，ECFP/MACCS 都用它 |
| Dice | `2c / (a + b)` | 与 Tanimoto 单调相关，值更大更"好看" |
| Cosine | `c / sqrt(a·b)` | 计数型指纹（`GetHashedMorganFingerprint`） |

**为什么化学界偏爱 Tanimoto：** 分子指纹极度稀疏（2048 位里通常只有 50~100 个 1），Tanimoto 对"共同片段少"的惩罚更重，更能拉开结构差异；而且它是 Jaccard 系数，有明确集合语义。

**直觉校验（W2 已做过）：**
- 阿司匹林 vs 水杨酸 ≈ 0.5+（骨架相同，只差一个乙酰基）
- 阿司匹林 vs 咖啡因 ≈ 0.1 左右（结构差异大）

**陷阱：** 别把 `ConvertToNumpyArray` 后的数组直接喂给 `DataStructs.TanimotoSimilarity`——它要的是 RDKit 指纹对象。如果已经有了 NumPy 数组，用 `sklearn.metrics.jaccard_score` 或手算。

---

### 专题 6：落盘的两张表 —— 为什么拆开，`index=False` 为什么必加

**① `to_csv(path, index=False)`**

不写 `index=False`，CSV 第一列就是 `0,1,2,…`。下次 `read_csv` 会多出一个 `Unnamed: 0` 列——这是 pandas 用户最高频的坑，没有之一。

**② 宽表拆分：描述符表和指纹表分开存**

| 表 | 列数 | 大小 | 用途 |
|---|---|---|---|
| `chembl_dataset.csv` | ~6 | 几 MB | 人眼看、做筛选、做质量报告 |
| `chembl_fingerprints.csv` | 2049 | 几十 MB | 直接喂模型 |

如果合成一张表：2049 列宽表用 Excel 打不开、`describe()` 卡死、diff 不可读、版本管理无意义。**列数差两个数量级的数据，天然应该分表**，用 `chembl_id` 关联。

**③ `df.insert(0, ...)` 的作用**

`insert` 能把关联键放到最左列，方便人眼核对。注意 `value` 传的是 `df["chembl_id"].values`（NumPy 数组，按**位置**对齐）而不是 Series（按**索引**对齐）——指纹表刚 `reset_index` 过，索引是 0..n-1，两者恰好一致；但一旦某张表索引有空洞，传 Series 就会错位。用 `.values` 是更稳的写法。

---

## 3. 易混淆对照表（考前 5 分钟看这一节）

| 易混对 | 区别 | 怎么选 |
|---|---|---|
| `append` / `extend` | 整体加入 / 展开加入 | 加一条记录用 `append`，合并一批用 `extend` |
| `apply` / `map` | 通用函数调用 / 逐元素映射 | 需要传参用 `apply`，纯映射用 `map`（更快） |
| `isna` / `isnull` | 完全等价的别名 | 随便用，团队统一即可 |
| `isna` / `notna` | 判缺失 / 判非缺失 | 数缺失用 `isna().sum()`，数有效用 `notna().sum()` |
| `dropna` 带 `subset` / 不带 | 只看指定列 / 看所有列 | 数据清洗几乎总是带 `subset` |
| `reset_index(drop=True)` / 不带 `drop` | 丢弃旧索引 / 旧索引变列 | 99% 场景用 `drop=True` |
| `MolFromSmiles` / `MolFromSmarts` | 解析真实分子 / 解析查询模式 | 匹配用 SMARTS |
| `MolToSmiles` / `MolToInchi` | 人可读、非唯一 / 唯一标识 | 展示用 SMILES，去重用 InChIKey |
| `Descriptors` / `Fingerprints` | 少量可解释标量 / 千维不可解释向量 | 规则筛选用前者，建模用后者 |
| `GetMorganFingerprintAsBitVect` / `GetMorganFingerprint` | 定长 0/1 / 不定长计数 | 传统 ML 用前者，需要计数信息用后者 |
| `Tanimoto` / `Dice` | `c/(a+b-c)` / `2c/(a+b)` | 化学默认 Tanimoto |
| `to_csv` 不带 `index=False` | 多一列行号 | 永远带上 |
| `merge` / `concat` | 按 key 横向关联 / 按行或列堆叠 | 合并 ID 用 `merge`，纵向拼接用 `concat` |
| `Descriptors.MolWt` / `ExactMolWt` | 平均质量 / 单同位素质量 | 建模用 `MolWt`，质谱用 `ExactMolWt` |

---

## 4. 常见报错 → 函数溯源表

| 报错 | 大概率原因 | 对应函数 |
|---|---|---|
| `TypeError: object of type 'NoneType' has no len()` | SMILES 解析失败没判空 | `Chem.MolFromSmiles` |
| `AttributeError: 'NoneType' object has no attribute 'GetNumAtoms'` | 同上 | 同上 |
| `ValueError: Length of values does not match length of index` | `insert` 时 Series 索引和表索引不一致 | `df.insert` + `.values` |
| `KeyError: 'page_meta'` | API 返回错误页，不是正常 JSON | `resp.raise_for_status()` |
| `Unnamed: 0` 列 | 存 CSV 没写 `index=False` | `df.to_csv` |
| `SettingWithCopyWarning` | 对切片赋值 | `df.copy()`（pandas 3.0 起 CoW 默认开启，改为静默不生效，更危险） |
| `RDKit ERROR: Explicit valence for atom # …` | 分子价态非法 | `Chem.MolFromSmiles` 返回 `None` |
| `ModuleNotFoundError: rdkit` | 环境没激活或装到别的环境 | `conda activate aidd` |

---

## 5. 自测 20 题（答案在后，先自己答）

1. `rows.append([1,2])` 和 `rows.extend([1,2])` 后 `len(rows)` 分别是多少？
2. 为什么去重要用 `set` 而不是 `list`？
3. `df["mol"].isna().sum()` 里的 `True` 被当成什么？
4. `dropna()` 不写 `subset` 会发生什么？
5. `reset_index()` 不写 `drop=True` 会多出什么？
6. `Series.apply` 是不是向量化操作？为什么？
7. RDKit 为什么不能像 NumPy 那样对分子做批量运算？
8. `Descriptors.MolWt` 和 `ExactMolWt` 的区别？
9. Lipinski 五规则的四个阈值分别是多少？
10. Morgan 指纹 `radius=2` 对应 ECFP 几？
11. `nBits` 调大会带来什么代价？
12. `useChirality=True` 会影响什么？
13. 位向量相似度应该用哪个函数？
14. Tanimoto 公式是什么？为什么分子指纹偏爱它？
15. `DataStructs.ConvertToNumpyArray` 的数组长度必须等于什么？
16. 描述符表和指纹表为什么要分开存？
17. `to_csv` 不加 `index=False` 会产生什么列？
18. `df.insert(0, "id", df["id"].values)` 里为什么用 `.values`？
19. `GetMorganFingerprintAsBitVect` 和 `GetMorganFingerprint` 输出有何不同？
20. `mol.GetNumAtoms()` 统计的原子数含不含氢？取决于什么？

<details>
<summary>参考答案</summary>

1. 1 和 2。
2. `set` 成员判断平均 O(1)，`list` 是 O(n)。
3. 1。
4. 任何一列有缺失的行都会被删（`how="any"`），可能误删大量有效数据。
5. 多出一列名为 `index` 的旧索引。
6. 不是。它只是省掉了 Python 循环的书写，本质仍是逐元素调用。
7. `Mol` 是 C++ 对象且每个分子拓扑不同构，无法组织成同构数组做批量标量运算。
8. `MolWt` 用平均原子量，`ExactMolWt` 用最丰同位素质量。
9. MW ≤ 500、LogP ≤ 5、HBD ≤ 5、HBA ≤ 10。
10. ECFP4。
11. 冲突减少但内存和计算量线性增加（2048 → 4096 翻倍）。
12. 是否把手性信息编进指纹，影响对映异构体的可区分性。
13. `DataStructs.TanimotoSimilarity`（或 `BulkTanimotoSimilarity`）。
14. `c/(a+b-c)`；因为指纹极稀疏，它对"共同片段少"惩罚更重，区分度更好。
15. 指纹的位数 `nBits`。
16. 列数差两个数量级，宽表不可读、不可 diff、内存浪费、Excel 打不开。
17. 行索引列（0,1,2…），回读时变成 `Unnamed: 0`。
18. `.values` 按位置对齐，避免索引不一致导致错位。
19. 前者是定长 0/1 位向量，后者是不定长计数向量（未折叠）。
20. 取决于分子是否 `AddHs` 过；`MolFromSmiles` 默认隐式氢，不计入。

</details>

---

## 6. 索引（按字母，应急用）

| 函数 | 章节 |
|---|---|
| `AllChem.GetMorganFingerprintAsBitVect` | 1.5 |
| `AllChem.GetHashedMorganFingerprint` | 1.5 |
| `Chem.AddHs` / `Chem.RemoveHs` | 1.3 |
| `Chem.MolFromSmarts` | 1.3 |
| `Chem.MolFromSmiles` | 1.3 |
| `Chem.MolToInchi` / `MolToInchiKey` | 1.3 |
| `Chem.MolToSmiles` | 1.3 |
| `Chem.SDMolSupplier` | 1.3 |
| `DataStructs.BulkTanimotoSimilarity` | 1.5 |
| `DataStructs.ConvertToNumpyArray` | 1.5 |
| `DataStructs.TanimotoSimilarity` | 1.5 |
| `Descriptors.*` | 1.4 |
| `Descriptors.CalcMolDescriptors` | 1.4 |
| `Draw.MolToImage` / `MolsToGridImage` | 1.6 |
| `df.astype` / `memory_usage` | 1.2 |
| `df.drop_duplicates` | 1.2 |
| `df.dropna` | 1.2 / 专题 2 |
| `df.insert` | 1.2 / 专题 6 |
| `df.merge` / `pd.concat` | 1.2 |
| `df.reset_index` | 1.2 / 专题 2 |
| `df.to_csv` | 1.2 / 专题 6 |
| `lst.append` / `lst.extend` | 1.1 / 专题 1 |
| `requests.get` / `Session` | 1.7 |
| `Series.apply` / `map` | 1.2 / 专题 3 |
| `Series.isna` | 1.2 / 专题 2 |
| `tqdm` | 1.7 |
| `np.zeros` / `np.stack` / `np.linalg.norm` | 1.7 |
