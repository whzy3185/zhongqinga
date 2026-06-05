# 后续任务链分析 ROUND 5

## 本轮完善内容

1. 将 AI 工具使用声明写入论文正文，位置在参考文献之后、附录之前，满足竞赛细则中“使用 AI 工具需声明”的要求。
2. 在参考文献中增加 OpenAI Codex 工具条目，和支撑材料中的 AI 工具使用详情说明保持一致。
3. 新增 `scripts/13_final_quality_audit.py`，自动检查关键文件、PDF 页数、支撑材料 ZIP、附件结果行数、附件 3 中等先验和可选 LLM 外部 API 状态。
4. 新增 `reports/FINAL_QUALITY_AUDIT.md` 和 `outputs/tables/final_quality_audit.csv`。
5. 新增 `scripts/14_rename_submission.py` 和 `reports/TEAM_RENAME_GUIDE.md`，用于按真实队伍编号生成正式命名文件。
6. 将第 13、14 步纳入 `scripts/09_run_all.py`。第 14 步默认只生成指南，不会使用假队伍编号改名。

## 当前质量审计预期

- `PASS`：关键文件存在、PDF 页数合理、ZIP 内容完整、43 篇论文结果完整、附件 3 按中等先验校准、可选 LLM 未调用外部 API。
- `WARN`：OCR 候选仍存在，即 `附件1\25.pdf` 与 `附件2\2-8.pdf`。
- `FAIL`：不应出现；若出现，应先查看 `reports/FINAL_QUALITY_AUDIT.md`。

## 最终提交前仍需人工处理

1. 使用真实队伍编号运行：`python scripts\14_rename_submission.py A2026xxxxx`。
2. 把生成的 `A2026xxxxx.pdf` 与 `A2026xxxxx材料.zip` 作为最终命名文件。
3. 打开 Word 检查图表分页和模板格式。
4. 确认 AI 工具使用详情说明与参赛队实际使用情况一致。

