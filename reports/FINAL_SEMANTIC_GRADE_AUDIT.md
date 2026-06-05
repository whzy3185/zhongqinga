# 最终等级语义校准审计

## 状态统计

{'PASS': 16}

## 最终选择

- 方法：C_quantile_threshold_hybrid(counts=(3, 6, 9, 8, 4))
- 目标函数值：0.0
- Spearman：1.0000
- 平均分数变化：0.0000
- 最大分数变化：0.0000

## 审计明细

| check_item                                                    | status   | detail                                                    |
|:--------------------------------------------------------------|:---------|:----------------------------------------------------------|
| outputs/tables/problem1_semantic_calibration_candidates.csv   | PASS     | exists                                                    |
| outputs/tables/attachment1_problem1_semantic_final_grades.csv | PASS     | exists                                                    |
| outputs/tables/problem1_semantic_grade_comparison.csv         | PASS     | exists                                                    |
| outputs/tables/problem1_semantic_grade_centers.csv            | PASS     | exists                                                    |
| reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md                | PASS     | exists                                                    |
| 是否优秀数量在 3-5                                            | PASS     | {'优秀': 3, '良好': 6, '中等': 9, '及格': 8, '不及格': 4} |
| 是否不及格数量在 2-4                                          | PASS     | {'优秀': 3, '良好': 6, '中等': 9, '及格': 8, '不及格': 4} |
| 是否及格数量不少于 3                                          | PASS     | {'优秀': 3, '良好': 6, '中等': 9, '及格': 8, '不及格': 4} |
| 是否优秀中心不低于 83                                         | PASS     | excellent_center=84.7700                                  |
| semantic_final_score 与 S_p1_final Spearman >= 0.95           | PASS     | Spearman=1.0000                                           |
| 平均分数变化小于 5                                            | PASS     | mean_abs_change=0.0000                                    |
| 最大分数变化小于 10                                           | PASS     | max_abs_change=0.0000                                     |
| 没有使用附件 3 prior_conflict_flag                            | PASS     | [0]                                                       |
| a3_3-3 在 corrected model 中仍不为优秀                        | PASS     | corrected_grade=中等, score=74.43                         |
| 没有把分位数分级伪装成奖项比例                                | PASS     | paper semantic section checked                            |
| 论文解释 KMeans 的优秀不等于绝对优秀                          | PASS     | paper semantic section checked                            |

## 候选方法比较

| method                                              |   excellent_count |   good_count |   medium_count |   pass_count |   fail_count |   excellent_center |   good_center |   medium_center |   pass_center |   fail_center |   spearman_with_p1_final |   mean_abs_score_change |   max_abs_score_change |   distribution_penalty |   semantic_penalty |   rank_penalty |   change_penalty |   total_objective | selected   |
|:----------------------------------------------------|------------------:|-------------:|---------------:|-------------:|-------------:|-------------------:|--------------:|----------------:|--------------:|--------------:|-------------------------:|------------------------:|-----------------------:|-----------------------:|-------------------:|---------------:|-----------------:|------------------:|:-----------|
| C_quantile_threshold_hybrid(counts=(3, 6, 9, 8, 4)) |                 3 |            6 |              9 |            8 |            4 |            84.77   |       77.65   |         70.6389 |       59.57   |       39.2375 |                        1 |                  0      |                 0      |                 0      |             0      |              0 |                0 |          0        | True       |
| B_score_semantic_grid(a=1.050,b=0.0,c=0.0,d=0.0)    |                 4 |            9 |              7 |            7 |            3 |            88.0766 |       78.7022 |         70.497  |       61.122  |       35.6615 |                        1 |                  3.3158 |                 4.3015 |                 0      |             0      |              0 |                0 |          0        | False      |
| A_constrained_cluster                               |                 4 |            8 |             13 |            3 |            2 |            83.8825 |       73.5375 |         64.9315 |       54.7167 |       28.69   |                        1 |                  0      |                 0      |                 0.1818 |             0.3629 |              0 |                0 |          0.172494 | False      |
| D_jenks_natural_breaks_with_semantic_caps           |                 4 |            8 |             13 |            3 |            2 |            83.8825 |       73.5375 |         64.9315 |       54.7167 |       28.69   |                        1 |                  0      |                 0      |                 0.1818 |             0.3629 |              0 |                0 |          0.172494 | False      |

## 等级中心

| semantic_final_grade   |   paper_count |   p1_final_score_mean |   semantic_final_score_mean |   semantic_final_score_min |   semantic_final_score_max |   semantic_final_score_std |
|:-----------------------|--------------:|----------------------:|----------------------------:|---------------------------:|---------------------------:|---------------------------:|
| 优秀                   |             3 |               84.77   |                     84.77   |                      83.69 |                      86.03 |                     0.9637 |
| 良好                   |             6 |               77.65   |                     77.65   |                      74    |                      81.22 |                     2.4336 |
| 中等                   |             9 |               70.6389 |                     70.6389 |                      65.69 |                      72.86 |                     2.2168 |
| 及格                   |             8 |               59.57   |                     59.57   |                      56.55 |                      62.07 |                     2.0827 |
| 不及格                 |             4 |               39.2375 |                     39.2375 |                      27.02 |                      55.06 |                    11.2498 |
