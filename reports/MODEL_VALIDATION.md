# 模型验证

1. 可复现性验证：`python scripts\09_run_all.py` 已完成一键运行。
2. 范围验证：附件 1、附件 2、附件 3 均进入解析、特征和结果表。
3. 弱监督验证：附件 2 使用 LOOCV 与 Bootstrap 稳定性，不报告真实专家准确率。
4. 一致性验证：多 Agent 输出 `agent_std` 和 `agent_max_gap`，分歧过大样本触发复核建议。
5. 局限验证：OCR 候选 PDF 已在 `ASSUMPTIONS.md` 与 `REPRODUCIBILITY.md` 标记。
