# 当前状态（STATUS）

> 唯一进度真相源。每天结束前更新，每次新对话第一件事是读它。
> 更新规则：只写事实，不写计划；计划去 `PLAN/weekN.md` 看。

- 更新时间：2026-12-27
- 当前周次：W6 已完成
- 本周成果：调参与"天花板"判定完成。三族模型 Ridge 0.7937 → RF 0.6601 → HistGB 0.6356（嵌套 CV，调参偏差 −0.0000）；学习曲线末段仍降 0.0269，**确认瓶颈在数据量而非模型**；test 集全周未使用
- 当前卡点：无
- **职业目标（2026-12-14 修订）**：入口岗为「数据分析师 / 医药数据分析」（本科可投），三年后转向「计算化学平台工程师」。首选上海，苏州次之。薪资校准：本科 8~13K，硕士 985 约 15K×12（牛客实测），三年后靠跳槽一次达成扣租过万。依据见 `PLAN/jd_analysis.md`
- **跨会话恢复**：新对话先读 `STATUS.md` → `PLAN/roadmap.md` → `notes/week5.md` → `notes/midterm_review.md`

## 已完成

- W1：环境与工具链（conda `aidd`、RDKit、Git/GitHub、分子可视化）✅
- W2：分子表示与数据集（SMILES/手性、Lipinski 描述符、子结构匹配、Morgan 指纹、ChEMBL API、数据体检）✅
- W2 附录 A：`notes/week2_functions.md` 函数速查与深度复习手册 ✅
- W3 Day 1：模块化与 import 机制（3 项验收通过；踩坑：无 `__init__.py` 时命名空间包可导入但无属性，报 `AttributeError: __version__`）✅
- W3 Day 2：化学数据标准化（Cleanup → 去盐 → 去电荷 → canonical；9 条基础用例 + 5 条补充用例全部符合期望；无效输入 1/9；练习 3 相似度 0.96 → 1.0）✅
- W3 Day 3：NumPy dtype、内存与向量化（3.1–3.5 完成；元数据 2.08 → 1.88 MB；指纹矩阵转 int8；踩坑：int8 累加溢出会静默算错）✅
- W3 Day 4：`aidd` 包 + `pipeline.py` CLI（500 条跑通，无无效无重复；产物 `data/clean.csv` 与 `data/quality_report.csv` 8 项指标；踩坑：`pipeline.py` 误建在包内导致 `ModuleNotFoundError`，应放项目根目录）✅
- W3 Day 5：pytest 7 用例全绿（chem 4 + data_utils 3）、`pytest.ini`（pythonpath）、`requirements.txt` 版本锁定、README 增补 W3 段、`.gitignore` 排除产物；收尾简化 `pipeline.py` 无效判断 ✅
- W3 总结：`notes/week3.md`（完成度对照、产出清单、踩坑清单、3 个口述题答案；时间投入待填）✅
- W3 资料：`docs/week3_handbook.md`（五天详细讲解）与 `PLAN/week3.md`（整体框架 + 分步计划）已就绪 ✅

- W4 Day 1：ESOL 数据获取与准备（1128 → 1117，train 893 / test 224；y 均值 -3.05、std 2.10；依赖 sklearn/matplotlib/joblib 已装）✅
- W4 Day 2：指纹特征 + 随机森林基线（X=(893,2048) int8 1.83 MB；fit/predict 跑通，前 5 条预测误差 0.1~1.3）✅
- W4 Day 3：评估指标（训练 RMSE 0.5132 / R² 0.9404；测试 RMSE 1.0829 / MAE 0.8038 / R² 0.7231，达标 <1.5；散点图 `data/pred_vs_true.png`）✅
- W4 Day 4：工程化（`aidd/features.py` + `aidd/model.py` + `train.py` CLI；产物 `models/rf.joblib` 1.73 MB、`data/metrics.csv`；超参对比 50/100/300，测试 RMSE 1.09/1.08/1.09，差异在噪声内）✅
- W4 Day 5：测试与交付（新增 `test_features.py` 8 用例 + `test_model.py` 3 用例，全量 18 passed；测试抓出空 SMILES 返回全 0 指纹的真 bug 并修复；README 补 W4 章节；`notes/week4.md` 完成复盘）✅

- W5 Day 1：描述符特征（`aidd/descriptors.py`，12 个 RDKit 描述符；`build_descriptors(esol_train)` → `(893, 12) float64`，`np.isfinite` 全 True；`BalabanJ` 可能出 nan，用 `np.nan_to_num` 清洗）✅
- W5 Day 2：三方案 × 两预处理的 test 集初探（A 指纹 2048 / B 描述符 12 / C 拼接 2060；发现对稀疏 0/1 指纹缩放显著变差；此步误用 test 挑缩放，Day 3 已纠正）✅
- W5 Day 3：5 折交叉验证复核（训练集内 `KFold(5, shuffle, 42)`：A raw 1.2622、B raw 0.9671、C raw 0.8441、C scaled 1.1897；配对 t 检验 B−C t=3.64、A−B t=5.70；建立"不用 ± 重叠判断"的规矩）✅
- W5 Day 4a：特征选择实验（`VarianceThreshold(0)` 删 264 位恒定指纹，分数 0.7937 完全不变；`SelectFromModel` Top-256 反而恶化到 0.8512；CV 外选特征使分数虚高 0.029）✅
- W5 Day 4b：工程化（`build_matrix(df, features)` 三方案统一入口 + `--features {fp,desc,both}`；输出按方案命名；`--features fp` 复现 W4 的 1.0829/0.8038/0.7231 证明重构行为保持）✅
- W5 Day 5：汇总交付（`data/feature_comparison.csv` 6 行、`feature_comparison.png`；5 组配对 t 检验全部 p<0.01；`notes/week5.md` + `notes/week5_functions.md`；README/STATUS 更新）✅

- W6 Day 1：`GridSearchCV` 单参数（5 alphas × 5 折）复现 `alpha=10` / 0.7937，与手工 `cross_validate` 逐位一致；确认 `best_score_` 为负、pipeline 参数须写 `ridge__alpha` ✅
- W6 Day 2：二维网格（`standardscaler: [StandardScaler(), "passthrough"]`）10 组 3.4s；RF 随机搜索 10 组 25.1s（7 倍成本），最优 0.6601；`time.perf_counter` 计时与成本对照 ✅
- W6 Day 3：树模型专项，RF 扩网格后最优仍为 `max_depth=20`（Day 2 的边界判断被推翻）；HistGB 0.6419 最优；踩坑：`best_params_` 不含构造时固定的 `max_features`，手工重建使 RF 变 0.6952 且让 RF−Ridge 从显著翻成不显著，已改用 `best_estimator_` ✅
- W6 Day 4：扩参 9 组仅降至 0.6356（收益 0.006）；嵌套 CV（5 外折 × 4 内折）0.6356 ± 0.0224、偏差 −0.0000；学习曲线 5 点末段仍降 0.0269，判定数据量不足；产物 `data/learning_curve.png` ✅
- W6 Day 5：汇总交付（`notes/week6.md` + `notes/week6_functions.md`、README/STATUS 更新）✅

## 未完成

- W2 总结正文：完成度对照表、时间投入、产出清单、踩坑清单（数据已具备，待填表）
- W5 待自答：Day 5 的 4 道自测题（CV vs test 冲突、t 符号、多重比较、嵌套 CV）尚未写下答案
- W5 已知局限：`alpha=10` 的选择与评估共用同一套折，已用嵌套 CV 实测偏差为 0（5 折均选中 alpha=10），但 W6 扫多维超参时须改用嵌套 CV

## 下一步

1. 进入 W7：SQL / PostgreSQL + Excel/BI（见 `PLAN/roadmap.md`）。W6 结论提示：若能获取更多溶解度数据，**加数据的收益大于继续调参**
2. W7 起转入「分析 + 工程」主线（见 `PLAN/roadmap.md` 修订版）：SQL + Excel/BI → Linux/Docker → Web 框架（了解级）→ 分子性质分析报告 + demo → 管道/CI
3. 待补：W2 总结正文
4. 可选优化：调整 `fpSize`（当前 2048 有 264 位从未命中）；针对极端溶解度收缩问题尝试梯度提升

## 计划修订记录

- 2026-12-12：确定目标岗位为「计算化学平台工程师」，W7–W16 由「GNN + 综合项目 + 求职」改为「SQL/Docker/API/管道/CI 工程主线 + 化学信息学纵深 + 一周 GNN 概览」；GNN 由三周压缩为一周，SQL 与 Docker 提前至 W7–W8
- 2026-12-14：完成 92 条真实 JD 调研（`PLAN/jd_analysis.md`），修正目标为「入口岗：数据分析师/医药数据分析 → 三年后：计算化学平台」；本科可投化学信息学核心岗 <5%；Django/FastAPI 降为了解级，新增 Excel/BI；薪资预期校准为本科 8~13K（牛客实测硕士 985 为 15K×12）

## 待填数据（W2 总结用）

| 项 | 值 |
|---|---|
| `chembl_dataset.csv` 行数 | ⟨待填⟩ |
| `chembl_fingerprints.csv` 形状 | ⟨待填⟩ |
| W2 实际投入小时数 | ⟨待填⟩ |
| W2 踩坑条数 | ⟨待填⟩ |
