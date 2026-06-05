# 后续任务链分析 ROUND 4

## 本轮完善内容

1. 新增 `OptionalLLMJudgeAgent` 可选复核接口，默认不调用外部 API，只做规则评分与多智能体融合评分的一致性复核。
2. 新增 `scripts/11_optional_llm_review.py`，输出 `outputs/tables/optional_llm_review.csv` 和 `reports/OPTIONAL_LLM_JUDGE.md`。
3. 新增 `scripts/12_prepare_submission.py`，自动生成提交目录、支撑材料 zip、AI 工具使用披露和提交清单。
4. 生成 `reports/AI_USAGE_DISCLOSURE.md` 和 `paper/AI工具使用详情说明.md`，满足竞赛细则中 AI 工具使用披露要求。
5. 生成 `submission/A题论文_数学建模论文智能评估系统.pdf`、`submission/A题论文_数学建模论文智能评估系统.docx` 和 `submission/A题支撑材料_zhongqingA.zip`。
6. 将第 11、12 步纳入 `scripts/09_run_all.py`，后续一键运行可完成从审题到提交包的全流程。

## 当前最终交付目录

`submission/` 是当前最接近提交状态的目录，包含：

- 论文 PDF 预览稿
- 可编辑 Word 稿
- 支撑材料 ZIP
- AI 工具使用详情说明
- 提交材料清单

## 当前仍需关注

1. 提交文件命名需要人工替换为真实队伍编号格式。
2. `main_with_figures.pdf` 是 Word 自动导出的预览 PDF，最终提交前仍建议打开 Word 检查排版。
3. OCR 候选 `附件1\25.pdf` 和 `附件2\2-8.pdf` 仍未 OCR。
4. AI 使用披露内容需要参赛队确认是否与实际使用过程一致。

## 下一轮建议任务链

1. P0：人工确认 `submission/SUBMISSION_MANIFEST.md` 中的文件是否齐全。
2. P0：将提交文件按队伍编号重命名，例如 `A2026xxxxx.pdf` 与 `A2026xxxxx材料.zip`。
3. P1：若安装 OCR 环境，补做 OCR 并重跑全流程。
4. P1：最终检查 AI 工具声明是否放在参考文献后或支撑材料中。

