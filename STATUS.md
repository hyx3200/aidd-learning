# 当前状态（STATUS）

> 唯一进度真相源。每天结束前更新，每次新对话第一件事是读它。
> 更新规则：只写事实，不写计划；计划去 `PLAN/weekN.md` 看。

- 更新时间：2026-12-04
- 当前周次：W4 已完成
- 本周成果：ESOL 随机森林基线可用（测试 RMSE 1.0829、R² 0.7231），工程化与测试齐备（18 passed）
- 当前卡点：无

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

## 未完成

- W2 总结正文：完成度对照表、时间投入、产出清单、踩坑清单（数据已具备，待填表）

## 下一步

1. W5 计划待制定：交叉验证、更多特征/模型（建议方向：`max_depth` / `min_samples_leaf`、KFold、描述符 + 指纹拼接）
2. 可选优化：针对极端溶解度收缩问题，尝试 `ExtraTrees`、梯度提升或对数变换后的目标加权
3. Day 3 思考题待自己回答：极端值的误判方向哪个代价更大

## 待填数据（W2 总结用）

| 项 | 值 |
|---|---|
| `chembl_dataset.csv` 行数 | ⟨待填⟩ |
| `chembl_fingerprints.csv` 形状 | ⟨待填⟩ |
| W2 实际投入小时数 | ⟨待填⟩ |
| W2 踩坑条数 | ⟨待填⟩ |
