---

## 2026-06-05 补充：问题一最终主评分与问题三继承模型

本轮新增 `S_p1_final` 作为附件 1 问题一最终主评分。它不是直接使用偏宽的 `raw_score`，也不是直接使用偏严的 `corrected_score`，而是在 `raw_score` 基础上加入温和有效性门控：

```text
S_p1_final = clip(S_raw * (0.82 + 0.18G_valid) - P_p1, 0, 100)
```

新增关键输出：

- `outputs/tables/problem1_final_scores.csv`
- `outputs/tables/attachment1_problem1_final_grades.csv`
- `outputs/tables/problem1_grade_methods_comparison.csv`
- `outputs/tables/problem1_grade_transition.csv`
- `outputs/tables/attachment1_problem1_semantic_final_grades.csv`
- `outputs/tables/problem1_semantic_calibration_candidates.csv`
- `outputs/tables/problem1_semantic_grade_centers.csv`
- `outputs/tables/problem2_key_feature_weights.csv`
- `outputs/tables/attachment3_gap_matrix.csv`
- `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`
- `reports/PROBLEM1_FINAL_SCORING_MODEL.md`
- `reports/PROBLEM1_DISTRIBUTION_AUDIT.md`
- `reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md`
- `reports/ATTACHMENT3_Q1_Q2_BASED_REVISION.md`
- `reports/FINAL_PROBLEM1_AUDIT.md`
- `reports/FINAL_Q1_Q2_Q3_LINKAGE_AUDIT.md`

新增流程脚本：

```powershell
python scripts\30_problem1_final_score.py
python scripts\31_audit_problem1_distribution.py
python scripts\32_generate_problem1_final_figures.py
python scripts\29_problem3_linkage_q1_q2.py
python scripts\35_problem1_semantic_grade_calibration.py
python scripts\36_audit_semantic_grade_calibration.py
python scripts\37_generate_semantic_grade_figures.py
python scripts\33_final_problem1_audit.py
python scripts\34_final_q1_q2_q3_linkage_audit.py
```

附件 1 `S_p1_final` 语义校准前的 KMeans 聚类对照分布为：优秀 7 篇、良好 11 篇、中等 9 篇、及格 1 篇、不及格 2 篇。问题三已改为基于问题一短板诊断和问题二关键特征权重的附件 3 论文优化模型。

进一步评估后，发现 KMeans 的“优秀”簇只表示样本内相对最高层，不能直接等同于绝对语义上的优秀。项目新增等级语义校准层，保留 `S_p1_final` 分数和排序，仅校准最终等级解释。当前附件 1 语义校准最终分布为：优秀 3 篇、良好 6 篇、中等 9 篇、及格 8 篇、不及格 4 篇；`semantic_final_score` 与 `S_p1_final` 完全一致，Spearman 相关为 1.0000。

# 数学建模论文智能评估系统与多智能体优化方法

本工程面向 2026 年中青杯 A 题，按题面三问组织：

1. 附件 1：30 篇论文质量特征分析、指标体系构建、自动评分与五级分级。
2. 附件 2：10 篇同赛题论文的文本特征-质量关联、质量调整因子、预测模型和小样本稳定性。
3. 附件 3：3 篇中等质量论文的 AI 痕迹评估、逻辑断层识别、逐篇优化方案和优化后得分预测。

## 一键运行

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
```

## 重要输出

- `outputs/tables/features.csv`
- `outputs/tables/attachment1_quality_grades.csv`
- `outputs/tables/attachment1_corrected_quality_grades.csv`
- `outputs/tables/attachment2_feature_quality_relation.csv`
- `outputs/tables/attachment2_prediction_stability.csv`
- `outputs/tables/agent_scores.csv`
- `outputs/tables/optimized_weights.csv`
- `outputs/tables/attachment3_revision_plan.csv`
- `outputs/tables/attachment3_corrected_revision_plan.csv`
- `outputs/tables/validity_features.csv`
- `outputs/tables/corrected_scores.csv`
- `outputs/tables/attachment1_problem1_semantic_final_grades.csv`
- `outputs/tables/problem1_semantic_calibration_candidates.csv`
- `outputs/tables/problem1_semantic_grade_centers.csv`
- `reports/SCORING_FAILURE_AUDIT.md`
- `reports/CORRECTED_SCORING_MODEL.md`
- `reports/FINAL_CORRECTED_MODEL_AUDIT.md`
- `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`
- `reports/FINAL_SEMANTIC_GRADE_AUDIT.md`
- `reports/PAPER_DRAFT.md`
- `reports/PAPER_DRAFT_CORRECTED_MODEL.md`
- `paper/main.md`
- `paper/main_corrected_model.md`
- `paper/main_corrected_model.docx`
- `paper/main.docx`
- `paper/main.tex`
- `paper/main_with_figures.docx`
- `paper/main_with_figures.pdf`
- `paper/main_with_excel_tables.docx`
- `paper/main_with_excel_tables.pdf`
- `paper/tables/main_corrected_model_tables.xlsx`
- `submission/A题支撑材料_zhongqingA.zip`
- `submission/SUBMISSION_MANIFEST.md`
- `reports/FINAL_QUALITY_AUDIT.md`
- `reports/TEAM_RENAME_GUIDE.md`
- `reports/WORD_FORMAT_AUDIT.md`

## 本文核心模型

- `M3-PaperJudge`：多维数学建模论文多智能体评估框架。
- `QAF`：质量调整因子。
- `LCRI`：逻辑断裂指数。
- `AIRisk`：AI 生成痕迹风险分。
- `AgentOpt`：网格搜索、遗传算法、模拟退火三算法权重优化。
- `CorrectedScore`：证据链完整性、公式图表有效性、结论可追溯性和反堆砌门控驱动的修正评分模型。
- `SemanticGradeCalibrator`：问题一等级语义校准层，解决 KMeans 相对簇名与绝对等级语义不一致的问题。

## 修正评分模型

旧 `rule_scores.csv` 和 `agent_scores.csv` 保留为 baseline。当前论文主模型推荐使用 corrected scoring chain：

```powershell
python scripts\23_audit_scoring_failure.py
python scripts\24_build_validity_features.py
python scripts\25_corrected_score.py
python scripts\26_generate_corrected_figures.py
python scripts\27_generate_corrected_modeling_paper.py
python scripts\28_final_corrected_audit.py
```

该链路解决了附件 3 `3-3.pdf` 被原始规则模型评为 89.94 分、优秀等级的问题。修正模型保留原始误判记录，并将 `3-3.pdf` 修正为 74.43 分、中等等级，用于说明数量型指标不能直接代表论文质量。

## 可复现性

所有脚本统一使用随机种子 `20260604`。无真实专家分数时，机器学习模型使用规则评分或多智能体融合分作为弱标签，报告中不把弱标签当作真实评审结果。
