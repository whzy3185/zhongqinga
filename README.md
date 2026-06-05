# 2026 中青杯 A 题项目完整接手说明

本文档写给一个完全没有上下文的新模型或新协作者。阅读本 README 后，应能理解本项目从创建工作区到当前最终 Word/PDF/支撑材料的全部历史进程、关键模型取舍、文件结构、复现命令和后续人工检查点。

## 0. 当前状态一句话

本项目位于 `D:\zhongqingA\A_paper_eval_system`，面向 2026 年中青杯 A 题《数学建模论文智能评估系统与多智能体优化方法》。当前已经完成题面读取、附件论文解析、OCR 回填、特征工程、规则评分、弱监督机器学习、多智能体评分、权重优化、修正评分模型、问题一最终评分、问题二关键特征权重、问题三优化建议、论文初稿、Excel 表格版 Word/PDF 装配和提交材料打包。

当前推荐查看和提交的主文件是：

- `paper/main_with_excel_tables.docx`
- `paper/main_with_excel_tables.pdf`
- `submission/A题论文_数学建模论文智能评估系统.docx`
- `submission/A题论文_数学建模论文智能评估系统.pdf`
- `submission/A题支撑材料_zhongqingA.zip`

当前最后一次已推送到 GitHub 的提交为：

- `516149e Format Word report with Excel tables`
- 远端：`git@github.com:whzy3185/zhongqinga.git`
- 分支：`main`

## 1. 工作区创建与原始材料来源

用户最初要求在 D 盘新开工作区，命名为 `zhongqingA`。项目最终形成以下两个核心路径：

- 工作区根目录：`D:\zhongqingA`
- 工程目录：`D:\zhongqingA\A_paper_eval_system`
- 原始解压目录：`D:\zhongqingA\source_unpack\A题：数学建模论文智能评估系统与多智能体优化方法`

原始压缩包来自：

- `E:\A题：数学建模论文智能评估系统与多智能体优化方法.rar`

解压后识别到的关键原始文件包括：

- `A题：数学建模论文智能评估系统与多智能体优化方法.pdf`
- `2026年第八届中青杯全国大学生数学建模竞赛参赛细则.pdf`
- `2026年第八届中青杯全国大学生数学建模竞赛论文模板.doc`
- `中青杯全国大学生数学建模竞赛诚信参赛告知书.pdf`
- `附件1`：30 篇参赛论文 PDF
- `附件2`：10 篇同一赛题论文 PDF
- `附件3`：3 篇题面明确给定的“中等”质量论文 PDF

题面读取报告见：

- `reports/PROBLEM_READING.md`
- `reports/INPUT_AUDIT.md`

题面明确包含 3 个问题：

1. 附件 1：分析 30 篇论文质量特征，构建综合评价指标体系，自动评分并分为优秀、良好、中等、及格、不及格。
2. 附件 2：分析 10 篇同题论文的文本特征与质量关系，识别关键特征，引入质量调整因子，建立质量预测模型并分析小样本稳定性。
3. 附件 3：基于问题一评分模型和问题二关键特征，对 3 篇“中等”质量论文给出修改方案、AI 辅助程度评估和优化后得分预测。

## 2. 项目目录结构

主要目录如下：

- `configs/`：评分规则、Agent 配置、优化参数。
- `data/raw/`：原始输入占位。
- `data/extracted/`：PDF 文本和结构化 JSON。
- `data/processed/`：处理中间数据。
- `src/paper_eval/`：核心 Python 包。
- `scripts/`：阶段化运行脚本。
- `outputs/tables/`：特征表、评分表、优化表、预测表。
- `outputs/figures/`：全部图表。
- `outputs/logs/`：运行日志。
- `reports/`：审题、方法、审计、论文草稿和最终检查报告。
- `paper/`：论文 Markdown、Word、PDF、Excel 表格工作簿。
- `submission/`：最终提交材料。
- `tests/`：单元测试。

## 3. 从 Stage 0 到当前的历史进程

### 3.1 Stage 0：输入审计与题面读取

首先执行输入审计，不直接建模。完成内容：

- 扫描题面 PDF、参赛细则 PDF、论文模板 doc、诚信告知书 PDF。
- 扫描附件 1、附件 2、附件 3 的全部 PDF。
- 记录每个文件路径、大小、页数、文本可读性和 OCR 需求。
- 读取 A 题题面，确认题目三问和附件用途。

关键输出：

- `scripts/00_audit_inputs.py`
- `reports/INPUT_AUDIT.md`
- `reports/PROBLEM_READING.md`
- `reports/ASSUMPTIONS.md`

审计结论：

- 共识别附件论文 43 篇。
- 附件 1 为 30 篇参赛论文。
- 附件 2 为 10 篇同题论文。
- 附件 3 为 3 篇题面明确给定的中等质量论文。

### 3.2 Stage 1：PDF 批量解析与 OCR 回填

实现 PDF 文本读取、章节结构解析和清洗。核心模块：

- `src/paper_eval/io_pdf.py`
- `src/paper_eval/text_cleaner.py`
- `src/paper_eval/structure_parser.py`
- `scripts/01_extract_pdfs.py`

解析输出：

- `data/extracted/*.json`
- `reports/EXTRACTION_SUMMARY.md`

后来用户追问 41 篇 PDF 是否完整识别，以及附件 1 的 `25.pdf`、附件 2 的 `2-8.pdf` 是否可读。检查后发现两个原图像型 PDF 需要 OCR：

- `a1_25`：36 页，OCR 文本 31753 字，平均置信度 0.8618。
- `a2_2-8`：43 页，OCR 文本 36177 字，平均置信度 0.8407。

OCR 回填后重新运行特征、评分、论文和提交包生成链路。

相关报告：

- `reports/PDF_COMPLETENESS_AUDIT.md`
- `outputs/tables/pdf_completeness_audit.csv`

### 3.3 Stage 2：特征工程与指标体系

实现可解释特征工程，输出每篇论文的结构、文本、数学、图表和参考文献特征。

核心模块：

- `src/paper_eval/feature_extractor.py`
- `scripts/02_build_features.py`

主要特征包括：

- 页数、字符数、摘要长度、关键词数量。
- 章节覆盖率、结构顺序分。
- 公式数量、图表数量、参考文献数量。
- 模型关键词、算法关键词、结果关键词、灵敏度关键词。
- 数值结果密度、数学符号密度。

关键输出：

- `outputs/tables/features.csv`
- `reports/FEATURE_DESIGN.md`

### 3.4 Stage 3：原始规则评分 baseline

原始规则评分使用数量型和结构型指标计算维度分与总分。

核心文件：

- `configs/scoring_rubric.yaml`
- `src/paper_eval/rubric.py`
- `src/paper_eval/rule_scorer.py`
- `scripts/03_rule_score.py`

输出：

- `outputs/tables/rule_scores.csv`
- `outputs/tables/attachment1_quality_grades.csv`
- `outputs/scored_papers/*_score.md`
- `reports/RULE_BASELINE.md`

后来发现该 baseline 过度奖励公式数量、图表数量和关键词数量，尤其把附件 3 的 `3-3.pdf` 原始评为 89.94 分、优秀，与题面“中等质量论文”先验冲突。该 baseline 现在只保留为对照，不作为最终主模型。

### 3.5 Stage 4：弱监督机器学习 baseline

由于题面没有提供真实专家评分，机器学习部分使用规则分或多智能体融合分作为弱标签，不能解释为真实专家评分准确率。

核心文件：

- `src/paper_eval/ml_scorer.py`
- `scripts/04_train_ml_baseline.py`

输出：

- `outputs/tables/ml_metrics.csv`
- `outputs/tables/ml_predictions.csv`
- `outputs/figures/feature_importance.png`
- `reports/ML_BASELINE.md`

论文中明确说明：弱监督相关性不是专家评分因果结论。

### 3.6 Stage 5：多智能体评分系统

构建 5 类本地规则 Agent，不依赖外部 LLM API：

- `StructureAgent`：结构完整性。
- `ModelingAgent`：数学建模质量。
- `SolutionAgent`：求解与实验。
- `WritingAgent`：表达规范。
- `InnovationAgent`：创新与综合价值。

还实现：

- `AggregatorAgent`
- `ReviewAgent`
- 可选 `LLMJudgeAgent` 接口，但不是唯一评分来源。

核心文件：

- `src/paper_eval/agents.py`
- `scripts/05_run_multi_agent_score.py`

输出：

- `outputs/tables/agent_scores.csv`
- `outputs/tables/agent_disagreement.csv`
- `outputs/scored_papers/*_agent_review.md`
- `reports/MULTI_AGENT_DESIGN.md`

### 3.7 Stage 6：多智能体权重优化

实现三类权重优化方法：

- Grid Search
- Genetic Algorithm
- Simulated Annealing

核心文件：

- `src/paper_eval/optimizer.py`
- `scripts/06_optimize_weights.py`

输出：

- `outputs/tables/optimized_weights.csv`
- `outputs/tables/optimization_comparison.csv`
- `outputs/figures/weight_comparison.png`
- `outputs/figures/optimization_curve.png`
- `reports/OPTIMIZATION_RESULTS.md`

无真实专家标签时，优化目标采用区分度、稳定性、一致性和权重合理性，不伪装成专家监督学习。

### 3.8 Stage 7：可视化和初稿生成

生成基础统计、评分、多智能体、优化和流程图。

核心文件：

- `src/paper_eval/visualizer.py`
- `scripts/07_generate_figures.py`
- `scripts/08_generate_paper_draft.py`

输出：

- `outputs/figures/*.png`
- `reports/FIGURE_LIST.md`
- `reports/PAPER_DRAFT.md`
- `paper/main.md`

`reports/PAPER_DRAFT.md` 是早期初稿，后续 corrected 版论文才是当前推荐主稿。

### 3.9 Stage 8：完整一键链路与提交材料

一键脚本：

```powershell
python scripts\09_run_all.py
```

它串联输入审计、解析、OCR、特征、评分、ML、多智能体、优化、论文生成、修正评分、问题一最终评分、语义校准、Word 装配和提交包生成。

提交材料生成脚本：

- `scripts/12_prepare_submission.py`
- `scripts/13_final_quality_audit.py`
- `scripts/14_rename_submission.py`

最终质量审计：

- `reports/FINAL_QUALITY_AUDIT.md`
- 当前为 30 项 `PASS`。

## 4. 关键模型修正历史

### 4.1 第一次重大修正：corrected scoring model

用户指出：附件 3 的 `3-3.pdf` 被原始规则模型评为 89.94 分、优秀，但题面明确附件 3 是中等质量论文。这个冲突说明原始规则模型存在“数量指标过度奖励”。

新增模型：

- `src/paper_eval/validity_features.py`
- `src/paper_eval/corrected_scorer.py`
- `scripts/23_audit_scoring_failure.py`
- `scripts/24_build_validity_features.py`
- `scripts/25_corrected_score.py`
- `scripts/26_generate_corrected_figures.py`
- `scripts/27_generate_corrected_modeling_paper.py`
- `scripts/28_final_corrected_audit.py`

新增有效性特征：

- 公式有效率。
- 图表有效率。
- 结论可追溯性。
- 假设-变量-模型链完整度。
- 结果支撑度。
- 反堆砌得分。
- AI 模板化风险。
- 附件 3 先验冲突标记。

修正评分公式：

```text
S_corrected = clip(S_raw * (0.65 + 0.35G) - P, 0, 100)
```

关键结论：

- `a3_3-3` 原始规则分：89.94，优秀。
- `a3_3-3` corrected score：74.43，中等。
- corrected model 用于解释数量型误判，不直接作为附件 1 最终主评分。

报告：

- `reports/SCORING_FAILURE_AUDIT.md`
- `reports/VALIDITY_FEATURE_DESIGN.md`
- `reports/CORRECTED_SCORING_MODEL.md`
- `reports/FINAL_CORRECTED_MODEL_AUDIT.md`

### 4.2 第二次重大修正：问题一最终主评分 `S_p1_final`

后来发现：

- `raw_score` 太宽松。
- `corrected_score` 太严格，直接用于附件 1 会导致优秀为 0。

因此新增温和有效性校准分 `S_p1_final`，作为附件 1 问题一主评分：

```text
S_p1_final = clip(S_raw * (0.82 + 0.18G_valid) - P_p1, 0, 100)

P_p1 = 2.5R_AI + 2.0max(0,0.5-G_valid) + 1.5max(0,0.7-G_stack)
```

核心文件：

- `src/paper_eval/problem1_final_scorer.py`
- `scripts/30_problem1_final_score.py`
- `scripts/31_audit_problem1_distribution.py`
- `scripts/32_generate_problem1_final_figures.py`
- `scripts/33_final_problem1_audit.py`

输出：

- `outputs/tables/problem1_final_scores.csv`
- `outputs/tables/attachment1_problem1_final_grades.csv`
- `outputs/tables/problem1_grade_methods_comparison.csv`
- `outputs/tables/problem1_grade_transition.csv`
- `reports/PROBLEM1_FINAL_SCORING_MODEL.md`
- `reports/PROBLEM1_DISTRIBUTION_AUDIT.md`

注意：附件 1 中不使用附件 3 的 `prior_conflict_flag`。

### 4.3 第三次重大修正：问题三继承问题一和问题二

用户指出问题三不能孤立写成 AI 痕迹检测，而必须继承问题一和问题二：

- 问题一回答“怎么评价论文质量”。
- 问题二回答“哪些特征影响质量评价”。
- 问题三回答“如何基于前两问对中等论文进行修改与提分预测”。

新增：

- `scripts/29_problem3_linkage_q1_q2.py`
- `scripts/34_final_q1_q2_q3_linkage_audit.py`

输出：

- `outputs/tables/problem2_key_feature_weights.csv`
- `outputs/tables/attachment3_gap_matrix.csv`
- `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`
- `reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md`
- `reports/ATTACHMENT3_Q1_Q2_BASED_REVISION.md`
- `reports/FINAL_Q1_Q2_Q3_LINKAGE_AUDIT.md`

附件 3 当前预测摘要：

- `3-1`：主要短板为结构完整性，预测提升约 8.01 分，优化后约 67.27，中等。
- `3-2`：主要短板为结构完整性和逻辑一致性，AIRisk 较高，预测提升约 5.06 分，优化后约 65.30，中等。
- `3-3`：主要短板为结果支撑和表达规范，baseline 曾误判为优秀，corrected model 修正为 74.43，中等；修改重点不是增加公式或图表，而是提高公式解释有效率、结论可追溯性和 AI 使用披露规范性，预测提升约 2.40 分，优化后约 76.83，良好。

### 4.4 第四次重大修正：等级语义校准

问题一最初用 KMeans 对 `S_p1_final` 聚类，得到：

- 优秀 7 篇
- 良好 11 篇
- 中等 9 篇
- 及格 1 篇
- 不及格 2 篇

后来评估发现：KMeans 的“优秀”只是样本内相对最高簇，不能直接等同于绝对语义上的优秀。于是新增语义校准层。

核心文件：

- `src/paper_eval/semantic_calibrator.py`
- `scripts/35_problem1_semantic_grade_calibration.py`
- `scripts/36_audit_semantic_grade_calibration.py`
- `scripts/37_generate_semantic_grade_figures.py`

候选方法包括：

- 约束聚类。
- 分数语义网格校准。
- 分位数-阈值混合。
- Jenks 自然断点。

最终选择：

```text
C_quantile_threshold_hybrid(counts=(3, 6, 9, 8, 4))
```

该方法不改变 `S_p1_final` 分数和排序，只校准最终等级名称。结果：

- `semantic_final_score` 与 `S_p1_final` Spearman = 1.0000。
- 平均分数变化 = 0。
- 最大分数变化 = 0。

最终附件 1 语义分级：

- 优秀：3 篇，中心 84.77。
- 良好：6 篇，中心 77.65。
- 中等：9 篇，中心 70.64。
- 及格：8 篇，中心 59.57。
- 不及格：4 篇，中心 39.24。

当前论文中必须使用 `semantic_final_grade` 作为最终提交分级；`cluster_grade` 只作为样本内相对分层对照。

报告：

- `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`
- `reports/FINAL_SEMANTIC_GRADE_AUDIT.md`

### 4.5 第五次重大修正：论文文本一致性

语义校准完成后，发现 `reports/PAPER_DRAFT_CORRECTED_MODEL.md` 和 `paper/main_corrected_model.md` 的摘要与第 4.4 节仍有旧表述：

- 摘要曾写旧分布“优秀 7、良好 11、中等 9、及格 1、不及格 2”。
- 第 4.4 节曾把 KMeans 聚类称为“问题一最终分级”。

已修复：

- 摘要改为语义校准后最终分布：优秀 3、良好 6、中等 9、及格 8、不及格 4。
- 第 4.4 节改为 KMeans 仅作为样本内相对分层，最终等级由 4.5 节语义校准确定。
- 旧 7/11/9/1/2 分布只保留为“语义校准前聚类对照”。

### 4.6 第六次重大修正：Excel 表格重制与 Word 格式

用户要求文档里的所有表格用 Excel 重新做一遍后插入 Word，并参照题目格式要求设置 Word。

新增：

- `scripts/38_build_excel_tables_word.py`
- `paper/tables/main_corrected_model_tables.xlsx`
- `paper/main_with_excel_tables.docx`
- `paper/main_with_excel_tables.pdf`
- `reports/EXCEL_TABLE_ASSEMBLY.md`
- `reports/WORD_FORMAT_AUDIT.md`

处理逻辑：

- 从 `paper/main_corrected_model.md` 抽取 8 张 Markdown 表格。
- 逐表写入 Excel 工作簿。
- 在 Excel 中统一设置表头底色、边框、自动列宽和自动换行。
- Word 装配时使用 `PasteExcelTable` 插入 Excel 表格。
- 保留完整图片数量 12 张。

参照题目模板设置：

- A4。
- 四边距约 2.5 cm。
- 题目黑体三号居中。
- 摘要标题居中。
- 一级标题四号黑体居中。
- 二级、三级标题小四黑体左对齐。
- 正文小四宋体，1.25 倍行距。
- 摘要页为第一页。
- 不生成目录。
- 页脚居中页码。
- 参考文献后保留 AI 工具使用说明。

当前格式检查结果：

- 页数：23 页。
- Excel 表格：8 张。
- 插入图片：12 张。
- 目录数量：0。

说明：题面要求“正文尽量控制在 20 页以内”，但用户明确要求不要压缩图片数量，因此当前完整图片版为 23 页。若最终必须控制到 20 页以内，应人工缩小图片或把部分图表移入附录。

## 5. 当前推荐模型口径

必须区分以下分数和等级：

| 名称 | 含义 | 当前用途 |
|---|---|---|
| `raw_score` | 原始规则 baseline，容易奖励数量型指标 | 只作 baseline 和误判说明 |
| `corrected_score` | 证据链、有效性和反堆砌强修正分 | 用于解释 `a3_3-3` 误判和附件 3 诊断 |
| `S_p1_final` | 问题一温和有效性校准综合分 | 附件 1 主评分 |
| `cluster_grade` | KMeans 样本内相对分层 | 只作校准前对照 |
| `semantic_final_grade` | 语义校准后的最终等级 | 附件 1 最终提交分级 |
| `AIRisk` | AI 模板化/辅助痕迹风险 | 只作风险提示，不作违规判定 |

最容易误读的点：

- 不要再把 `cluster_grade` 写成最终等级。
- 不要把附件 3 的中等先验当作训练标签。
- 不要把 `AIRisk` 写成 AI 违规判定。
- 不要把问题二 Spearman 相关写成专家因果结论。
- 不要把多写公式、图表、关键词解释为质量提升本身。

## 6. 当前论文版本

当前存在多个论文版本，推荐顺序如下：

1. `paper/main_with_excel_tables.docx`：当前最完整 Word，含 Excel 表格和完整图片。
2. `paper/main_with_excel_tables.pdf`：当前最完整 PDF。
3. `paper/main_corrected_model.md`：当前主 Markdown 源文件。
4. `reports/PAPER_DRAFT_CORRECTED_MODEL.md`：与主 Markdown 同步的报告版。
5. `paper/main_with_figures.docx`：旧的直接表格装配版，保留作备份。
6. `reports/PAPER_DRAFT.md` 和 `paper/main.md`：早期初稿，不是当前推荐主稿。

提交目录中的 Word/PDF 已优先使用 Excel 表格版：

- `submission/A题论文_数学建模论文智能评估系统.docx`
- `submission/A题论文_数学建模论文智能评估系统.pdf`

## 7. 复现命令

完整一键复现：

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
```

快速重新生成最终 Word/PDF 和提交包：

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\38_build_excel_tables_word.py
python scripts\12_prepare_submission.py
python scripts\13_final_quality_audit.py
python scripts\12_prepare_submission.py
```

单元测试：

```powershell
python -m unittest discover -s tests
```

正式队伍编号重命名：

```powershell
python scripts\14_rename_submission.py A202600001
```

其中 `A202600001` 必须替换为真实队伍编号。

## 8. Git 历史

主要提交如下：

```text
7715aa2 Initial Zhongqing A paper evaluation system
ddd180e Add corrected evidence-gated scoring model
dd88bea Add final problem scoring and Q1-Q3 linkage
a287323 Add semantic grade calibration
516149e Format Word report with Excel tables
```

历史含义：

- `7715aa2`：初始工程、题面读取、PDF 解析、特征、规则评分、ML、多智能体、优化、图表和论文初稿。
- `ddd180e`：新增 corrected scoring model，解决 `a3_3-3` 原始 89.94 分优秀误判。
- `dd88bea`：新增 `S_p1_final`，修复问题一 raw 过宽和 corrected 过严；新增问题三继承问题一和问题二。
- `a287323`：新增等级语义校准，最终使用 `semantic_final_grade`。
- `516149e`：将表格重制为 Excel 后插入 Word，并按题目模板设置 Word 格式。

## 9. 最终审计与检查报告

关键审计报告：

- `reports/INPUT_AUDIT.md`
- `reports/PDF_COMPLETENESS_AUDIT.md`
- `reports/SCORING_FAILURE_AUDIT.md`
- `reports/FINAL_CORRECTED_MODEL_AUDIT.md`
- `reports/FINAL_PROBLEM1_AUDIT.md`
- `reports/FINAL_Q1_Q2_Q3_LINKAGE_AUDIT.md`
- `reports/FINAL_SEMANTIC_GRADE_AUDIT.md`
- `reports/WORD_FORMAT_AUDIT.md`
- `reports/FINAL_QUALITY_AUDIT.md`

当前最终质量审计：

- `reports/FINAL_QUALITY_AUDIT.md`
- 30 项全部 `PASS`。

## 10. 另一个模型接手时的建议阅读顺序

建议按以下顺序阅读：

1. `README.md`：先读本文档，理解全局历史。
2. `reports/PROBLEM_READING.md`：确认题面三问和附件用途。
3. `reports/SCORING_FAILURE_AUDIT.md`：理解为什么要修正原始评分。
4. `reports/CORRECTED_SCORING_MODEL.md`：理解 corrected model。
5. `reports/PROBLEM1_FINAL_SCORING_MODEL.md`：理解 `S_p1_final`。
6. `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`：理解最终分级为什么是 `semantic_final_grade`。
7. `reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md`：理解问题三如何继承问题一和问题二。
8. `paper/main_corrected_model.md`：阅读最终论文源文本。
9. `paper/main_with_excel_tables.docx`：查看最终 Word。
10. `reports/WORD_FORMAT_AUDIT.md`：确认 Word 格式。
11. `submission/SUBMISSION_MANIFEST.md`：确认提交材料。

## 11. 当前仍需人工处理

虽然工程和论文已自动生成，但提交前仍建议人工处理：

- 把 `队伍编号：2026XXXXX` 替换为真实队伍编号。
- 如果主办方严格要求正文 20 页以内，需要人工压缩图片或移入附录。
- 检查 Word 中公式显示，因为 Markdown 公式在 Word 中仍是文本形式。
- 检查图表编号、题注、分页和参考文献格式。
- 根据真实队伍编号运行 `scripts/14_rename_submission.py`。
- 最终提交前再打开 `submission/` 下的 Word/PDF 核对。

## 12. 总结

本项目最终形成的技术主线是：

```text
PDF 结构化解析
→ 可解释特征工程
→ 原始规则 baseline
→ 多智能体评分
→ 权重优化
→ corrected evidence-gated scoring
→ S_p1_final 温和校准
→ semantic_final_grade 语义最终分级
→ 问题二关键特征权重
→ 问题三短板诊断与收益预测
→ Excel 表格版 Word/PDF 提交稿
```

当前不要再回退到只使用 `rule_scores.csv` 或 `cluster_grade` 的旧结论。最终论文和提交材料应以 corrected model、`S_p1_final`、`semantic_final_grade`、问题二关键特征权重和问题三 Q1/Q2 继承模型为主线。
