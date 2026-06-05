---

## 2026-06-05 Word 格式与 Excel 表格装配

本轮按题面和中青杯论文模板要求设置 Word 文档格式，并将论文中的 Markdown 表格统一重制为 Excel 表格后插入 Word。

已完成：

- 新增 `scripts/38_build_excel_tables_word.py`。
- 从 `paper/main_corrected_model.md` 抽取 8 张表格，生成 `paper/tables/main_corrected_model_tables.xlsx`。
- 通过 Excel 统一设置表头底色、边框、自动列宽和自动换行，再用 `PasteExcelTable` 插入 Word。
- 生成完整图片版 `paper/main_with_excel_tables.docx` 和 `paper/main_with_excel_tables.pdf`。
- 按论文模板设置：A4、四边距约 2.5 cm、题目黑体三号居中、一级标题四号黑体居中、二级/三级标题小四黑体左对齐、正文小四宋体、1.25 倍行距、摘要页为第一页、不生成目录、页脚居中页码。
- 提交打包脚本 `scripts/12_prepare_submission.py` 已改为优先使用 Excel 表格版 Word/PDF。
- 一键脚本 `scripts/09_run_all.py` 已追加 `scripts/38_build_excel_tables_word.py`。
- 新增格式审计报告 `reports/WORD_FORMAT_AUDIT.md`。

当前格式检查结果：

- 页数：23 页。
- Excel 表格：8 张。
- 插入图片：12 张。
- 目录数量：0。

说明：题面要求“正文尽量控制在 20 页以内”，但本轮按用户要求不压缩图片数量，因此保留完整 12 张图片后页数为 23 页。若最终必须压缩到 20 页以内，建议人工在 Word 中缩小部分图表或将部分图表移入附录。

## 2026-06-05 小范围调整：论文分级表述一致性修复

本轮没有修改模型、评分脚本或结果表，只修复论文文本前后不一致问题。当前问题一最终提交分级应使用 `semantic_final_grade`，而不是 `cluster_grade`。

已完成：

- 将 `reports/PAPER_DRAFT_CORRECTED_MODEL.md` 摘要中的旧聚类分布改为语义校准后最终分布：优秀 3 篇、良好 6 篇、中等 9 篇、及格 8 篇、不及格 4 篇。
- 同步修改 `paper/main_corrected_model.md`。
- 将第 4.4 节相关表述改为“KMeans 聚类分级作为样本内相对分层结果，最终等级由语义校准确定”。
- 将第 4.4 节中的旧聚类分布表标注为“语义校准前对照”，不再称为最终结果。
- 保留第 4.5 节 `semantic_final_grade` 作为最终提交分级。
- `README.md` 中的旧聚类分布也已标注为“语义校准前的 KMeans 聚类对照分布”。

后续人工检查时，以 `outputs/tables/attachment1_problem1_semantic_final_grades.csv`、`reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md` 和论文第 4.5 节为最终分级依据。

## 2026-06-05 小范围调整：问题一等级语义校准

### 任务链逻辑评估

本轮评估认为，任务链提出的核心问题成立：`S_p1_final` 的 KMeans 聚类分级属于样本内相对分层，如果直接把最高簇命名为“优秀”，会把“相对最高”误写成“绝对优秀”。原聚类结果为优秀 7 篇、良好 11 篇、中等 9 篇、及格 1 篇、不及格 2 篇，其中优秀簇中心偏低，存在等级语义偏宽风险。

同时，任务链中需要控制的逻辑点包括：分布约束只能作为语义稳定性约束，不能伪装成评奖比例；附件 3 的 `prior_conflict_flag` 不能参与附件 1 分级；校准层必须尽量保持 `S_p1_final` 的排序一致，不能为了分布好看而重写分数。

### 本轮小范围调整

新增问题一等级语义校准层：

- `src/paper_eval/semantic_calibrator.py`
- `scripts/35_problem1_semantic_grade_calibration.py`
- `scripts/36_audit_semantic_grade_calibration.py`
- `scripts/37_generate_semantic_grade_figures.py`

新增输出：

- `outputs/tables/problem1_semantic_calibration_candidates.csv`
- `outputs/tables/attachment1_problem1_semantic_final_grades.csv`
- `outputs/tables/problem1_semantic_grade_comparison.csv`
- `outputs/tables/problem1_semantic_grade_centers.csv`
- `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`
- `reports/FINAL_SEMANTIC_GRADE_AUDIT.md`
- `outputs/figures/problem1_semantic_grade_distribution.png`
- `outputs/figures/problem1_semantic_score_comparison.png`
- `outputs/figures/problem1_grade_centers_comparison.png`
- `outputs/figures/problem1_calibration_method_comparison.png`

最终选择 `C_quantile_threshold_hybrid(counts=(3, 6, 9, 8, 4))`。该方法不改变 `S_p1_final` 分数，只调整最终语义等级，`semantic_final_score` 与 `S_p1_final` 的 Spearman 相关为 1.0000，平均分数变化和最大分数变化均为 0。

### 当前语义最终分布

- 优秀：3 篇，中心 84.77
- 良好：6 篇，中心 77.65
- 中等：9 篇，中心 70.64
- 及格：8 篇，中心 59.57
- 不及格：4 篇，中心 39.24

`a3_3-3` 仍保留 corrected model 的 74.43 分、中等结论，没有被语义校准层重新评为优秀。附件 1 语义校准未使用附件 3 先验冲突标记。

### 后续人工需要重点检查

- `outputs/tables/attachment1_problem1_semantic_final_grades.csv`
- `outputs/tables/problem1_semantic_calibration_candidates.csv`
- `outputs/tables/problem1_semantic_grade_centers.csv`
- `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`
- `reports/PAPER_DRAFT_CORRECTED_MODEL.md` 中“等级语义校准与最终分级确定”小节
- `paper/main_corrected_model.docx`

## 2026-06-05 本轮任务链完善：问题一主评分与问题三继承关系

### 本轮解决的问题

1. 修复了问题一评分口径不稳定的问题：`raw_score` 偏宽，容易奖励公式数量、图表数量、关键词数量；`corrected_score` 偏严，直接用于附件 1 时会导致优秀样本为 0。
2. 新增 `S_p1_final` 作为问题一主评分，保留 `raw_score` 的排序信息，同时加入温和有效性门控与反堆砌惩罚。
3. 强化了问题三与问题一、问题二的继承关系：问题三不再独立写成 AI 痕迹检测，而是基于问题一短板诊断和问题二关键特征权重生成修改优先级与提分预测。

### 三种分数的区别

- `raw_score`：旧规则 baseline，偏重形式完整性，适合做可解释基线，但会过度奖励数量型指标。
- `corrected_score`：证据链与有效性强修正模型，适合解释 `a3_3-3` 原始 89.94 分、优秀的误判冲突，但直接用于附件 1 会偏严。
- `S_p1_final`：问题一最终主评分，公式为 `S_raw × (0.82 + 0.18G_valid) - P_p1`，只做温和校准；附件 1 中不使用 `prior_conflict_flag`。

### 问题一最终分级分布

`outputs/tables/attachment1_problem1_final_grades.csv` 中最终聚类分布为：

- 优秀：7 篇
- 良好：11 篇
- 中等：9 篇
- 及格：1 篇
- 不及格：2 篇

对照输出：

- `outputs/tables/problem1_final_scores.csv`
- `outputs/tables/problem1_grade_methods_comparison.csv`
- `outputs/tables/problem1_score_comparison.csv`
- `outputs/tables/problem1_grade_transition.csv`
- `reports/PROBLEM1_FINAL_SCORING_MODEL.md`
- `reports/PROBLEM1_DISTRIBUTION_AUDIT.md`

### 问题三如何使用问题一结果

问题三读取问题一的维度分、`S_p1_final`、corrected score、有效性门控和证据链短板。附件 3 的短板矩阵输出到：

- `outputs/tables/attachment3_gap_matrix.csv`

其中高质量目标组取附件 1 最终等级为“良好及以上”的论文，计算目标维度均值，再对 3-1、3-2、3-3 形成结构、逻辑、方法、证据、表达、创新六类 gap。

### 问题三如何使用问题二结果

问题二关键特征权重输出到：

- `outputs/tables/problem2_key_feature_weights.csv`

当前选择 8 个关键特征：`model_keyword_count`、`algorithm_keyword_count`、`has_modeling`、`innovation_keyword_count`、`result_keyword_count`、`section_count`、`numeric_result_density`、`sensitivity_keyword_count`。权重来自弱监督质量分下的 Spearman 相关和 Bootstrap 稳定性，不解释为专家评分因果结论。

### 附件 3 主要短板、修改优先级和预测提升

结果输出到：

- `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`
- `reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md`
- `reports/ATTACHMENT3_Q1_Q2_BASED_REVISION.md`

当前预测摘要：

- 3-1：主要短板为结构完整性，次要短板为逻辑一致性；优先补充章节承接、符号说明、假设-变量-约束对应表；预测提升约 8.01 分，优化后约 67.27 分，中等。
- 3-2：主要短板为结构完整性，次要短板为逻辑一致性，同时 AIRisk 较高；优先补充假设解释、模型链条和结果支撑，并规范 AI 使用披露；预测提升约 5.06 分，优化后约 65.30 分，中等。
- 3-3：主要短板为结果支撑，次要短板为表达规范；baseline 曾误判为 89.94 分、优秀，corrected model 修正为 74.43 分、中等；修改重点不是增加公式或图表，而是提高公式解释有效率、结论可追溯性和 AI 使用披露规范性；预测提升约 2.40 分，优化后约 76.83 分，良好。

### 论文与一键脚本

已更新：

- `reports/PAPER_DRAFT_CORRECTED_MODEL.md`
- `paper/main_corrected_model.md`
- `paper/main_corrected_model.docx`

后续运行：

```powershell
python scripts\30_problem1_final_score.py
python scripts\31_audit_problem1_distribution.py
python scripts\32_generate_problem1_final_figures.py
python scripts\29_problem3_linkage_q1_q2.py
python scripts\33_final_problem1_audit.py
python scripts\34_final_q1_q2_q3_linkage_audit.py
```

### 人工需要重点检查

- `outputs/tables/attachment1_problem1_final_grades.csv`
- `outputs/tables/problem1_grade_methods_comparison.csv`
- `outputs/tables/attachment3_gap_matrix.csv`
- `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`
- `reports/PAPER_DRAFT_CORRECTED_MODEL.md`
- `paper/main_corrected_model.docx`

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
