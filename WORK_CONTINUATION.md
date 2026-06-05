# WORK_CONTINUATION

## 当前状态

- 已完成输入审计、题面读取、PDF 批量解析、OCR 补录、特征工程、规则评分、弱监督机器学习、多智能体评分、权重优化、附件 3 修订预测、图表生成、论文初稿、Word/PDF 装配和提交材料整理。
- 已新增 corrected scoring model，用于修正旧规则模型“数量型指标过度奖励”的客观性问题。旧 `rule_scores.csv` 和 `agent_scores.csv` 保留为 baseline。
- 已生成 `reports/SCORING_FAILURE_AUDIT.md`，明确记录 `a3_3-3` 原始规则分 89.94、优秀，与题面中等先验冲突。
- 已生成 `outputs/tables/validity_features.csv`，新增公式有效率、图表有效率、结论可追溯性、证据链完整度、结果支撑度、反堆砌得分、AI 模板化风险和先验冲突标记。
- 已生成 `outputs/tables/corrected_scores.csv`、`attachment1_corrected_quality_grades.csv`、`attachment3_corrected_revision_plan.csv`。
- `a3_3-3` 已从原始 89.94 分、优秀，修正为 74.43 分、中等；修正后预测为 76.43 分、良好。
- 已生成修正模型图表：`raw_vs_corrected_scores.png`、`attachment3_raw_corrected_prior.png`、`validity_gate_distribution.png`、`quantity_vs_validity_scatter.png`、`grade_change_heatmap.png`。
- 已生成修正版论文：`reports/PAPER_DRAFT_CORRECTED_MODEL.md`、`paper/main_corrected_model.md`、`paper/main_corrected_model.docx`。
- 已生成 `reports/FINAL_CORRECTED_MODEL_AUDIT.md`，用于检查 3-3 不再以最终模型评为优秀、旧模型保留、AIRisk 非违规判定、附件 3 为先验校准样本等条件。
- 两个原图像型 PDF 已完成本地 OCR：
  - `a1_25`：36 页，OCR 文本 31753 字，平均置信度 0.8618。
  - `a2_2-8`：43 页，OCR 文本 36177 字，平均置信度 0.8407。
- OCR 文本已回填 `data/extracted/`，并已重新运行特征、评分、论文和提交包生成链路。
- 最终质量审计结果为 30 项全部 `PASS`，无 `WARN`。
- 单元测试通过：`python -m unittest discover -s tests`。
- 已生成 `paper/main_with_figures.docx` 和 `paper/main_with_figures.pdf`，PDF 共 21 页。
- 已生成提交目录 `submission/`，包含论文 Word、论文 PDF、支撑材料 zip 和 AI 工具使用详情说明。

## 继续运行命令

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
python scripts\23_audit_scoring_failure.py
python scripts\24_build_validity_features.py
python scripts\25_corrected_score.py
python scripts\26_generate_corrected_figures.py
python scripts\27_generate_corrected_modeling_paper.py
python scripts\28_final_corrected_audit.py
python -m unittest discover -s tests
python scripts\13_final_quality_audit.py
```

## 关键输出

- `outputs/tables/features.csv`：43 篇论文特征表。
- `outputs/tables/attachment1_quality_grades.csv`：附件 1 五级评分结果。
- `outputs/tables/attachment2_feature_quality_relation.csv`：附件 2 特征-质量关系。
- `outputs/tables/agent_scores.csv`：多智能体评分表。
- `outputs/tables/optimized_weights.csv`：三种算法优化权重。
- `outputs/tables/attachment3_revision_plan.csv`：附件 3 修订方案与优化后预测。
- `outputs/tables/validity_features.csv`：有效性特征表。
- `outputs/tables/corrected_scores.csv`：修正评分总表。
- `outputs/tables/attachment1_corrected_quality_grades.csv`：附件 1 修正分级。
- `outputs/tables/attachment3_corrected_revision_plan.csv`：附件 3 修正修订预测。
- `reports/PAPER_DRAFT.md` 与 `paper/main.md`：论文 Markdown 初稿。
- `reports/PAPER_DRAFT_CORRECTED_MODEL.md` 与 `paper/main_corrected_model.md`：修正评分模型版论文。
- `paper/main_with_figures.docx` 与 `paper/main_with_figures.pdf`：带图装配稿。
- `submission/A题论文_数学建模论文智能评估系统.docx`。
- `submission/A题论文_数学建模论文智能评估系统.pdf`。
- `submission/A题支撑材料_zhongqingA.zip`。
- `submission/AI工具使用详情说明.md`。

## 人工后续

- 将 `paper/main_with_figures.docx` 套入竞赛 Word 模板。
- 优先阅读 `reports/PAPER_DRAFT_CORRECTED_MODEL.md`，把修正评分模型相关章节合并进最终论文主稿。
- 人工检查 `attachment1_corrected_quality_grades.csv` 中等级变化较大的样本，确认修正模型是否过严。
- 人工检查 `attachment3_corrected_revision_plan.csv` 中 `3-3` 的原始误判、修正得分和先验冲突解释。
- 按学校/团队要求微调页眉页脚、目录、图表编号和参考文献格式。
- 如有正式队伍编号，运行：

```powershell
python scripts\14_rename_submission.py A202600001
```

- 提交前再次检查 `reports/FINAL_QUALITY_AUDIT.md` 和 `submission/SUBMISSION_MANIFEST.md`。
