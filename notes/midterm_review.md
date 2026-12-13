# 中途总结（W1–W5 完成 · W6 起转向工程核心）

> 生成时间：2026-12-13
> 用途：跨会话恢复上下文。**新对话开始时，按第十一节顺序读 4 个文件即可接上。**

---

## 一、项目定位

| 项 | 内容 |
|---|---|
| 仓库 | `E:\aidd-learning`（GitHub: `HYX3200/aidd-learning`） |
| 性质 | 16 周 AIDD 自学路线 + 一个可复现的分子溶解度预测基线 |
| 学习者 | 化工制药背景本科生，大三上，**目标就业**（非保研/考研） |
| 当前进度 | W1–W5 完成并已推送；W6 计划已写，未开始 |

### 职业目标（2026-12 确定，优先级最高）

**计算化学平台工程师 / Cheminformatics Engineer（工程核心岗）**

| 城市 | 匹配度 | 三年后税前目标 | 理由 |
|---|---|---|---|
| 上海 | ★★★ 首选 | ≥18k | 三岗均达标，岗位密度最高 |
| 苏州 | ★★ 次选 | ≥16k | 性价比高，但外企岗偏生产/质量 |
| 武汉 | ⚠️ 保底 | ≥15k | 房租最低但薪资低，达标线反而高 |

- **达标口径**：`税前 − 五险一金个税 − 房租 > 10k`（严格口径），或含公积金提取（宽松口径，门槛降 3~4k）
- **决定性变量**：校招起点。进 AI 制药/平台类岗，三年后可达标；进内资 CRO 或数据运营，达不到。

### 明确不做

1. 不追研究核心（发论文、发明新算法）——需读研
2. 不追 GNN 刷 SOTA——压缩为一周概览
3. 不为简历堆技术栈——每个技术必须对应 JD 的一条要求

---

## 二、W1–W5 成果

| 周 | 主题 | 关键产出 | 关键数字 |
|---|---|---|---|
| W1 | 环境与工具链 | conda `aidd` 环境、RDKit、Git、分子可视化 | Python 3.10.22 / RDKit 2026.03.6 |
| W2 | 分子表示与数据集 | `build_dataset.py`、ChEMBL 拉取、Lipinski、指纹 | 两个 CSV + 分子图 |
| W3 | 数据工程 | `aidd` 包（chem/data_utils/features/model）、`pipeline.py`、单测 | 1128 → 去重 1117 |
| W4 | sklearn 基线 | `train.py`、随机森林、指标、散点图 | test RMSE **1.0829** / MAE 0.8038 / R² 0.7231 |
| W5 | 特征工程 | `descriptors.py`、`build_matrix`、`--features`、CV 对比、配对检验 | 最优 CV **0.7937**；test **0.7509** |

- 数据集划分：1117 → train 893 / test 224（`test_size=0.2, random_state=42`）
- 指纹配置：`radius=2, fpSize=2048, dtype=int8`，其中 **264 位恒定**（两条独立路径验证一致）
- 测试：**18 passed**

---

## 三、十个关键结论

1. **12 个描述符打平 2048 位指纹**：CV 0.9668 vs 1.2206（Ridge）/ 1.0829（RF+fp）
2. **对稀疏二值指纹做 StandardScaler 有害**：A 1.2206 → 1.6360；C 0.7937 → 1.0489
3. **对 12 维连续描述符缩放几乎无影响**：0.9664 vs 0.9668（≈OLS 的缩放不变性）
4. **特征选择是负收益**：全量 0.7937 → Top-256 0.8512（差 0.0575）
5. **特征选择泄漏实测虚高 0.0291**：正确选 0.8512 vs 泄漏选 0.8221
6. **删 264 个恒定位分数完全不变**（0.7937 → 0.7937），价值在维度 -13%，非精度
7. **最优配置**：`C_both`（指纹+描述符，共 2060 维）+ **不缩放** + `Ridge(alpha=10)`
8. **alpha 曲线是 U 形**：alpha=0.01 过拟合（train 0.085 / val 1.251）；alpha=10000 欠拟合（1.160 / 1.177）；最优 alpha=10
9. **配对 t 检验必要**：B vs C，`t=3.6393, p=0.0220, 95%CI [0.0292, 0.2169]`；5 折全部同号；Bonferroni 阈值 0.01 下 5 组全通过（最大 p=0.0032）
10. **嵌套 CV 实测偏差 0.0**：5 折都独立选中 alpha=10，说明本次选择稳定；但这是运气，不是方法论正确

---

## 四、方法论清单（本项目最值钱的部分）

| 原则 | 违反的后果 | 本项目证据 |
|---|---|---|
| CV 只在训练集，test 只报一次 | test 失去意义 | W5 已用 test 看过 fp/desc/both 三次，后续不得再用 test 调参 |
| 有状态变换（Scaler/方差过滤/特征选择）必须进 pipeline | 分数虚高 | 实测 +0.029 |
| 方案对比必须同折、同模型，只改一个变量 | 结论不可比 | 3 特征 × 2 预处理矩阵 |
| 比较方案用配对 t 检验，不看误差棒重叠 | 共同折噪声被当成差异 | t=3.64 vs 若当独立样本仅 2.66 |
| 多方案比较需多重比较校正 | 误报率 22.6%（5 组） | Bonferroni 0.01 |
| 统计显著 ≠ 实际重要 | 把噪声当成果 | 效应量 0.123 个 logS 单位才是可解释的 |
| 特征重要性 ≠ 因果 | 误导分子设计 | MDI 偏爱连续特征，Top-256 反而更差 |
| 报告必须写"局限" | 结论被过度解读 | 2D 结构看不到晶型/盐型/粒径 |

---

## 五、踩坑清单

**工程类**
- `Chem.MolFromSmiles("")` 返回 **0 原子 Mol 而非 None** → 必须同时判 `GetNumAtoms() == 0`
- `DataStructs.ConvertToNumpyArray(fp, arr)` **返回 None**，不要赋值
- pipeline/CLI 脚本必须在项目根，放 `aidd/` 里会导致 `import aidd` 失败
- `np.array_equal` 比浮点会失败（`n_jobs=-1` 并行求和有 1e-15 差异）→ 用 `np.allclose`
- sklearn 1.7 移除 `mean_squared_error(squared=False)` → 用 `root_mean_squared_error`
- `build_matrix` 里不能放 `VarianceThreshold`（有状态变换 → 泄漏）

**统计类**
- 指标函数参数恒为 `(y_true, y_pred)`，传反不报错但无意义
- `cross_validate` 的 `test_score` 是**负数**（`neg_` 前缀），忘取负会打印负 RMSE
- 不传 `scoring` 时回归默认用 **R²**，不是误差
- `cv=5` 传整数是**不打乱**的顺序切分
- `out.std()` 默认 ddof=0（0.051）；t 检验内部用 ddof=1（0.057）

**化学类**
- SMILES 列不能设 category dtype（近乎唯一，反而更占内存）
- ESOL 的 y 均值 -3.05、标准差 2.10；RMSE 0.79 ≈ 溶解度 6 倍偏差
- 实验噪声约 0.3~0.5 log 单位 → 模型已接近数据噪声下限

**环境类**
- 报 `OpenBLAS error: Memory allocation ... giving up` 且**无 traceback** = 内存不足，不是代码错
- 根因：线程池大小 = 逻辑核数（16），每线程独立分配缓冲；与数据量无关
- 已修复：`conda env config vars set OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 -n aidd`
- 判据：有 traceback = 代码问题；无 traceback + `OpenBLAS` = 环境问题

---

## 六、代码架构现状

```
aidd/
  __init__.py     版本号
  chem.py         standardize / is_valid（标准化顺序：Cleanup → 去盐 → 去电荷 → canonical）
  data_utils.py   load_csv / save_csv / clean_smiles / dedup / quality_report
  descriptors.py  DESCRIPTOR_FUNCS（12 个）+ descriptors_for_smiles + build_descriptors
  features.py     smiles_to_fp / build_features / build_matrix(SCHEME_CHOICES=fp|desc|both)
  model.py        train_model / evaluate / save_model / load_model

根目录脚本
  pipeline.py     W3 清洗 CLI
  train.py        W4/W5 训练 CLI：--features {fp,desc,both} --model --metrics --n-estimators
  build_dataset.py W2 ChEMBL 拉取
  w5_day2~5.py    周内实验脚本（非稳定接口，仅作实验证据保留）

数据/产物
  data/esol_{raw,clean,train,test}.csv；data/feature_comparison.csv/.png；data/metrics*.csv
  models/rf_{fp,desc,both}.joblib（gitignored）
```

---

## 七、文档体系

| 文件 | 作用 | 更新时机 |
|---|---|---|
| `README.md` | 对外说明：安装、用法、各周成果 | 每周 |
| `STATUS.md` | 对内进度：当前周次、卡点、下一步 | 每周 |
| `PLAN/roadmap.md` | 16 周总纲 + 职业目标 + 能力缺口 | 方向变更时 |
| `PLAN/weekN.md` | 当周 5 天细化计划 | 周前 |
| `notes/weekN.md` | 复盘：结论、踩坑、自测题索引 | 周末 |
| `notes/weekN_functions.md` | 函数手册：地图/速查/深复/易混/自测/验收 | 周末 |
| `notes/midterm_review.md` | 本文件，跨会话恢复 | 阶段性 |

---

## 八、修订后的路线（W6–W16）

| 周 | 主题 | 验收物 |
|---|---|---|
| W6 | 调参 + 天花板判定 | 三条独立证据判定 0.79 是否天花板（方法论凭证） |
| W7 | SQL / PostgreSQL | ESOL 入库 + ER 图 + 查询脚本 |
| W8 | Linux / Docker | `docker run` 一条命令完成训练 |
| W9 | FastAPI | 描述符/指纹 API，`/docs` 可交互 |
| W10 | 项目 A：分子特征服务 v1 | 可部署，README 一条命令启动 |
| W11 | 数据管道与调度 | 增量更新 DAG + 幂等测试 |
| W12 | 测试 / CI / 部署 | CI 全绿 + 覆盖率 + 部署说明 |
| W13 | 化学信息学进阶 | 坑位清单 + 10 个边界用例 |
| W14 | 服务 v2：相似性检索 | Top-10 相似分子 + P95 延迟 |
| W15 | GNN 概览（1 周） | 跑通 + "为何不优先用"说明 |
| W16 | 求职收尾 | 简历 + 3 个 STAR + 投递表 |

**顺序不可打乱**：SQL 与 Docker 是所有工程岗面试硬门槛，必须早于任何模型工作。

---

## 九、欠账与风险

| 项 | 状态 | 影响 |
|---|---|---|
| W2 总结正文 | 空 | 文档完整性 |
| SQL / Docker / API | 全无 | **3 月投暑期实习前必须补齐**，否则简历关过不了 |
| test 集已被多次查看 | fp/desc/both 各一次 | 后续不得再用 test 做任何决策 |
| GNN 压缩到 1 周 | 计划调整 | 面试若深问会答不深，需接受 |
| 薪资/城市数据 | 区间估计 | 必须用牛客、offershow、看准网实际 offer 校准 |
| 根目录杂物 | `w4_day3.1.py`、`review_test.py`、`run.log`、`aspirin.png`、`chembl_*.csv` 等 | 建议 W6 顺带整理或加入 .gitignore |
| 远程 URL 大小写 | origin 为 `HYX3200`，实际 `hyx3200` | 每次 push 有 "repository moved" 提示，可改可不改 |

---

## 十、工作方式约定

1. **代码用户自己敲**：AI 只给骨架 + ≤3 个 TODO，不代写完整实现（用户明确说"直接完成"时例外）
2. **一次一个任务**，完成即报告
3. **验收必须贴真实终端输出**，不接受"应该没问题"
4. **每周产出**：可运行代码 + `notes/weekN.md` + `notes/weekN_functions.md` + 自测题（3~5 道）
5. **自测题只考"影响结果可信度"的判断题**，不考默写 API；先让用户作答再给答案
6. **新函数讲解格式**：signature → 参数 → 示例 → 坑
7. **不擅自 commit / push**，需用户明确指令
8. **保持 `python -m pytest -q` 全绿**
9. **文件保存要验证**：多次出现用户改了但未保存，检查 `LastWriteTime` 和磁盘内容再确认

---

## 十一、冷启动指引（新对话按此顺序）

1. 读 `STATUS.md` —— 知道现在第几周、卡点、下一步
2. 读 `PLAN/roadmap.md` —— 知道职业目标和 W6–W16 路线
3. 读 `notes/week5.md` + `notes/week5_functions.md` —— 知道 W5 的具体结论与函数细节
4. 读本文件 —— 补齐前五周的结论、踩坑、约定

**一句话交接**：
> W1–W5 已完成并推送，最优方案是 C_both + 不缩放 + Ridge(alpha=10)，CV 0.7937 / test 0.7509。职业目标已定为计算化学平台工程师，W7 起转工程主线（SQL/Docker/API）。下一步：W6 Day1，或直接进 W7。
