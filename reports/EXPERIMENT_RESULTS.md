# 实验结果

## attachment1_quality_grades.csv
| paper_id   | file_name   | attachment   | topic   |   total_score | grade   |   structure_score |   logic_score |   method_score |   evidence_score |   expression_score |   innovation_score |
|:-----------|:------------|:-------------|:--------|--------------:|:--------|------------------:|--------------:|---------------:|-----------------:|-------------------:|-------------------:|
| a1_17      | 17.pdf      | attachment1  | B       |         90.94 | 优秀    |             76.88 |         92.57 |             91 |           100    |               86   |             100    |
| a1_28      | 28.pdf      | attachment1  | B       |         88.81 | 优秀    |             67.42 |         83.19 |            100 |           100    |               85   |              90    |
| a1_29      | 29.pdf      | attachment1  | B       |         86.82 | 优秀    |             76.88 |         82.27 |            100 |            85.12 |               85   |              86.88 |
| a1_10      | 10.pdf      | attachment1  | B       |         85.59 | 优秀    |             74.65 |         91.08 |            100 |            79    |               95   |              61    |
| a1_27      | 27.pdf      | attachment1  | A       |         85.46 | 优秀    |             60.62 |         87.5  |            100 |            87.25 |               85   |              88.75 |
| a1_25      | 25.pdf      | attachment1  | B       |         85.23 | 优秀    |             69.51 |         81.53 |             90 |            93.62 |               89.5 |              86.25 |
| a1_24      | 24.pdf      | attachment1  | B       |         84.25 | 良好    |             68.75 |         77.33 |            100 |            84.12 |               85   |              86.88 |
| a1_20      | 20.pdf      | attachment1  | B       |         83.09 | 良好    |             60.62 |         65.71 |            100 |            87.5  |               95   |              95    |
| a1_26      | 26.pdf      | attachment1  | A       |         79.6  | 良好    |             44.38 |         82.32 |             90 |           100    |               60   |              90    |
| a1_07      | 07.pdf      | attachment1  | A       |         79.26 | 良好    |             60.62 |         72.17 |             90 |            83    |               89   |              82.5  |
| a1_16      | 16.pdf      | attachment1  | B       |         78.77 | 良好    |             60.07 |         99.31 |             97 |            62.75 |               62   |              85    |
| a1_05      | 05.pdf      | attachment1  | A       |         78.62 | 良好    |             44.38 |         88.32 |             90 |            91.5  |               50   |             100    |

## attachment2_feature_quality_relation.csv
| feature                   |   spearman |    p_value |   abs_spearman |
|:--------------------------|-----------:|-----------:|---------------:|
| model_keyword_count       |   0.830303 | 0.00294023 |       0.830303 |
| algorithm_keyword_count   |   0.741645 | 0.0140752  |       0.741645 |
| has_modeling              |   0.710669 | 0.0212445  |       0.710669 |
| innovation_keyword_count  |   0.656491 | 0.0392233  |       0.656491 |
| result_keyword_count      |   0.636364 | 0.0479117  |       0.636364 |
| file_size                 |   0.6      | 0.066688   |       0.6      |
| section_count             |   0.577146 | 0.0806489  |       0.577146 |
| has_results               |   0.568535 | 0.0863612  |       0.568535 |
| numeric_result_density    |   0.563636 | 0.089724   |       0.563636 |
| sensitivity_keyword_count |   0.562462 | 0.0905423  |       0.562462 |
| table_density             |   0.521512 | 0.122111   |       0.521512 |
| table_count_regex         |   0.480057 | 0.160255   |       0.480057 |

## attachment2_prediction_stability.csv
| feature                   |   mean_spearman |   std_spearman |   selected_times |
|:--------------------------|----------------:|---------------:|-----------------:|
| model_keyword_count       |        0.822236 |      0.111727  |              140 |
| algorithm_keyword_count   |        0.791834 |      0.118423  |              109 |
| has_modeling              |        0.753286 |      0.0964405 |              103 |
| innovation_keyword_count  |        0.733963 |      0.0927793 |               76 |
| file_size                 |        0.757598 |      0.107566  |               73 |
| result_keyword_count      |        0.749407 |      0.105334  |               70 |
| has_results               |        0.75729  |      0.0961906 |               63 |
| sensitivity_keyword_count |        0.75254  |      0.104309  |               62 |
| numeric_result_density    |        0.733038 |      0.115347  |               58 |
| section_count             |        0.745226 |      0.116291  |               54 |
| table_count_regex         |        0.716339 |      0.275114  |               42 |
| table_density             |        0.72536  |      0.119103  |               41 |

## optimized_weights.csv
| method   |   objective |   mean_score |   std_score |   StructureAgent |   LogicAgent |   MethodAgent |   EvidenceAgent |   IntegrityAgent |
|:---------|------------:|-------------:|------------:|-----------------:|-------------:|--------------:|----------------:|-----------------:|
| ga       |     38.6741 |      69.619  |     13.7831 |         0.152003 |    0.0519204 |      0.13375  |            0.45 |         0.212328 |
| sa       |     38.6501 |      69.6018 |     13.8655 |         0.132061 |    0.0518494 |      0.129308 |            0.45 |         0.236782 |
| grid     |     38.6309 |      68.603  |     13.9474 |         0.15     |    0.05      |      0.1      |            0.45 |         0.25     |

## attachment3_revision_plan.csv
| paper_id   | file_name   | given_grade_prior   |   model_raw_before_score | model_raw_before_grade   |   before_score | before_grade   |   ai_trace_score | ai_trace_level   |   logic_gap_count |   predicted_gain |   after_score_pred | after_grade_pred   | revision_suggestions                                                                                                               |
|:-----------|:------------|:--------------------|-------------------------:|:-------------------------|---------------:|:---------------|-----------------:|:-----------------|------------------:|-----------------:|-------------------:|:-------------------|:-----------------------------------------------------------------------------------------------------------------------------------|
| a3_3-1     | 3-1.pdf     | 中等                |                    71.22 | 中等                     |          71.22 | 中等           |             9.11 | 低               |                 1 |                3 |              74.22 | 中等               | 新增符号说明表，统一变量、参数、单位和取值范围。                                                                                   |
| a3_3-2     | 3-2.pdf     | 中等                |                    74.35 | 中等                     |          74.35 | 中等           |            82.6  | 高               |                 1 |                5 |              79.35 | 良好               | 补充模型假设表，逐条说明假设对应的问题条件、变量和约束。；压缩模板化表述，保留关键交互记录和人工修改说明，降低未披露 AI 使用风险。 |
| a3_3-3     | 3-3.pdf     | 中等                |                    89.94 | 优秀                     |          74.5  | 中等           |           100    | 高               |                 0 |                2 |              76.5  | 良好               | 压缩模板化表述，保留关键交互记录和人工修改说明，降低未披露 AI 使用风险。                                                           |
