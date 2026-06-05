# 可选 LLMJudgeAgent 复核说明

本模块仅提供可选 LLM 评审接口和本地一致性复核，不调用任何外部 API。默认结论来自规则评分与多智能体融合评分的差异，用于定位需要人工复核的样本。

## 设计原则

- 本地规则评分和多 Agent 评分是主评分来源。
- LLMJudgeAgent 只可作为解释增强或复核建议。
- 若未来启用外部 LLM API，必须记录模型、版本、提示词、调用日期、采纳内容和人工修改情况。

## 复核结果预览

| paper_id   | agent                 | enabled   | provider   | model   |   rule_total_score |   agent_weighted_score |   score_gap | review_risk   | conclusion                                               | external_api_called   |
|:-----------|:----------------------|:----------|:-----------|:--------|-------------------:|-----------------------:|------------:|:--------------|:---------------------------------------------------------|:----------------------|
| a1_01      | OptionalLLMJudgeAgent | False     | disabled   | none    |              75.56 |                  75.59 |        0.03 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_02      | OptionalLLMJudgeAgent | False     | disabled   | none    |              61.42 |                  59.64 |        1.78 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_03      | OptionalLLMJudgeAgent | False     | disabled   | none    |              69.03 |                  67.84 |        1.19 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_04      | OptionalLLMJudgeAgent | False     | disabled   | none    |              62.9  |                  61.96 |        0.94 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_05      | OptionalLLMJudgeAgent | False     | disabled   | none    |              78.62 |                  76.33 |        2.29 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_06      | OptionalLLMJudgeAgent | False     | disabled   | none    |              78.51 |                  76.81 |        1.7  | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_07      | OptionalLLMJudgeAgent | False     | disabled   | none    |              79.26 |                  76.75 |        2.51 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_08      | OptionalLLMJudgeAgent | False     | disabled   | none    |              76.78 |                  73.14 |        3.64 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_09      | OptionalLLMJudgeAgent | False     | disabled   | none    |              65.83 |                  63.26 |        2.57 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_10      | OptionalLLMJudgeAgent | False     | disabled   | none    |              85.59 |                  84.98 |        0.61 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_11      | OptionalLLMJudgeAgent | False     | disabled   | none    |              77.57 |                  75.99 |        1.58 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_12      | OptionalLLMJudgeAgent | False     | disabled   | none    |              50.84 |                  49.82 |        1.02 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_13      | OptionalLLMJudgeAgent | False     | disabled   | none    |              61.46 |                  60.57 |        0.89 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_14      | OptionalLLMJudgeAgent | False     | disabled   | none    |              77.93 |                  75.26 |        2.67 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_15      | OptionalLLMJudgeAgent | False     | disabled   | none    |              37.34 |                  34.7  |        2.64 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_16      | OptionalLLMJudgeAgent | False     | disabled   | none    |              78.77 |                  77.82 |        0.95 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_17      | OptionalLLMJudgeAgent | False     | disabled   | none    |              90.94 |                  87.92 |        3.02 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_18      | OptionalLLMJudgeAgent | False     | disabled   | none    |              69.96 |                  68.86 |        1.1  | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_19      | OptionalLLMJudgeAgent | False     | disabled   | none    |              61.61 |                  60.97 |        0.64 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |
| a1_20      | OptionalLLMJudgeAgent | False     | disabled   | none    |              83.09 |                  81.74 |        1.35 | 低            | 规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。 | False                 |