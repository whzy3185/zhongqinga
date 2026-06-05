# 最终问题一审计

## 状态统计

{'PASS': 19}

## 最终等级分布

{'良好': 11, '中等': 9, '优秀': 7, '不及格': 2, '及格': 1}

## 明细

| check_item                                                 | status   | detail                                                                                                                     |
|:-----------------------------------------------------------|:---------|:---------------------------------------------------------------------------------------------------------------------------|
| outputs/tables/problem1_final_scores.csv                   | PASS     | exists                                                                                                                     |
| outputs/tables/attachment1_problem1_final_grades.csv       | PASS     | exists                                                                                                                     |
| outputs/tables/problem1_score_comparison.csv               | PASS     | exists                                                                                                                     |
| outputs/tables/problem1_grade_methods_comparison.csv       | PASS     | exists                                                                                                                     |
| outputs/tables/problem1_grade_transition.csv               | PASS     | exists                                                                                                                     |
| reports/PROBLEM1_FINAL_SCORING_MODEL.md                    | PASS     | exists                                                                                                                     |
| reports/PROBLEM1_DISTRIBUTION_AUDIT.md                     | PASS     | exists                                                                                                                     |
| 三种分级方法对比字段完整                                   | PASS     | paper_id,file_name,raw_score,corrected_score,p1_final_score,fixed_threshold_grade,quantile_grade,cluster_grade,final_grade |
| final_grade 中优秀数量不为 0                               | PASS     | 优秀=7                                                                                                                     |
| final_grade 中不及格数量不超过 30%                         | PASS     | 不及格=2/30                                                                                                                |
| 附件 1 未使用 prior_conflict_flag                          | PASS     | [0]                                                                                                                        |
| 论文解释 raw_score 局限                                    | PASS     | paper text checked                                                                                                         |
| 论文解释 corrected_score 局限                              | PASS     | paper text checked                                                                                                         |
| 论文使用 S_p1_final 作为问题一主结果                       | PASS     | paper text checked                                                                                                         |
| outputs/figures/problem1_raw_corrected_final_scores.png    | PASS     | exists                                                                                                                     |
| outputs/figures/problem1_grade_distribution_comparison.png | PASS     | exists                                                                                                                     |
| outputs/figures/problem1_cluster_grade_distribution.png    | PASS     | exists                                                                                                                     |
| outputs/figures/problem1_score_rank_comparison.png         | PASS     | exists                                                                                                                     |
| WORK_CONTINUATION.md 已更新本轮问题一                      | PASS     | check S_p1_final section                                                                                                   |
