# AI制药 · 第二周周末上午学习指南

> **时间**：周末上午 5 小时（建议 09:00–14:00，含 10 分钟休息 + 30 分钟缓冲）
> **前置条件**：周一到周三已完成（SMILES canonical + 安全解析、分子描述符、Morgan 指纹、子结构匹配），conda 环境 `aidd` 已激活，RDKit 能正常导入
> **学习对象**：有一定 Python 基础，知道 `requests.get` 基本用法，熟悉 `pandas.DataFrame` 基本操作
> **核心目标**：独立构建 `build_dataset.py`，从 ChEMBL REST API 拉取 10000 条小分子 → RDKit 清洗 → 计算 Morgan 指纹 → 产出两张 CSV
> **本周验收物**：`build_dataset.py` + `chembl_dataset.csv` + `chembl_fingerprints.csv`（推送 GitHub 后验收）

---

## 目录

1. [阶段 0：准备检查（5 分钟）](#阶段-0准备检查5-分钟)
2. [知识点 5-1：ChEMBL 数据库与 REST API 机制（60 分钟）](#知识点-5-1chembl-数据库与-rest-api-机制60-分钟)
3. [知识点 5-2：requests 高级用法 + pandas 实时拼装（30 分钟）](#知识点-5-2requests-高级用法--pandas-实时拼装30-分钟)
4. [知识点 5-3：本周主任务 build_dataset.py（180 分钟）](#知识点-5-3本周主任务-build_datasetpy180-分钟)
5. [验收自查清单（15 分钟）](#验收自查清单15-分钟)
6. [常见坑与应急预案](#常见坑与应急预案)
7. [时间分配汇总](#时间分配汇总)

---

## 阶段 0：准备检查（5 分钟）

### 操作步骤（PowerShell 逐行执行）

```powershell
# ① 激活 conda 环境
conda activate aidd

# ② 进入项目目录（按自己实际路径改）
cd E:\aidd-learning

# ③ 确认本周依赖已装
pip show requests pandas tqdm numpy
# 如果缺包，一次性装齐
pip install requests pandas tqdm numpy

# ④ 快速测一下网络能通 ChEMBL
python -c "import requests; r=requests.get('https://www.ebi.ac.uk/chembl/api/data/molecule.json?limit=1'); print('HTTP', r.status_code)"
# 预期输出: HTTP 200（如果超时，检查代理或稍后重试）
```

> **如果第 ④ 步超时**：ChEMBL 是欧洲 EBI 托管，国内偶尔慢。解决办法：
> - 把 `timeout=30` 改成 `timeout=60` 再试
> - 或者临时开代理（如果你有）
> - 实在不行，把 `TARGET_COUNT` 改成 1000 先跑通流程，周末下午验收时说明网络情况

---

## 知识点 5-1：ChEMBL 数据库与 REST API 机制（60 分钟）

### 知识点来源（**必读**）

| 文档 | 用途 | 精读章节 |
|---|---|---|
| [ChEMBL Web Services 官方文档](https://chembl.gitbook.io/chembl-interface-documentation/web-services/chembl-data-web-services) | API 所有端点、参数、分页规则 | §Molecule endpoint / Activity endpoint / Pagination |
| [ChEMBL 数据字典](https://www.ebi.ac.uk/chembl/wiki/using-chembl) | 理解返回字段的化学含义 | Molecule Structure 部分 |
| [requests 官方 Quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) | Python 调 REST API 的标准库 | Passing Parameters / Response Content / JSON Response |
| [REST API 分页模式科普](https://cloud.google.com/blog/products/api-management/understanding-grpc-rest-and-realtime-apis) | cursor vs offset 两种分页机制（理解为什么 ChEMBL 选 cursor） |

### 核心讲解（3 件事必须吃透）

#### ① ChEMBL 是什么？为什么选它？

ChEMBL（**Ch**emical **E**valuation of **M**olecules **B**y **L**igand Design）是 EMBL-EBI 维护的 **开放药物活性数据库**：

| 指标 | 数值 | 制药意义 |
|---|---|---|
| 收录分子 | ~240 万 | 几乎覆盖了所有已发表的药物化学研究 |
| 生物活性数据 | ~2500 万条 | IC₅₀ / Ki / Kd / EC₅₀——有"有标注"的分子才能训练性质预测模型 |
| 来源 | 人工 + NLP 从 7 万+ 文献提取 | 不是随便爬虫，是经过专家 curation 的 |

**和其他数据源对比**：
- PubChem：更大（~1 亿分子），但活性数据标注少，偏向化学信息而非药物活性
- ZINC：虚拟筛选库，偏向可合成性，活性数据弱
- BindingDB：活性数据也多，但 API 不如 ChEMBL 友好

**结论**：AI 制药第一站选 ChEMBL——分子够多、有活性标注、REST API 成熟、注册免费。

#### ② REST API 通信机制（理解请求→响应→分页）

一次完整的 ChEMBL API 调用：

```
┌─ 你的 Python 脚本 ──────────────────────────────┐
│  requests.get(                                     │
│    url="https://www.ebi.ac.uk/chembl/api/data/    │
│         molecule.json",                           │
│    params={                                        │
│      "molecule_type": "Small molecule",            │
│      "limit": 1000     ← 单页最多 1000（服务器硬限制）│
│    },                                              │
│    timeout=60                                      │
│  )                                                 │
└───────────────────────────────────────────────────┘
            │ HTTP GET
            ▼
┌─ ChEMBL 服务器 ─────────────────────────────────┐
│  查数据库 → 返回 JSON：                             │
│  {                                                 │
│    "molecules": [ ... 1000 条 ... ],               │
│    "page_meta": {                                  │
│      "limit": 1000,                                │
│      "offset": 0,                                  │
│      "total_count": 2400000,                       │
│      "next": "https://www.ebi.ac.uk/chembl/api/    │
│              data/molecule.json?limit=1000&         │
│              molecule_type=Small+molecule&          │
│              offset=1000"   ← 下一页 URL（完整）     │
│    }                                               │
│  }                                                 │
└───────────────────────────────────────────────────┘
            │ JSON Response
            ▼
┌─ 你的脚本继续处理 ───────────────────────────────┐
│  data["page_meta"]["next"] != None → 继续翻页       │
│  data["page_meta"]["next"] == null → 翻完了，退出     │
└───────────────────────────────────────────────────┘
```

**两种分页机制对比**：

| 机制 | 例子 | 特点 |
|---|---|---|
| **Offset 分页** | `?offset=0&limit=1000` | 简单，但大 offset 时数据库要跳过前 N 条，越翻越慢 |
| **Cursor 分页** | 返回完整的 `next` URL，里面带内部游标 | 服务器维护游标，每页时间相同，ChEMBL 选的就是这个 |

#### ③ ChEMBL API 关键端点一览（只记本周要用到的）

| 端点 | 用途 | 本周用不用 |
|---|---|---|
| `GET /api/data/molecule.json` | 分子基础信息 + 结构 SMILES | ✅ 主任务 |
| `GET /api/data/activity.json` | 生物活性数据（IC50/Ki） | ❌ 第三周用 |
| `GET /api/data/target.json` | 靶点（蛋白）信息 | ❌ 第三周用 |
| `GET /api/data/molecule/{CHEMBL_ID}` | 查单个分子详情 | ✅ 调试用 |

### 小脚本：理解 API（新建 `w2_chembl_api.py`）

**这是理解主任务的前置练习，必须先跑通再写 build_dataset.py。** 手打一遍。

```python
"""ChEMBL API 基础用法理解脚本
目的：理解请求-响应结构 + 分页机制
"""
import requests

BASE = "https://www.ebi.ac.uk/chembl/api/data"

# ================ 例 1：按名字精确查分子 ================
print("=== 例 1：查 aspirin ===")
resp = requests.get(
    f"{BASE}/molecule.json",
    params={"pref_name__icontains": "aspirin", "limit": 5},
    timeout=30
)
resp.raise_for_status()   # 4xx / 5xx 会抛异常，工业级代码必须写
data = resp.json()

print(f"找到 {len(data['molecules'])} 条结果")
for m in data["molecules"]:
    struct = m.get("molecule_structures")
    smi = struct["canonical_smiles"] if struct else "N/A"
    name = str(m.get("pref_name", "?"))
    print(f"  {m['chembl_id']:12s} {name:20s} {smi}")

# ================ 例 2：观察 page_meta 结构 ================
print("\n=== 例 2：page_meta 分页信息 ===")
resp2 = requests.get(
    f"{BASE}/molecule.json",
    params={"molecule_type": "Small molecule", "limit": 2},
    timeout=30
)
data2 = resp2.json()
print(f"page_meta 完整字段:")
for k, v in data2["page_meta"].items():
    print(f"  {k}: {v}")
print(f"本页 molecule 数量: {len(data2['molecules'])}")
print(f"next URL 存在吗: {data2['page_meta']['next'] is not None}")
print(f"total_count: {data2['page_meta']['total_count']:,} 条小分子！")

# ================ 例 3：翻一页验证 next URL ================
print("\n=== 例 3：翻到第二页 ===")
next_url = data2["page_meta"]["next"]
if next_url:
    resp3 = requests.get(next_url, timeout=30)  # next 已含所有参数，不需要 params
    data3 = resp3.json()
    print(f"第二页第一条 chembl_id: {data3['molecules'][0]['chembl_id']}")
    print(f"第二页的 next URL 还在: {data3['page_meta']['next'] is not None}")
```

### 操作步骤

1. VS Code 打开项目目录 `E:\aidd-learning`
2. 新建文件 `w2_chembl_api.py`，**手打**（不会的 `requests` 用法自己查官方 Quickstart）
3. `Ctrl+J` 开终端 → `conda activate aidd` → `python w2_chembl_api.py`
4. **观察点**：
   - 例 1 应该输出 5 条结果，包括 CHEMBL12029（阿司匹林）
   - 例 2 的 `total_count` 应该是几百万级别（ChEMBL 全部小分子）
   - 例 3 能成功翻到第二页，说明分页机制理解正确

### 练习题目

**练习 5.1**（原始练习）：把 `pref_name__icontains` 改成 `"ibuprofen"` 再跑一次。观察返回的 chembl_id 是什么，SMILES 是什么。确认你能完整读懂"请求参数 → 响应 JSON → 提取字段"的链路。

**练习 5.2**（额外）：用 `requests.get(f"{BASE}/molecule/CHEMBL12029}")` 查单个分子详情，打印它的所有顶层 key。看看除了 SMILES 还有什么有用字段（比如 `mw`、`molfile`）。

**练习 5.3**（进阶）：写一个循环，翻 3 页小分子（每页 limit=1000），累计收集所有 molecule，然后打印总数和最后一条的 chembl_id。预期收集 3000 条。

<details>
<summary>🔒 练习 5.3 参考答案</summary>

```python
rows = []
url = f"{BASE}/molecule.json"
params = {"molecule_type": "Small molecule", "limit": 1000}
page_count = 0
while url and page_count < 3:
    resp = requests.get(url, params=params, timeout=30)
    data = resp.json()
    rows.extend(data["molecules"])
    url = data["page_meta"]["next"]
    params = None   # 后续页 next URL 已含完整参数
    page_count += 1
print(f"总共收集: {len(rows)} 条")     # 预期 3000
print(f"最后一条: {rows[-1]['chembl_id']}")
```

注意 `params=None` 这一行——`requests.get(url, params=None)` 等价于只按 URL 里的完整参数请求。如果漏掉了这行，第二页会重新带上旧 params 导致重复。
</details>

---

## 知识点 5-2：requests 高级用法 + pandas 实时拼装（30 分钟）

### 知识点来源
- [requests 官方高级用法 — Session 对象](https://requests.readthedocs.io/en/latest/user/advanced/#session-objects)
- [pandas.DataFrame 构造 — from_records](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.from_records.html)（比逐行 append 快 10–100 倍）

### 核心讲解（build_dataset.py 要用到的两个效率点）

#### ① 为什么要用 `requests.Session`

普通 `requests.get` 每次请求都要重新建立 TCP 连接 + TLS 握手。10 页 ChEMBL 请求省不了多少，但如果是 50 页以上的批量请求，Session 对象复用连接能快 **30–50%**。

```python
# 慢速写法：每次新建连接
resp = requests.get(url, ...)
resp2 = requests.get(url2, ...)

# 高效写法：Session 复用连接
session = requests.Session()
resp = session.get(url, ...)      # 建立连接
resp2 = session.get(url2, ...)    # 复用连接，跳过握手
```

本周的 `build_dataset.py` 原始代码用的是 `requests.get`（非 Session），这没问题——初学者够用就行。但面试时被问到"为什么 ChEMBL 批量拉取建议用 Session"时要能说清楚。

#### ② pandas DataFrame 不要逐行 append

反模式（别写）：
```python
df = pd.DataFrame()
for m in molecules:
    df = df.append({"smiles": m["canonical_smiles"]}, ignore_index=True)
# ❌ 每 append 一次就整体复制一遍 DataFrame，10000 条会慢 100 倍
```

正确模式（build_dataset.py 用的）：
```python
rows = []                                    # ① 用 Python list 累积 dict
for m in molecules:
    rows.append({"smiles": m["canonical_smiles"]})
df = pd.DataFrame(rows)                      # ② 循环结束后一次性构造
# ✅ list.append 是 O(1)，DataFrame 构造一次 O(n)，总共快 10–100 倍
```

**这个差异在工业级代码里是性能优化的基本功**——面试时被问到"为什么你用 list 累积再 DataFrame 一次性构造"，答得出来加分。

### 练习题目

**练习 5.4**：写一个小 benchmark，分别用"逐行 append 到 DataFrame"和"list 累积后一次性构造"两种方式，循环填 1000 行数据到 DataFrame，用 `time.time()` 计时，对比两者耗时。预期后者快 **10 倍以上**。

---

## 知识点 5-3：本周主任务 build_dataset.py（180 分钟）

> 这是整个 W2 的验收脚本。**不要复制粘贴！** 对照"分块讲解"一节，**分 5 块自己手打**，每打完一块就跑一次看看有没有报错。

### 脚本全景图

```
build_dataset.py 执行流程：

┌──────────────────────────────────────────────────────────────────┐
│ Step 1: fetch_molecules(TARGET_COUNT=10000)                        │
│   ChEMBL API 分页循环 → 累积 list[dict] → 返回 DataFrame            │
│   预计耗时 2–5 分钟（网络）                                            │
└───────────────────────────┬──────────────────────────────────────┘
                            │ df ≈ 10000 行 × 2 列 (chembl_id, smiles)
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│ Step 2: RDKit 清洗                                                    │
│   Chem.MolFromSmiles(smiles).apply 到整列                              │
│   删除解析失败的行（mol 为 None）                                        │
│   预计耗时 30 秒                                                        │
└───────────────────────────┬──────────────────────────────────────┘
                            │ df ≈ 9500 行（5% 清洗掉）
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│ Step 3: 计算 4 个 Lipinski 描述符                                      │
│   Descriptors.MolWt / MolLogP / NumHDonors / NumHAcceptors            │
│   预计耗时 1 分钟                                                       │
└───────────────────────────┬──────────────────────────────────────┘
                            │ df ≈ 9500 行 × 6 列
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│ Step 4: 计算 Morgan 指纹（radius=2, 2048 位）                            │
│   tqdm 进度条循环（单条指纹计算 × 9500 次）                                 │
│   预计耗时 5–10 分钟 ⚠️ 最慢的一步                                     │
└───────────────────────────┬──────────────────────────────────────┘
                            │ fp_df: 9500 行 × 2048 列
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│ Step 5: 保存 CSV                                                       │
│   chembl_dataset.csv  → chembl_id + smiles + 4 描述符 (主表)          │
│   chembl_fingerprints.csv → chembl_id + 2048 列指纹                    │
│   预计耗时 10 秒（磁盘 IO）                                              │
└──────────────────────────────────────────────────────────────────┘
```

### 分块讲解（面试高频考点）

#### 块 1：常量与 fetch_molecules 函数

```python
import time
import requests
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs, Descriptors
from tqdm import tqdm
import numpy as np

BASE = "https://www.ebi.ac.uk/chembl/api/data"
TARGET_COUNT = 10000

def fetch_molecules(limit_total: int) -> pd.DataFrame:
    """分页拉取小分子分子，去重后返回 DataFrame"""
    url = f"{BASE}/molecule.json"
    params = {
        "molecule_type": "Small molecule",   # 关键过滤条件：只要小分子（排除蛋白等）
        "limit": 1000,                         # API 单页硬上限
    }
    rows, seen = [], set()
    while url and len(rows) < limit_total:
        resp = requests.get(url, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        for m in data["molecules"]:
            struct = m.get("molecule_structures")
            if not struct:                    # 有些分子没有 2D 结构数据
                continue
            smi = struct.get("canonical_smiles")
            if not smi or smi in seen:         # 去重：已见过的 canonical SMILES 跳过
                continue
            seen.add(smi)
            rows.append({
                "chembl_id": m.get("molecule_chembl_id") or m.get("chembl_id", "N/A"),
                "smiles": smi,
            })
            if len(rows) >= limit_total:
                break
        url = data["page_meta"]["next"]        # cursor 翻页：next=null 时 while 退出
        params = None                          # ⚠️ 后续页 next URL 已含完整参数
        print(f"已获取 {len(rows)} 条...")
        time.sleep(0.2)                        # 公共 API 礼貌限速
    return pd.DataFrame(rows[:limit_total])
```

**面试高频问题**：

| 问题 | 回答要点 |
|---|---|
| `molecule_type: "Small molecule"` 为什么要加？ | ChEMBL 数据库里除了小分子还有生物分子（蛋白、核酸），加这个过滤能确保只拿到有 SMILES 的标准小分子 |
| `seen` 集合去重的意义？ | 不同 chembl_id 可能指向同一个 canonical SMILES（比如不同盐形式），用 canonical SMILES 去重才能避免重复训练样本 |
| `params = None` 为什么需要？ | 第一页 url 不含参数，靠 `params` 传入。后续 `url` 已是完整的 `next` URL（含 limit/molecule_type/offset），再传 `params` 会产生重复 query string |
| `time.sleep(0.2)` 是必须的吗？ | ChEMBL 公开 API 建议限速 5 请求/秒，0.2 秒间隔刚好。真实工作里打爆公共 API 会被封 IP |
| 为什么 `rows[:limit_total]` 切片？ | while 循环内 break 后 rows 可能刚好等于 limit_total，切片防御性编程——如果去重导致 rows 少于预期也没问题 |

#### 块 2：morgan_fp 函数（回顾周三内容）

```python
def morgan_fp(smiles: str, radius=2, nbits=2048):
    """SMILES 字符串 → Morgan 指纹 numpy 数组；解析失败返回 None"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None                                         # 防御性：坏 SMILES 不崩溃
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=nbits)
    arr = np.zeros((nbits,), dtype=np.int8)
    DataStructs.ConvertToNumpyArray(fp, arr)
    return arr
```

**面试高频问题**：

| 问题 | 回答要点 |
|---|---|
| `radius=2` 是什么意思？ | Morgan 指纹的迭代半径（邻居层数），radius=2 对应 ECFP4（4 层连通性指纹），是业界标准默认值 |
| `nbits=2048` 怎么选？ | 指纹向量长度。2048 是最常用值，平衡区分度和稀疏性。更小（1024）区分度下降，更大（4096）存储翻倍 |
| 为什么转成 numpy 数组而不是 RDKit ExplicitBitVect？ | 后续 sklearn 模型训练只认 numpy array / scipy sparse matrix，直接转好省去中间转换 |

#### 块 3–5：主流程

```python
if __name__ == "__main__":
    print("== 1. 从 ChEMBL 拉取数据 ==")
    df = fetch_molecules(TARGET_COUNT)
    print(f"拉取完成: {len(df)} 条")

    print("== 2. RDKit 清洗（解析失败的剔除）==")
    df["mol"] = df["smiles"].apply(Chem.MolFromSmiles)    # 向量化 apply，比 for 循环快
    n_bad = df["mol"].isna().sum()
    df = df.dropna(subset=["mol"]).reset_index(drop=True)
    print(f"剔除无效 SMILES: {n_bad} 条, 剩余 {len(df)} 条")
    # ↑ 5% 清洗率正常；如果 >20% 说明 ChEMBL API 返回的数据有问题或网络包被截断

    print("== 3. 计算描述符 ==")
    df["mw"]  = df["mol"].apply(Descriptors.MolWt)
    df["logp"] = df["mol"].apply(Descriptors.MolLogP)
    df["hbd"] = df["mol"].apply(Descriptors.NumHDonors)
    df["hba"] = df["mol"].apply(Descriptors.NumHAcceptors)

    print("== 4. 计算 Morgan 指纹 ==")
    fp_rows = []
    for smi in tqdm(df["smiles"], desc="计算指纹"):       # tqdm 进度条给用户安全感
        fp_rows.append(morgan_fp(smi))
    fp_df = pd.DataFrame(fp_rows, columns=[f"fp_{i}" for i in range(2048)])

    print("== 5. 保存 CSV ==")
    out_main = df[["chembl_id", "smiles", "mw", "logp", "hbd", "hba"]]
    out_main.to_csv("chembl_dataset.csv", index=False)

    fp_df.insert(0, "chembl_id", df["chembl_id"].values)  # 指纹表首列加 chembl_id 方便 join
    fp_df.to_csv("chembl_fingerprints.csv", index=False)

    print(f"✅ 完成!")
    print(f"   chembl_dataset.csv    → {len(out_main)} 行 × {out_main.shape[1]} 列")
    print(f"   chembl_fingerprints.csv → {fp_df.shape[0]} 行 × {fp_df.shape[1]} 列")
```

**面试高频问题**：

| 问题 | 回答要点 |
|---|---|
| 为什么指纹不用 `df["smiles"].apply(morgan_fp)`？ | apply 返回的是 list of numpy array，pandas 会把它拆成 DataFrame，但每一行是 2048 列——内存开销大 + 不稳定。显式 for 循环 + list 累积再一次性 DataFrame 构造更可控 |
| 为什么要把 2048 列指纹存独立 CSV？ | 宽表拆分。2048 列 + 6 列描述符混在一起探索时 `df.head()` 完全无法阅读，分开存各自职责清晰。训练模型时按 chembl_id 做 inner join 即可 |
| `dropna(subset=["mol"])` 之后为什么要 `reset_index(drop=True)`？ | 删除行后 index 有洞（比如原来 0-10000，删 500 行后变成 0-9999 但中间跳过 500 个编号）。reset_index 让新 DataFrame index 重新从 0 开始，避免后续 df.loc 和 df.iloc 混乱 |

### 操作步骤

#### Step 1：先跑小样本验证（15 分钟）

**不要直接跑 10000 条！** 先改成 1000 条跑一遍全流程，确认：
- API 能拉回来数据
- RDKit 能清洗
- 指纹能算
- CSV 能存

```python
# 顶部改成
TARGET_COUNT = 1000
```

然后终端执行 `python build_dataset.py`，正常流程应该输出：
```
== 1. 从 ChEMBL 拉取数据 ==
已获取 1000 条...
拉取完成: 1000 条
== 2. RDKit 清洗（解析失败的剔除）==
剔除无效 SMILES: xx 条, 剩余 xxx 条
== 3. 计算描述符 ==
== 4. 计算 Morgan 指纹 ==
计算指纹: 100%|████████| xxx/xxx [xx:xx<xx:xx, xx.xxit/s]
== 5. 保存 CSV ==
✅ 完成!
   chembl_dataset.csv    → xxx 行 × 6 列
   chembl_fingerprints.csv → xxx 行 × 2049 列
```

#### Step 2：跑完整 10000 条（5–15 分钟）

```python
TARGET_COUNT = 10000   # 改回去
```

再执行 `python build_dataset.py`。可以去喝水了——指纹计算是 CPU 密集型，9500 条 × 2048 位预计 5–10 分钟。

#### Step 3：CSV 质量抽查（5 分钟）

```powershell
# 确认两张表行数一致（应该相同）
python -c "import pandas as pd; a=pd.read_csv('chembl_dataset.csv'); b=pd.read_csv('chembl_fingerprints.csv'); print(f'描述符表: {a.shape}'); print(f'指纹表: {b.shape}'); print(f'行数一致: {a.shape[0]==b.shape[0]}')"

# 抽查描述符范围（合理值）
python -c "import pandas as pd; df=pd.read_csv('chembl_dataset.csv'); print(df.describe().round(2))"
```

预期输出：
- 两张表行数一致（±清洗差，应该都在 9500 左右）
- `mw` mean ≈ 350，`logp` mean ≈ 2.5，都在合理小分子范围

### 额外练习

**练习 5.5**：在 `fetch_molecules` 里增加 **分子量过滤条件**——只拉取分子量 < 600 的分子。查 ChEMBL API 文档找到对应的 query parameter，加到 params 里。（提示：叫 `mw__lte`，用的是 Django ORM 风格的过滤）

**练习 5.6**（进阶）：给 `fetch_molecules` 加重试机制——HTTP 500/502/503/429 时最多重试 3 次，每次间隔递增（1s, 2s, 4s），其他错误直接抛出。用 `requests.adapters.HTTPAdapter` + `urllib3.util.retry.Retry` 实现，不要自己写 while 循环重试。

---

## 验收自查清单（15 分钟）

| # | 验收项 | 验证方式 | 通过标准 | 状态 |
|---|---|---|---|---|
| 1 | `build_dataset.py` 完整存在 | VS Code 文件树查看 | — | ☐ |
| 2 | 运行 `python build_dataset.py` 无报错 | 完整跑一遍 | 正常输出 5 个阶段 | ☐ |
| 3 | `chembl_dataset.csv` 行数 ≥ 9000 | `len(pd.read_csv(...))` | 清洗后 9000–10000 | ☐ |
| 4 | `chembl_fingerprints.csv` 行数和表 1 一致 | 同上 | 完全相同 | ☐ |
| 5 | `chembl_fingerprints.csv` 列数 = 2049 | `fp_df.shape[1]` | 1 chembl_id + 2048 fp 列 | ☐ |
| 6 | 指纹置 1 位数量合理（50–200 区间） | `fp_df.filter(like='fp_').sum(axis=1).describe()` mean/median 在区间 | mean 在 80–150 之间 | ☐ |
| 7 | `chembl_dataset.csv` 描述符范围合理 | `df.describe()` | mw mean ≈ 350, logp mean ≈ 2.5 | ☐ |
| 8 | CSV 中 smiles 列无空值 | `df['smiles'].isna().sum()` | 0 | ☐ |
| 9 | ChEMBL 去重有效（canonical SMILES 唯一） | `df['smiles'].nunique() == len(df)` | True | ☐ |
| 10 | 你能手写回答 3 道口述题 | 见下 | 流畅回答 | ☐ |

### 口述面试题（验收必问，提前准备）

1. **"我拉的是 10000 条，但清洗后只剩 9500 条，正常吗？为什么会坏？"**
   > 答：正常，5% 清洗率符合工业预期。原因：ChEMBL 部分分子只有生物活性数据没有 2D 结构、或 SMILES 被人为污染/截断、或包含 RDKit 不支持的原子类型。解决方法：在 `fetch_molecules` 阶段就过滤掉无 `molecule_structures` 的条目，在 RDKit 阶段再 `dropna` 二次保险。

2. **"`requests.get` 和 `requests.Session().get` 有什么区别？什么时候应该用哪个？"**
   > 答：Session 对象在多请求场景复用 TCP/TLS 连接，减少握手开销（30–50% 提速）。批量拉取 > 10 页 ChEMBL 数据时应该用 Session。单次请求或 < 3 次请求普通 `requests.get` 就够。

3. **"如果 ChEMBL API 突然返回 429（Too Many Requests），你脚本会怎么表现？怎么改才稳？"**
   > 答：当前脚本会在 `resp.raise_for_status()` 处抛异常崩溃。改进方向：① 用 `Retry` + `HTTPAdapter` 配置自动重试；② 捕获 429 后读取 `Retry-After` header 等待；③ 调大 `time.sleep` 间隔；④ 记录已拉取到第几页，断点续拉。

---

## 常见坑与应急预案

| 坑 | 症状 | 解决 |
|---|---|---|
| **网络超时** | `requests.exceptions.ConnectionError` 或 `ReadTimeout` | 临时把 `timeout=60` 改成 `timeout=120`；或先改 `TARGET_COUNT=1000` 跑通流程 |
| **ChEMBL 限流 429** | `resp.raise_for_status()` 抛 429 | 等 60 秒重跑，把 `time.sleep` 改成 0.5；如果还不行加 Retry adapter |
| **CSV 太大 GitHub 不让推** | 尝试 commit 时报 100MB limit | `.gitignore` 加 `*.csv`（下午知识点 8 会详细讲） |
| **`numpy` 在 morgan_fp 里报 NameError** | `arr = np.zeros(...)` 处 `NameError: name 'np' is not defined` | 你忘了在函数里用 `import numpy as np`。把 import 移到文件顶部 |
| **指纹计算极慢** | 进度条卡了 10 分钟以上不动 | 9500 条 × 2048 位正常 5–15 分钟，耐心等。如果 > 20 分钟：① 检查 CPU 占用率（是否 100%）；② 临时把 radius 改成 1 对比速度；③ 考虑改用 `AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=nbits)` 加 `useChirality=True` 反而可能更快（减少碰撞）——但这个不影响正确性 |
| **`page_meta` KeyError** | 第二页开始报 `data["page_meta"]` 不存在 | 第一页返回正常但 `next` URL 被你手动改坏了——检查 `params = None` 这行有没有写。或者直接用 session 不用手动 params |

---

## 时间分配汇总

| 阶段 | 内容 | 时长 |
|---|---|---|
| 准备 | 环境检查 + 网络验证 | 5 min |
| 知识点 5-1 | ChEMBL 原理 + REST API 机制 + w2_chembl_api.py + 练习 5.1–5.3 | 60 min |
| 知识点 5-2 | requests Session + pandas 性能 + 练习 5.4 | 30 min |
| 休息 | 站起来喝水走动 | 10 min |
| 知识点 5-3 | build_dataset.py 分块手打 + 小样本验证 + 完整运行 + CSV 抽查 + 练习 5.5–5.6 | 180 min |
| 验收 | 10 项自查 + 口述题准备 | 15 min |
| **合计** | | **≈ 5 h** |

---

**学完本指南后，你应该能独立回答"AI 制药里怎么从公开数据库拉到干净的带指纹的分子数据集"这个问题，并且手上有一份可运行的 `build_dataset.py` 和两张 CSV 产物。周末下午接着做数据探索 + Git 推送就能完成 W2 全部验收。**
