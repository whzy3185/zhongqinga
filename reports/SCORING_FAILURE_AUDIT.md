# 评分模型缺陷审计报告

## 1. 审计目的

本轮审计针对当前规则评分模型的客观性问题。附件 3 的题面先验明确指出 3 篇论文属于“中等质量论文”，但基线规则模型把 `a3_3-3` 原始评分为 89.94 分、等级为“优秀”。这一结果与题面先验“中等”明显冲突，说明当前基线模型存在把形式完整性、公式数量、图表数量和关键词数量误当作论文真实质量的风险。

## 2. 冲突样本

| paper_id   |   raw_score | raw_grade   | given_prior   |   calibrated_score | calibrated_grade   | conflict_level   | likely_overrewarded_features                                                                                                                                                                                                   | high_rule_dimensions                                                                                         |
|:-----------|------------:|:------------|:--------------|-------------------:|:-------------------|:-----------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------|
| a3_3-3     |       89.94 | 优秀        | 中等          |               74.5 | 中等               | 高               | formula_count_regex=292(P84%)；table_count_regex=13(P77%)；figure_count_regex=28(P84%)；model_keyword_count=311(P100%)；algorithm_keyword_count=155(P100%)；result_keyword_count=168(P100%)；innovation_keyword_count=72(P91%) | logic_score=96.67；method_score=100.00；evidence_score=93.62；expression_score=85.00；innovation_score=94.38 |

字段说明：

- `raw_score` 与 `raw_grade` 来自原始规则评分模型。
- `given_prior` 来自题面给定的附件 3 质量先验。
- `calibrated_score` 是当前后处理中用于尊重题面先验的校准分。
- `likely_overrewarded_features` 表示可能导致原始分虚高的数量型特征。

## 3. 3-3 数量型特征异常

`a3_3-3` 在多个数量型特征上处于全体 43 篇论文的高分位区间：

| quantity_feature         |   value_3_3 |   median_all |   max_all |   percentile_all | overreward_risk   |
|:-------------------------|------------:|-------------:|----------:|-----------------:|:------------------|
| formula_count_regex      |         292 |          108 |       404 |            0.837 | 中                |
| table_count_regex        |          13 |            7 |        31 |            0.767 | 中                |
| figure_count_regex       |          28 |           12 |        57 |            0.837 | 中                |
| model_keyword_count      |         311 |          128 |       311 |            1     | 高                |
| algorithm_keyword_count  |         155 |           28 |       155 |            1     | 高                |
| result_keyword_count     |         168 |           75 |       168 |            1     | 高                |
| innovation_keyword_count |          72 |           30 |        96 |            0.907 | 高                |

这些特征包括公式数量、图表数量、模型关键词、算法关键词、结果关键词和创新关键词。它们能证明论文形式材料丰富，但不能直接证明公式有效、图表被解释、结论可追溯、假设与模型一致。因此，仅把这些数量特征线性映射为高分会造成系统性高估。

## 4. 3-3 维度分数异常

| dimension        |   score_3_3 | high_score_flag   | interpretation                               |
|:-----------------|------------:|:------------------|:---------------------------------------------|
| structure_score  |       66.08 | False             | 该维度未达到高分区                           |
| logic_score      |       96.67 | True              | 该维度已进入高分区，可能由数量型代理变量触发 |
| method_score     |      100    | True              | 该维度已进入高分区，可能由数量型代理变量触发 |
| evidence_score   |       93.62 | True              | 该维度已进入高分区，可能由数量型代理变量触发 |
| expression_score |       85    | True              | 该维度已进入高分区，可能由数量型代理变量触发 |
| innovation_score |       94.38 | True              | 该维度已进入高分区，可能由数量型代理变量触发 |

其中 `method_score`、`evidence_score`、`logic_score` 和 `innovation_score` 均处于高分区。结合特征表可见，这些高分很大程度来自公式、图表、算法词、模型词、结果词等数量型代理变量，而不是来自“证据链是否闭合”的直接判断。

## 5. 缺陷定位

当前基线模型的主要缺陷是：

1. `formula_count_regex`、`table_count_regex`、`figure_count_regex` 等数量指标存在直接加分作用。
2. `model_keyword_count`、`algorithm_keyword_count`、`result_keyword_count`、`innovation_keyword_count` 等关键词计数会显著抬高方法、证据、逻辑和创新维度。
3. 公式是否解释变量、图表是否被正文分析、结果是否可追溯到模型、结论是否引用具体结果，目前没有形成强门控。
4. 对“堆砌式形式完整”的惩罚不足，导致 3-3 这类形式指标较高但题面先验为中等的论文被误判为优秀。

## 6. 审计结论

当前评分模型存在“数量指标过度奖励”问题，不能直接作为最终论文质量模型。旧规则评分应保留为 baseline，用于说明数量型自动评分的可解释性和局限性；后续主模型必须引入证据链完整性、公式图表有效性、结论可追溯性和反堆砌门控，降低单纯数量指标对最终得分的直接支配作用。
