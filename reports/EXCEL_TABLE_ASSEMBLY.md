# Excel 表格重制与 Word 插入报告

- 表格数量：8
- Excel 工作簿：`paper\tables\main_corrected_model_tables.xlsx`
- Word 输出：`paper\main_with_excel_tables.docx`
- PDF 输出：`paper\main_with_excel_tables.pdf`
- 格式依据：论文模板要求题目黑体三号居中，摘要居中，一级标题四号黑体居中，二级/三级标题小四黑体左对齐，正文小四宋体，1.25 倍行距；摘要页作为第一页，不生成目录；参考文献后保留 AI 工具使用说明。

## 说明

本文档从 `paper/main_corrected_model.md` 抽取所有 Markdown 表格，逐表写入 Excel 工作簿并统一设置表头底色、边框、自动列宽和自动换行；Word 装配时从 Excel 表格区域复制并通过 `PasteExcelTable` 插入，保证表格版式比直接 Markdown 转 Word 更稳定。

如需二次微调表格内容，请优先编辑 Excel 工作簿后重新运行本脚本。