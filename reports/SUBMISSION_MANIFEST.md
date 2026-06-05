# 提交材料清单

## 推荐提交文件

| 文件 | 说明 |
|---|---|
| `A题论文_数学建模论文智能评估系统.pdf` | 最终论文 PDF 预览稿，优先使用 Excel 表格版 |
| `A题论文_数学建模论文智能评估系统.docx` | 可编辑 Word 稿，优先使用 Excel 表格版 |
| `A题支撑材料_zhongqingA.zip` | 代码、配置、结果表、图表、报告和论文源文件 |
| `AI工具使用详情说明.md` | AI 工具使用披露 |

## 文件状态

- PDF 是否存在：True
- DOCX 是否存在：True
- 支撑材料 ZIP 是否存在：True
- ZIP 大小：5159400 字节

## 复现命令

```powershell
cd A_paper_eval_system_materials
python scripts\09_run_all.py
python -m unittest discover -s tests
```
