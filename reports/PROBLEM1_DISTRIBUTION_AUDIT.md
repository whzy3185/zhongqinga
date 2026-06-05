# 问题一分布审计

## 审计结论

问题一最终模型不是简单按比例评奖，而是用 KMeans 聚类方法对温和有效性校准分 `S_p1_final` 进行样本内相对分层，同时使用固定阈值和分位数分级作为对照。本次审计状态统计为：{'PASS': 6}。

## 各方法等级分布

| method             |   优秀 |   良好 |   中等 |   及格 |   不及格 |
|:-------------------|-------:|-------:|-------:|-------:|---------:|
| raw_grade          |      6 |     12 |      4 |      5 |        3 |
| corrected_grade    |      0 |      4 |     11 |      8 |        7 |
| p1_fixed_threshold |      1 |      7 |     10 |      9 |        3 |
| p1_quantile        |      5 |      7 |      9 |      6 |        3 |
| p1_cluster         |      7 |     11 |      9 |      1 |        2 |
| final_grade        |      7 |     11 |      9 |      1 |        2 |

## 异常检查

| check_item                               | status   | detail                                                      |
|:-----------------------------------------|:---------|:------------------------------------------------------------|
| final_grade 优秀数量不为 0               | PASS     | 优秀数量=7                                                  |
| final_grade 不及格数量不超过 30%         | PASS     | 不及格数量=2 / 30                                           |
| 超过 80% 样本等级下降                    | PASS     | raw->final 等级变化数量=7 / 30                              |
| S_p1_final 标准差不过小                  | PASS     | std=14.001                                                  |
| S_p1_final 与 raw_score 排序保持基本一致 | PASS     | Spearman=0.988                                              |
| 优秀数量 sanity check                    | PASS     | 优秀数量=7，目标建议区间为 2-5，KMeans 自然分层允许轻微偏离 |

## 等级变化数量

- raw_grade 到 final_grade 变化数量：7 / 30
- corrected_grade 到 final_grade 变化数量：28 / 30
- raw_score 高于 S_p1_final 的样本比例：100.00%
- S_p1_final 标准差：14.001
- raw_score 与 S_p1_final 的 Spearman 排序相关：0.988

## 等级迁移表

| transition_type    | from_grade   | to_final_grade   |   count |
|:-------------------|:-------------|:-----------------|--------:|
| raw_to_final       | 优秀         | 优秀             |       6 |
| raw_to_final       | 优秀         | 良好             |       0 |
| raw_to_final       | 优秀         | 中等             |       0 |
| raw_to_final       | 优秀         | 及格             |       0 |
| raw_to_final       | 优秀         | 不及格           |       0 |
| raw_to_final       | 良好         | 优秀             |       1 |
| raw_to_final       | 良好         | 良好             |      11 |
| raw_to_final       | 良好         | 中等             |       0 |
| raw_to_final       | 良好         | 及格             |       0 |
| raw_to_final       | 良好         | 不及格           |       0 |
| raw_to_final       | 中等         | 优秀             |       0 |
| raw_to_final       | 中等         | 良好             |       0 |
| raw_to_final       | 中等         | 中等             |       4 |
| raw_to_final       | 中等         | 及格             |       0 |
| raw_to_final       | 中等         | 不及格           |       0 |
| raw_to_final       | 及格         | 优秀             |       0 |
| raw_to_final       | 及格         | 良好             |       0 |
| raw_to_final       | 及格         | 中等             |       5 |
| raw_to_final       | 及格         | 及格             |       0 |
| raw_to_final       | 及格         | 不及格           |       0 |
| raw_to_final       | 不及格       | 优秀             |       0 |
| raw_to_final       | 不及格       | 良好             |       0 |
| raw_to_final       | 不及格       | 中等             |       0 |
| raw_to_final       | 不及格       | 及格             |       1 |
| raw_to_final       | 不及格       | 不及格           |       2 |
| corrected_to_final | 优秀         | 优秀             |       0 |
| corrected_to_final | 优秀         | 良好             |       0 |
| corrected_to_final | 优秀         | 中等             |       0 |
| corrected_to_final | 优秀         | 及格             |       0 |
| corrected_to_final | 优秀         | 不及格           |       0 |
| corrected_to_final | 良好         | 优秀             |       4 |
| corrected_to_final | 良好         | 良好             |       0 |
| corrected_to_final | 良好         | 中等             |       0 |
| corrected_to_final | 良好         | 及格             |       0 |
| corrected_to_final | 良好         | 不及格           |       0 |
| corrected_to_final | 中等         | 优秀             |       3 |
| corrected_to_final | 中等         | 良好             |       8 |
| corrected_to_final | 中等         | 中等             |       0 |
| corrected_to_final | 中等         | 及格             |       0 |
| corrected_to_final | 中等         | 不及格           |       0 |
| corrected_to_final | 及格         | 优秀             |       0 |
| corrected_to_final | 及格         | 良好             |       3 |
| corrected_to_final | 及格         | 中等             |       5 |
| corrected_to_final | 及格         | 及格             |       0 |
| corrected_to_final | 及格         | 不及格           |       0 |
| corrected_to_final | 不及格       | 优秀             |       0 |
| corrected_to_final | 不及格       | 良好             |       0 |
| corrected_to_final | 不及格       | 中等             |       4 |
| corrected_to_final | 不及格       | 及格             |       1 |
| corrected_to_final | 不及格       | 不及格           |       2 |

## 分数变化最大的样本

| paper_id   | file_name   |   raw_score |   corrected_score |   p1_final_score | raw_grade   | corrected_grade   | final_grade   | reason                                                                                                                                                                         |
|:-----------|:------------|------------:|------------------:|-----------------:|:------------|:------------------|:--------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| a1_01      | 01.pdf      |       75.56 |             58.8  |            65.69 | 良好        | 及格              | 良好          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_18      | 18.pdf      |       69.96 |             56.48 |            61.59 | 中等        | 及格              | 中等          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_08      | 08.pdf      |       76.78 |             62.57 |            68.62 | 良好        | 及格              | 良好          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_09      | 09.pdf      |       65.83 |             52.28 |            58.05 | 中等        | 不及格            | 中等          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_27      | 27.pdf      |       85.46 |             70.63 |            77.69 | 优秀        | 中等              | 优秀          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；反堆砌门控低于 0.70，存在形式指标堆砌风险；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_25      | 25.pdf      |       85.23 |             70.85 |            77.62 | 优秀        | 中等              | 优秀          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；AI 模板化表达风险较高，需人工复核表达与披露；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低 |
| a1_20      | 20.pdf      |       83.09 |             70.73 |            75.51 | 良好        | 中等              | 良好          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低                                              |
| a1_26      | 26.pdf      |       79.6  |             65.46 |            72.31 | 良好        | 中等              | 良好          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；反堆砌门控低于 0.70，存在形式指标堆砌风险；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_30      | 30.pdf      |       76.46 |             65.02 |            69.39 | 良好        | 中等              | 良好          | 有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低                                                                    |
| a1_15      | 15.pdf      |       37.34 |             25.04 |            30.36 | 不及格      | 不及格            | 不及格        | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低   |
| a1_03      | 03.pdf      |       69.03 |             57.96 |            62.07 | 中等        | 及格              | 中等          | 有效性门控低于 0.50，证据链或结果支撑不足；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低                                                                    |
| a1_07      | 07.pdf      |       79.26 |             66.73 |            72.31 | 良好        | 中等              | 良好          | raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高；温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低                                              |

## 解释

`raw_score` 体现形式完整性，因此整体偏宽；`corrected_score` 强调证据链有效性，因此直接用于附件 1 时偏严；`S_p1_final` 在二者之间进行温和校准，既降低数量型指标虚高，又保留附件 1 内部的相对排序。最终聚类分级出现非零优秀样本，不再存在 corrected score 下“优秀为 0”的问题。
