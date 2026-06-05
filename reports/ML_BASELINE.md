# 弱监督机器学习与附件2关联分析

题面未提供专家评分，因此本阶段以规则评分作为弱质量标签。所有 MAE、RMSE 和 Spearman 仅衡量模型对弱标签的拟合与稳定性，不代表真实专家评分准确率。

## 弱监督预测指标

| model                     | cv    |     mae |    rmse |   spearman |   sample_size | label_type      |
|:--------------------------|:------|--------:|--------:|-----------:|--------------:|:----------------|
| Ridge                     | KFold | 7.6234  | 9.66423 |   0.79553  |            43 | weak_rule_score |
| RandomForestRegressor     | KFold | 5.95603 | 7.54035 |   0.807158 |            43 | weak_rule_score |
| GradientBoostingRegressor | KFold | 5.47915 | 6.90962 |   0.751284 |            43 | weak_rule_score |

## 附件2关键特征相关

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

## Bootstrap 稳定性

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
