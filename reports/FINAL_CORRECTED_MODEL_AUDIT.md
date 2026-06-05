# 最终修正模型审计报告

## 结论

审计状态统计：{'PASS': 11}

`a3_3-3` 已保留原始规则模型的 89.94 分优秀误判记录，同时在修正模型中降为 74.43 分、中等。这说明本轮修正没有用后处理掩盖 baseline 问题，而是新增了有效性门控、反堆砌门控和先验冲突审计。

## 明细

| item                                    | status   | detail                                                                   |
|:----------------------------------------|:---------|:-------------------------------------------------------------------------|
| 3-3 final not excellent                 | PASS     | corrected_score=74.43, corrected_grade=中等                              |
| 3-3 raw misjudgment retained            | PASS     | raw_score=89.94, raw_grade=优秀                                          |
| attachment3 corrected revision columns  | PASS     | missing=[]                                                               |
| corrected scorer has validity gate      | PASS     | source contains validity gate, stacking gate and corrected score         |
| paper critiques quantity indicators     | PASS     | D:\zhongqingA\A_paper_eval_system\reports\PAPER_DRAFT_CORRECTED_MODEL.md |
| corrected paper generated               | PASS     | paper/main_corrected_model.md and .docx                                  |
| baseline retained                       | PASS     | rule_scores.csv and agent_scores.csv retained                            |
| AIRisk is not misconduct judgment       | PASS     | AIRisk disclosure present                                                |
| attachment3 as prior calibration sample | PASS     | attachment3 prior statement present                                      |
| corrected figures generated             | PASS     | missing=[]                                                               |
| 3-3 prior conflict flag                 | PASS     | prior_conflict_flag=1, corrected_before_grade=中等                       |
