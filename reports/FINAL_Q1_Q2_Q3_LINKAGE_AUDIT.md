# 最终 Q1-Q2-Q3 继承关系审计

## 状态统计

{'PASS': 15}

## 审计明细

| check_item                                              | status   | detail                                  |
|:--------------------------------------------------------|:---------|:----------------------------------------|
| reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md                  | PASS     | exists                                  |
| reports/ATTACHMENT3_Q1_Q2_BASED_REVISION.md             | PASS     | exists                                  |
| outputs/tables/problem2_key_feature_weights.csv         | PASS     | exists                                  |
| outputs/tables/attachment3_gap_matrix.csv               | PASS     | exists                                  |
| outputs/tables/attachment3_revision_gain_from_q1_q2.csv | PASS     | exists                                  |
| 问题三章节明确引用问题一评价模型                        | PASS     | paper text checked                      |
| 问题三章节明确引用问题二关键特征权重                    | PASS     | paper text checked                      |
| 问题三不是孤立 AI 检测                                  | PASS     | paper text checked                      |
| 声明 AIRisk 不是违规判定                                | PASS     | paper text checked                      |
| 声明附件 3 是中等先验校准样本                           | PASS     | paper text checked                      |
| 给出 3-1、3-2、3-3 逐篇修改优先级                       | PASS     | paper text checked                      |
| 问题二关键特征数量为 5-8 个                             | PASS     | count=8                                 |
| 附件 3 短板矩阵覆盖 3 篇论文                            | PASS     | ['a3_3-1', 'a3_3-2', 'a3_3-3']          |
| 附件 3 收益预测覆盖 3 篇论文                            | PASS     | {'a3_3-1': 8, 'a3_3-2': 8, 'a3_3-3': 8} |
| 3-3 修改建议强调非数量堆砌                              | PASS     | check 3-3 revision action               |

## 附件 3 修改优先级摘要

| paper_id   | main_gap_from_q1   | key_feature_from_q2       | revision_action                                                                    |   total_predicted_gain |   after_score | after_grade   |   revision_priority_rank |
|:-----------|:-------------------|:--------------------------|:-----------------------------------------------------------------------------------|-----------------------:|--------------:|:--------------|-------------------------:|
| a3_3-1     | 结构完整性         | section_count             | 调整章节承接顺序，确保问题分析、模型建立、求解和结果分析连续。                     |                   8.01 |         67.27 | 中等          |                        1 |
| a3_3-1     | 结构完整性         | has_modeling              | 重写模型建立小节，使模型公式与题目目标、变量和约束一一对应。                       |                   8.01 |         67.27 | 中等          |                        2 |
| a3_3-1     | 结构完整性         | model_keyword_count       | 补充模型选择依据，建立假设-变量-目标函数-约束条件对应表。                          |                   8.01 |         67.27 | 中等          |                        3 |
| a3_3-2     | 结构完整性         | section_count             | 调整章节承接顺序，确保问题分析、模型建立、求解和结果分析连续。                     |                   5.06 |         65.3  | 中等          |                        1 |
| a3_3-2     | 结构完整性         | has_modeling              | 重写模型建立小节，使模型公式与题目目标、变量和约束一一对应。                       |                   5.06 |         65.3  | 中等          |                        2 |
| a3_3-2     | 结构完整性         | result_keyword_count      | 把结果关键词落到具体数值、表格、图形和结论句。                                     |                   5.06 |         65.3  | 中等          |                        3 |
| a3_3-3     | 结果支撑           | numeric_result_density    | 补充关键数值、误差指标和参数解释，增强结论可追溯性。                               |                   2.4  |         76.83 | 良好          |                        1 |
| a3_3-3     | 结果支撑           | sensitivity_keyword_count | 增加关键参数扰动、敏感性曲线和稳定性解释。                                         |                   2.4  |         76.83 | 良好          |                        2 |
| a3_3-3     | 结果支撑           | result_keyword_count      | 不再增加公式、图表或关键词数量，重点补充已有公式解释、图表正文解读和结论回溯依据。 |                   2.4  |         76.83 | 良好          |                        3 |
