from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.io_pdf import audit_pdf, extract_pdf
from paper_eval.report_writer import write_problem_reports, write_markdown
from paper_eval.utils import ensure_dir, project_path, setup_logging, source_root


def main() -> None:
    logger = setup_logging("audit", project_path("outputs/logs/00_audit_inputs.log"))
    src = source_root()
    ensure_dir(project_path("outputs/tables"))
    pdfs = sorted(src.rglob("*.pdf"))
    rows = []
    for pdf in pdfs:
        logger.info("audit %s", pdf.name)
        rows.append(audit_pdf(pdf))
    audit_df = pd.DataFrame(rows)
    audit_df.to_csv(project_path("outputs/tables/input_audit.csv"), index=False, encoding="utf-8-sig")

    problem_pdf = next(src.glob("A题*.pdf"))
    problem_data = extract_pdf(problem_pdf)
    problem_text = f"""# 题面读取报告

## 文件

`{problem_pdf}`

## 题面原文抽取

{problem_data['text']}

## 附件用途确认

- 附件 1：2025 年中青杯竞赛的 30 篇参赛论文，用于质量特征分析、综合评价指标体系和五级分级。
- 附件 2：10 篇基于同一赛题的论文，用于文本特征与论文质量关联、关键特征识别、质量调整因子、预测模型和小样本稳定性分析。
- 附件 3：3 篇“中等”质量论文，用于具体修改方案、AI 辅助程度评估和优化后质量得分预测。

## 需要解决的问题数量

题面明确包含 3 个问题。
"""
    write_problem_reports(problem_text, audit_df)
    raw_note = project_path("data/raw/source_root.txt")
    write_markdown(raw_note, str(src))
    logger.info("audit complete: %d pdfs", len(audit_df))


if __name__ == "__main__":
    main()
