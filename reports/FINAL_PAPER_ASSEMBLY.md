# 最终论文装配报告

## 已生成文件

| 文件 | 用途 |
|---|---|
| `paper/main_with_figures.docx` | 推荐最终人工排版基础稿，已自动插入核心图 |
| `paper/main_with_figures.pdf` | Word 自动导出的预览 PDF |
| `paper/main.docx` | 不含自动插图的可编辑基础稿 |
| `paper/main.md` | Markdown 初稿 |
| `paper/main.tex` | LaTeX 初稿 |
| `reports/PAPER_DRAFT.md` | 报告版论文草稿 |
| `submission/A题论文_数学建模论文智能评估系统.pdf` | 推荐提交前预览 PDF |
| `submission/A题支撑材料_zhongqingA.zip` | 支撑材料压缩包 |
| `submission/AI工具使用详情说明.md` | AI 工具使用披露 |

## 图表装配

已自动插入 16 张图，编号和文件见 `reports/WORD_ASSEMBLY_GUIDE.md`。

核心图包括：

- 系统总体架构图
- 附件论文页数、字数、章节覆盖率分布
- 附件 1 总分柱状图与五级等级分布
- 各维度得分箱线图
- 弱监督模型特征重要性
- 多智能体流程、相关性热力图和分歧热力图
- 权重优化对比与收敛曲线
- 附件 3 优化前后得分对比

## 当前可复现状态

- 一键运行：`python scripts\09_run_all.py`
- 单元测试：`python -m unittest discover -s tests`
- OCR 候选：`附件1\25.pdf`、`附件2\2-8.pdf`

## 人工最终处理

1. 用竞赛论文模板调整 `main_with_figures.docx` 的页眉页脚、页码和字体。
2. 检查图表分页与题注位置。
3. 删除不需要的中间说明或附录摘要。
4. 从 Word 导出最终提交 PDF。
5. 将 `submission/` 中的文件按真实队伍编号重命名。
