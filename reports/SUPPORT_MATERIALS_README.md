# 支撑材料说明

## 一键复现

```powershell
cd A_paper_eval_system
python scripts\09_run_all.py
python -m unittest discover -s tests
```

## 主要目录

- `configs/`：评分规则、Agent 配置和优化参数。
- `src/paper_eval/`：核心模块。
- `scripts/`：阶段化运行脚本。
- `outputs/tables/`：特征、评分、优化和预测结果表。
- `outputs/figures/`：论文图表。
- `reports/`：审题、假设、方法、实验、验证、任务链和装配报告。
- `paper/`：论文初稿、带图 Word/PDF、Excel 表格版 Word/PDF 和表格工作簿。

## 注意

赛题原始 PDF 未重复打包到支撑材料压缩包中。原始题面与附件位于 `D:\zhongqingA\source_unpack`。`附件1\25.pdf` 和 `附件2\2-8.pdf` 当前为 OCR 候选。
