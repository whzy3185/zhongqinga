# Word 格式审计报告

## 依据

根据题面读取报告和中青杯论文模板，当前 Word 装配遵循以下格式：

- 摘要页作为第一页。
- 不生成目录。
- 论文题目：黑体三号，居中。
- 摘要标题：居中。
- 一级标题：四号黑体，居中。
- 二级、三级标题：小四号黑体，左对齐。
- 正文：小四号宋体，1.25 倍行距。
- 页面：A4，四边距约 2.5 cm。
- 页脚：居中页码。
- 参考文献后保留 AI 工具使用详情说明。
- 论文命名最终仍需按真实队伍编号执行 `python scripts\14_rename_submission.py A202600001`。

## 当前输出

- Excel 表格工作簿：`paper/tables/main_corrected_model_tables.xlsx`
- Excel 表格版 Word：`paper/main_with_excel_tables.docx`
- Excel 表格版 PDF：`paper/main_with_excel_tables.pdf`
- 提交目录 Word：`submission/A题论文_数学建模论文智能评估系统.docx`
- 提交目录 PDF：`submission/A题论文_数学建模论文智能评估系统.pdf`

## 自动检查结果

- 页数：23 页。
- Markdown 表格重制为 Excel 表格：8 张。
- Word 插入图片：12 张。
- Word 目录数量：0。
- 页边距：约 2.5 cm。
- 正文行距：1.25 倍。

## 说明

题面表述为“正文尽量控制在 20 页以内”，本轮按用户要求保留完整图片数量，因此最终 PDF 为 23 页。若提交前需要严格压缩页数，建议人工在 Word 中压缩图片高度、缩小长表格字号或将部分图表移入附录。
