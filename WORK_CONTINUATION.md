# WORK_CONTINUATION

## 当前状态

- 已完成输入审计、题面读取、PDF 批量解析、OCR 补录、特征工程、规则评分、弱监督机器学习、多智能体评分、权重优化、附件 3 修订预测、图表生成、论文初稿、Word/PDF 装配和提交材料整理。
- 两个原图像型 PDF 已完成本地 OCR：
  - `a1_25`：36 页，OCR 文本 31753 字，平均置信度 0.8618。
  - `a2_2-8`：43 页，OCR 文本 36177 字，平均置信度 0.8407。
- OCR 文本已回填 `data/extracted/`，并已重新运行特征、评分、论文和提交包生成链路。
- 最终质量审计结果为 30 项全部 `PASS`，无 `WARN`。
- 单元测试通过：`python -m unittest discover -s tests`。
- 已生成 `paper/main_with_figures.docx` 和 `paper/main_with_figures.pdf`，PDF 共 21 页。
- 已生成提交目录 `submission/`，包含论文 Word、论文 PDF、支撑材料 zip 和 AI 工具使用详情说明。

## 继续运行命令

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\09_run_all.py
python -m unittest discover -s tests
python scripts\13_final_quality_audit.py
```

## 关键输出

- `outputs/tables/features.csv`：43 篇论文特征表。
- `outputs/tables/attachment1_quality_grades.csv`：附件 1 五级评分结果。
- `outputs/tables/attachment2_feature_quality_relation.csv`：附件 2 特征-质量关系。
- `outputs/tables/agent_scores.csv`：多智能体评分表。
- `outputs/tables/optimized_weights.csv`：三种算法优化权重。
- `outputs/tables/attachment3_revision_plan.csv`：附件 3 修订方案与优化后预测。
- `reports/PAPER_DRAFT.md` 与 `paper/main.md`：论文 Markdown 初稿。
- `paper/main_with_figures.docx` 与 `paper/main_with_figures.pdf`：带图装配稿。
- `submission/A题论文_数学建模论文智能评估系统.docx`。
- `submission/A题论文_数学建模论文智能评估系统.pdf`。
- `submission/A题支撑材料_zhongqingA.zip`。
- `submission/AI工具使用详情说明.md`。

## 人工后续

- 将 `paper/main_with_figures.docx` 套入竞赛 Word 模板。
- 按学校/团队要求微调页眉页脚、目录、图表编号和参考文献格式。
- 如有正式队伍编号，运行：

```powershell
python scripts\14_rename_submission.py A202600001
```

- 提交前再次检查 `reports/FINAL_QUALITY_AUDIT.md` 和 `submission/SUBMISSION_MANIFEST.md`。
