---

## 2026-06-05 问题一与问题三补充检查

- [x] 新增 `S_p1_final` 作为附件 1 问题一最终主评分。
- [x] 保留 `raw_score` 作为数量型 baseline。
- [x] 保留 `corrected_score` 作为误判修正模型。
- [x] 附件 1 未使用附件 3 的 `prior_conflict_flag`。
- [x] 已输出固定阈值、分位数、KMeans 聚类三种分级方法对比。
- [x] 最终分级不存在“优秀为 0”的问题。
- [x] 已生成问题一分布审计 `reports/PROBLEM1_DISTRIBUTION_AUDIT.md`。
- [x] 已生成问题二关键特征权重 `outputs/tables/problem2_key_feature_weights.csv`。
- [x] 已生成附件 3 短板矩阵 `outputs/tables/attachment3_gap_matrix.csv`。
- [x] 已生成附件 3 基于 Q1/Q2 的修改收益预测 `outputs/tables/attachment3_revision_gain_from_q1_q2.csv`。
- [x] 论文中已说明 `raw_score` 偏宽、`corrected_score` 偏严、`S_p1_final` 为问题一主评分。
- [x] 论文问题三已改为“基于问题一和问题二的论文优化模型”。
- [x] 论文中已声明 AIRisk 不是违规判定，附件 3 是中等先验校准样本。
- [x] 已生成 `reports/FINAL_PROBLEM1_AUDIT.md` 与 `reports/FINAL_Q1_Q2_Q3_LINKAGE_AUDIT.md`。
- [x] 已评估 KMeans 分级的等级语义风险：聚类“优秀”只代表样本内相对最高簇，不直接等同于绝对优秀。
- [x] 已新增问题一等级语义校准层，并生成 `reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md`。
- [x] 已生成语义最终分级表 `outputs/tables/attachment1_problem1_semantic_final_grades.csv`。
- [x] 已生成语义校准审计 `reports/FINAL_SEMANTIC_GRADE_AUDIT.md`，16 项检查均为 `PASS`。
- [x] 语义校准未改变 `S_p1_final` 分数和排序，Spearman 相关为 1.0000。
- [x] 语义校准后的最终等级分布为：优秀 3 篇、良好 6 篇、中等 9 篇、及格 8 篇、不及格 4 篇。
- [x] 附件 1 语义校准未使用附件 3 的 `prior_conflict_flag`。
- [x] `a3_3-3` 在 corrected model 中仍为 74.43 分、中等，未被重新评为优秀。

# 最终检查清单

## A. 工程完整性

- [x] 目录结构完整。
- [x] `requirements.txt` 可安装。
- [x] 一键脚本 `scripts/09_run_all.py` 可运行。
- [x] 单元测试通过：`python -m unittest discover -s tests`。
- [x] 随机种子、配置、日志和中间表已保留。
- [x] 两个图像型 PDF 已完成 OCR 并回填特征链路。
- [x] 最终质量审计 30 项全部 `PASS`。

## B. 题目对应性

- [x] 已读取并整理 A 题题面。
- [x] 问题一：附件 1 的 30 篇论文完成特征分析、指标体系、自动评分和五级分级。
- [x] 问题二：附件 2 的 10 篇同题论文完成特征-质量关系、质量调整因子和稳定性分析。
- [x] 问题三：附件 3 的 3 篇中等论文完成 AI 痕迹、逻辑断裂、修订方案和优化后分数预测。
- [x] 附件 1、附件 2、附件 3 均被使用。

## C. 模型质量

- [x] 指标体系完整并可解释。
- [x] 规则评分模型输出总分、维度分、等级和理由。
- [x] 多智能体机制明确，包含结构、逻辑、方法、证据、诚信五类 Agent。
- [x] 权重优化包含网格搜索、遗传算法和模拟退火。
- [x] 机器学习基线使用弱监督标签，并在报告中说明样本限制。
- [x] AIRisk 仅作为风险提示，不作为违规判定。
- [x] 已保留旧规则评分作为 baseline。
- [x] 已新增 corrected scoring model，使用有效性门控和反堆砌门控修正数量型指标虚高。
- [x] `a3_3-3` 原始 89.94 分优秀误判已记录，并在修正模型中降为中等。

## D. 论文质量

- [x] 摘要、关键词、问题重述、模型假设、符号说明、模型建立、实验结果、模型评价、结论和参考文献完整。
- [x] 论文引用真实输出表格和图表。
- [x] 已插入 AI 工具使用详情说明。
- [x] 已生成 Word、PDF 和支撑材料 zip。
- [x] 已生成修正模型版论文 `reports/PAPER_DRAFT_CORRECTED_MODEL.md` 和 `paper/main_corrected_model.docx`。

## E. 人工只需处理

- [ ] 套用竞赛 Word 模板。
- [ ] 将修正模型章节合并为最终主论文版本。
- [ ] 调整页眉页脚和目录。
- [ ] 微调图表编号、分页和题注。
- [ ] 按真实队伍编号重命名提交文件。
