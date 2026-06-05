# 方法设计

本文方法主线为 M3-PaperJudge：PDF 结构化解析、多维指标体系、多智能体评分和权重优化。核心子模型包括：

| 模型 | 全称 | 用途 | 参考依据 |
|---|---|---|---|
| M3-PaperJudge | Multi-dimensional Mathematical-modeling Multi-agent Paper Judge | 总体评分框架 | AES、LLM-as-a-Judge、多指标评价 |
| QAF | Quality Adjustment Factor | 附件 2 质量预测调整 | 小样本弱监督回归、竞赛格式规范 |
| LCRI | Logic Chain Rupture Index | 识别逻辑断层 | 数学建模论文问题-模型-结果链路 |
| AIRisk | AI Trace Risk Score | 识别 AI 辅助痕迹风险 | AI 文本检测研究与竞赛披露规则 |
| AgentOpt | Agent Weight Optimization | 多 Agent 权重优化 | 网格搜索、遗传算法、模拟退火 |

## 评分闭环

1. PDF 解析得到文本、页数、章节、图表、公式和参考文献线索。
2. 特征抽取器生成结构特征、数学特征、逻辑特征、实验特征和诚信风险特征。
3. 规则模型给出六维分数和综合分。
4. 五个 Agent 从结构、逻辑、方法、证据和诚信角度独立评分。
5. AgentOpt 优化融合权重，并输出分歧复核建议。
6. 附件 2 使用弱标签分析关键特征与稳定性。
7. 附件 3 使用 AIRisk 与 LCRI 生成逐篇修改方案。
