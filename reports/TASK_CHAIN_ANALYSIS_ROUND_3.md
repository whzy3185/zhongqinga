# 后续任务链分析 ROUND 3

## 本轮完善内容

1. 检查本机环境，确认 Word COM 可用，Pandoc/Tesseract/OCR 不可用。
2. 新增 `scripts/10_build_word_report.py`，用 Word 自动化生成带核心图表的可编辑 Word 装配稿。
3. 生成 `paper/main_with_figures.docx`，自动插入 16 张核心图。
4. 通过 Word 自动导出 `paper/main_with_figures.pdf`，当前 PDF 共 20 页。
5. 生成 `reports/WORD_ASSEMBLY_GUIDE.md`，记录图表编号、图表文件和人工微调建议。
6. 将第 10 步纳入 `scripts/09_run_all.py`，后续一键运行会同时生成带图 Word 和 PDF。

## 当前最终交付优先级

1. 最终排版优先使用：`paper/main_with_figures.docx`。
2. 快速预览优先使用：`paper/main_with_figures.pdf`。
3. 若需要纯文本继续改写，使用：`paper/main.md` 或 `reports/PAPER_DRAFT.md`。
4. 若需要 LaTeX 路线，使用：`paper/main.tex`。

## 仍需人工处理

1. Word 模板套版：按竞赛模板微调摘要页、页码、页眉页脚和行距。
2. 图表位置：自动插入图表已完成，但分页和图表前后间距仍建议人工检查。
3. OCR：`附件1\25.pdf` 与 `附件2\2-8.pdf` 仍需 OCR 环境才能复核。
4. 最终提交：建议以 `main_with_figures.docx` 为基础导出最终 PDF。

## 下一轮建议任务链

1. P0：人工打开 `paper/main_with_figures.docx`，检查 16 张图是否分页合理。
2. P0：根据竞赛模板删除或压缩过长附录，确保正文篇幅符合要求。
3. P1：如能安装 OCR，补充扫描 PDF 的 OCR 结果并重跑全流程。
4. P2：加入可选 LLMJudgeAgent 作为复核解释模块，但保持本地规则评分为主。

