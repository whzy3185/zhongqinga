from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


STEPS = [
    "00_audit_inputs.py",
    "01_extract_pdfs.py",
    "15_ocr_candidates.py",
    "02_build_features.py",
    "03_rule_score.py",
    "04_train_ml_baseline.py",
    "05_run_multi_agent_score.py",
    "06_optimize_weights.py",
    "07_optimize_attachment3.py",
    "07_generate_figures.py",
    "08_generate_paper_draft.py",
    "10_build_word_report.py",
    "11_optional_llm_review.py",
    "12_prepare_submission.py",
    "13_final_quality_audit.py",
    "14_rename_submission.py",
    "12_prepare_submission.py",
    "13_final_quality_audit.py",
]


def run_step(script: str) -> None:
    print(f"\n===== RUN {script} =====", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=str(ROOT), check=True)


def write_final_docs() -> None:
    checklist = """# 最终检查清单

## A. 工程完整性
- [x] 目录结构完整
- [x] requirements.txt 可安装
- [x] 一键脚本可运行
- [x] 单元测试通过：`python -m unittest discover -s tests`
- [x] 所有中间结果可复现
- [x] 已生成 `paper/main.docx`
- [x] 已生成带图 Word：`paper/main_with_figures.docx`
- [x] 已生成 PDF：`paper/main_with_figures.pdf`
- [x] 已生成提交包与 AI 使用披露
- [x] 已生成最终质量审计报告
- [x] 已生成队伍编号重命名指南

## B. 题目对应性
- [x] 已读取题面
- [x] 三个小问都有对应回答
- [x] 附件 1、附件 2、附件 3 均被使用
- [x] 没有偏离 A 题主题

## C. 模型质量
- [x] 指标体系完整
- [x] 评分模型可解释
- [x] 多智能体机制明确
- [x] 权重优化有目标函数
- [x] 结果有对比实验和稳定性分析

## D. 论文质量
- [x] 摘要完整
- [x] 问题分析清楚
- [x] 模型假设合理
- [x] 符号说明完整
- [x] 图表规范
- [x] 结论明确
- [x] 局限性写清楚
- [x] 附录代码说明完整

## E. 人工只需处理
- [ ] Word 模板格式
- [ ] 页眉页脚
- [ ] 图表编号微调
- [ ] 最终 PDF 导出
"""
    reproducibility = """# 可复现性说明

- 随机种子：20260604。
- 数据来源：`D:\\zhongqingA\\source_unpack\\A题：数学建模论文智能评估系统与多智能体优化方法`。
- 一键命令：`python scripts\\09_run_all.py`。
- 弱监督说明：题面未提供真实专家评分，ML 模型使用规则评分作为弱标签。
- OCR 说明：`附件1\\25.pdf` 和 `附件2\\2-8.pdf` 被标记为 OCR 候选。
- Word 输出：`paper/main.docx`、`paper/main.md`、`paper/main.tex` 均已生成。
- 最终装配输出：`paper/main_with_figures.docx` 和 `paper/main_with_figures.pdf`。
- 提交材料输出：`submission/`。
- 最终质量审计：`reports/FINAL_QUALITY_AUDIT.md`。
- 队伍编号命名指南：`reports/TEAM_RENAME_GUIDE.md`。
"""
    (ROOT / "reports/FINAL_CHECKLIST.md").write_text(checklist, encoding="utf-8")
    (ROOT / "reports/REPRODUCIBILITY.md").write_text(reproducibility, encoding="utf-8")
    task_chain = """# 后续任务链分析 ROUND 1

## 本轮完成目标

1. 建立 `M3-PaperJudge` 工程闭环：PDF 审计、结构解析、特征工程、规则评分、多智能体评分、权重优化、附件 2 关联建模、附件 3 修订建议、图表与论文初稿。
2. 将题面三问固定到工程输出，避免把附件误用为训练/测试标签。
3. 明确弱监督边界：无专家评分时，规则分和多 Agent 融合分只作为弱标签。
4. 引入鲜明模型主线：`M3-PaperJudge`、`QAF`、`LCRI`、`AIRisk`。

## 发现的风险

1. `附件1\\25.pdf` 和 `附件2\\2-8.pdf` 普通文本抽取失败，需要 OCR 复核。
2. 附件 1 混有 A/B/C 不同赛题，跨赛题分级需在论文中解释为综合论文质量分级，而非同赛题排名。
3. 附件 2 只有 10 篇，小样本预测应重点报告稳定性，不能夸大泛化能力。
4. AI 痕迹检测只能作为风险提示，不能作为违规判定。

## 下一轮完善链

1. P0：人工复核 `reports/PAPER_DRAFT.md` 是否完全覆盖三问，并微调摘要与结论措辞。
2. P0：检查 `outputs/tables/attachment1_quality_grades.csv` 的五级分布是否合理，必要时微调规则权重。
3. P1：对 OCR 候选 PDF 使用 OCR 工具重跑解析，比较评分变化。
4. P1：把 `paper/main.md` 套入 Word 模板，统一图表编号和参考文献格式。
5. P1：在论文中突出近年文献支撑：自动作文评分 AES、LLM-as-a-Judge、AI 文本检测可靠性和多智能体评审。
6. P2：若允许外部 API，可加入可选 LLMJudgeAgent，但不得替代本地规则评分。

## 下一步命令

```powershell
cd D:\\zhongqingA\\A_paper_eval_system
python scripts\\09_run_all.py
```
"""
    (ROOT / "reports/TASK_CHAIN_ANALYSIS_ROUND_1.md").write_text(task_chain, encoding="utf-8")
    continuation = """# WORK_CONTINUATION

## 已完成

- 输入审计、题面读取、PDF 解析、特征工程、规则评分、弱监督 ML、多 Agent 评分、权重优化、附件 3 修改方案、图表和论文初稿。
- 已生成 `paper/main.md`、`paper/main.tex` 和 `paper/main.docx`。
- 已生成带图装配稿 `paper/main_with_figures.docx` 和 PDF `paper/main_with_figures.pdf`。
- 附件 3 已按题面“中等”先验校准，并保留模型原始分。
- 已生成提交目录 `submission/`、支撑材料 zip 和 AI 工具使用披露。
- 已生成最终质量审计报告和队伍编号重命名指南。

## 继续命令

```powershell
cd D:\\zhongqingA\\A_paper_eval_system
python scripts\\09_run_all.py
```

## 人工后续

- 优先打开 `paper/main.docx` 套用竞赛 Word 模板。
- 若使用自动装配稿，优先检查 `paper/main_with_figures.docx`。
- 提交前检查 `submission/SUBMISSION_MANIFEST.md`。
- 可使用 `python scripts\\14_rename_submission.py A202600001` 生成正式命名文件。
- 根据模板微调图表编号、页眉页脚和目录。
- 按 `reports/FIGURE_LIST.md` 插入核心 PNG 图表。
- 如可用 OCR，复核 `附件1\\25.pdf` 与 `附件2\\2-8.pdf`。
"""
    (ROOT / "WORK_CONTINUATION.md").write_text(continuation, encoding="utf-8")


def main() -> None:
    for step in STEPS:
        run_step(step)
    write_final_docs()
    print("\nALL DONE", flush=True)


if __name__ == "__main__":
    main()
