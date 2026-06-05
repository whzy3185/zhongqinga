# 数学建模论文智能评估系统与多智能体优化方法

本工程面向 2026 年中青杯 A 题，按题面三问组织：

1. 附件 1：30 篇论文质量特征分析、指标体系构建、自动评分与五级分级。
2. 附件 2：10 篇同赛题论文的文本特征-质量关联、质量调整因子、预测模型和小样本稳定性。
3. 附件 3：3 篇中等质量论文的 AI 痕迹评估、逻辑断层识别、逐篇优化方案和优化后得分预测。

## 一键运行

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
```

## 重要输出

- `outputs/tables/features.csv`
- `outputs/tables/attachment1_quality_grades.csv`
- `outputs/tables/attachment2_feature_quality_relation.csv`
- `outputs/tables/attachment2_prediction_stability.csv`
- `outputs/tables/agent_scores.csv`
- `outputs/tables/optimized_weights.csv`
- `outputs/tables/attachment3_revision_plan.csv`
- `reports/PAPER_DRAFT.md`
- `paper/main.md`
- `paper/main.docx`
- `paper/main.tex`
- `paper/main_with_figures.docx`
- `paper/main_with_figures.pdf`
- `submission/A题支撑材料_zhongqingA.zip`
- `submission/SUBMISSION_MANIFEST.md`
- `reports/FINAL_QUALITY_AUDIT.md`
- `reports/TEAM_RENAME_GUIDE.md`

## 本文核心模型

- `M3-PaperJudge`：多维数学建模论文多智能体评估框架。
- `QAF`：质量调整因子。
- `LCRI`：逻辑断裂指数。
- `AIRisk`：AI 生成痕迹风险分。
- `AgentOpt`：网格搜索、遗传算法、模拟退火三算法权重优化。

## 可复现性

所有脚本统一使用随机种子 `20260604`。无真实专家分数时，机器学习模型使用规则评分或多智能体融合分作为弱标签，报告中不把弱标签当作真实评审结果。
