# 后续任务链分析 ROUND 1

## 本轮完成目标

1. 建立 `M3-PaperJudge` 工程闭环：PDF 审计、结构解析、特征工程、规则评分、多智能体评分、权重优化、附件 2 关联建模、附件 3 修订建议、图表与论文初稿。
2. 将题面三问固定到工程输出，避免把附件误用为训练/测试标签。
3. 明确弱监督边界：无专家评分时，规则分和多 Agent 融合分只作为弱标签。
4. 引入鲜明模型主线：`M3-PaperJudge`、`QAF`、`LCRI`、`AIRisk`。

## 发现的风险

1. `附件1\25.pdf` 和 `附件2\2-8.pdf` 普通文本抽取失败，需要 OCR 复核。
2. 附件 1 混有 A/B/C 不同赛题，跨赛题分级需在论文中解释为综合论文质量分级，而非同赛题排名。
3. 附件 2 只有 10 篇，小样本预测应重点报告稳定性，不能夸大泛化能力。
4. AI 痕迹检测只能作为风险提示，不能作为违规判定。

## 下一轮完善链

1. P0：人工复核 `reports/PAPER_DRAFT.md` 是否完全覆盖三问，并微调摘要与结论措辞。
2. P0：检查 `outputs/tables/attachment1_quality_grades.csv` 的五级分布是否合理，必要时微调规则权重。
3. P1：对 OCR 候选 PDF 使用 OCR 工具重跑解析，比较评分变化。
4. P1：把 `paper/main.md` 套入 Word 模板，统一图表编号和参考文献格式。
5. P1：在论文中突出近年文献支撑：自动作文评分 AES、LLM-as-a-Judge、AI 文本检测可靠性和多智能体评审。
6. P2：若允许外部 API，可加入可选 LLMJudgeAgent，但不得替代本地规则评分。

## 下一步命令

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
```
