---

## 2026-06-05 新增可复现链路

问题一最终主评分与问题三继承模型可单独复现：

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

新增输出：

- `outputs/tables/problem1_final_scores.csv`
- `outputs/tables/attachment1_problem1_final_grades.csv`
- `outputs/tables/problem1_grade_methods_comparison.csv`
- `outputs/tables/attachment1_problem1_semantic_final_grades.csv`
- `outputs/tables/problem1_semantic_calibration_candidates.csv`
- `outputs/tables/problem1_semantic_grade_centers.csv`
- `outputs/tables/problem2_key_feature_weights.csv`
- `outputs/tables/attachment3_gap_matrix.csv`
- `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`
- `outputs/figures/problem1_raw_corrected_final_scores.png`
- `outputs/figures/problem1_grade_distribution_comparison.png`
- `outputs/figures/problem1_cluster_grade_distribution.png`
- `outputs/figures/problem1_score_rank_comparison.png`
- `outputs/figures/problem1_semantic_grade_distribution.png`
- `outputs/figures/problem1_semantic_score_comparison.png`
- `outputs/figures/problem1_grade_centers_comparison.png`
- `outputs/figures/problem1_calibration_method_comparison.png`

说明：`problem2_key_feature_weights.csv` 来自弱监督质量分相关性，不代表专家评分因果结论；`AIRisk` 仅为表达风险提示，不作为违规判定；附件 3 的中等质量先验仅用于校准和展示，不作为训练标签。

等级语义校准说明：`cluster_grade` 保留为样本内相对分层，不直接作为绝对语义等级；最终推荐使用 `semantic_final_grade`。语义校准不改变 `S_p1_final` 分数和排序，只修正 KMeans 最高簇语义偏宽的问题。

# 可复现性说明

- 随机种子：20260604。
- 数据来源：`D:\zhongqingA\source_unpack\A题：数学建模论文智能评估系统与多智能体优化方法`。
- 一键命令：`python scripts\09_run_all.py`。
- 修正评分链：
  - `python scripts\23_audit_scoring_failure.py`
  - `python scripts\24_build_validity_features.py`
  - `python scripts\25_corrected_score.py`
  - `python scripts\26_generate_corrected_figures.py`
  - `python scripts\27_generate_corrected_modeling_paper.py`
  - `python scripts\28_final_corrected_audit.py`
- 弱监督说明：题面未提供真实专家评分，ML 模型使用规则评分作为弱标签。
- baseline 说明：`rule_scores.csv` 和 `agent_scores.csv` 保留为旧模型结果，用于说明数量型评分的局限。
- corrected model 说明：最终推荐参考 `corrected_scores.csv`、`attachment1_corrected_quality_grades.csv` 和 `attachment3_corrected_revision_plan.csv`。
- OCR 说明：`附件1\25.pdf` 和 `附件2\2-8.pdf` 被标记为 OCR 候选。
- Word 输出：`paper/main.docx`、`paper/main.md`、`paper/main.tex` 均已生成。
- 最终装配输出：`paper/main_with_figures.docx` 和 `paper/main_with_figures.pdf`。
- 提交材料输出：`submission/`。
- 最终质量审计：`reports/FINAL_QUALITY_AUDIT.md`。
- 队伍编号命名指南：`reports/TEAM_RENAME_GUIDE.md`。
