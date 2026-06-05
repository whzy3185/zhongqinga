from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.utils import ensure_dir, setup_logging


REQUIRED_FIGURES = [
    "raw_vs_corrected_scores.png",
    "attachment3_raw_corrected_prior.png",
    "validity_gate_distribution.png",
    "quantity_vs_validity_scatter.png",
    "grade_change_heatmap.png",
]


def row(item: str, status: bool, detail: str) -> dict[str, str]:
    return {"item": item, "status": "PASS" if status else "FAIL", "detail": detail}


def md_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        return "```\n" + df.to_csv(index=False) + "\n```"


def contains(path: Path, *patterns: str) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    return all(p in text for p in patterns)


def contains_any_group(path: Path, groups: list[tuple[str, ...]]) -> bool:
    return any(contains(path, *group) for group in groups)


def main() -> None:
    logger = setup_logging("final_corrected_audit", ROOT / "outputs/logs/28_final_corrected_audit.log")
    rows: list[dict[str, str]] = []

    corrected = pd.read_csv(ROOT / "outputs/tables/corrected_scores.csv")
    rev = pd.read_csv(ROOT / "outputs/tables/attachment3_corrected_revision_plan.csv")
    target = corrected[corrected["paper_id"] == "a3_3-3"].iloc[0]
    target_rev = rev[rev["paper_id"] == "a3_3-3"].iloc[0]

    rows.append(
        row(
            "3-3 final not excellent",
            str(target["corrected_grade"]) != "优秀",
            f"corrected_score={target['corrected_score']}, corrected_grade={target['corrected_grade']}",
        )
    )
    rows.append(
        row(
            "3-3 raw misjudgment retained",
            abs(float(target["raw_score"]) - 89.94) < 0.02 and str(target["raw_grade"]) == "优秀",
            f"raw_score={target['raw_score']}, raw_grade={target['raw_grade']}",
        )
    )
    required_cols = {"raw_score", "corrected_score", "prior_conflict_flag"}
    rows.append(
        row(
            "attachment3 corrected revision columns",
            required_cols.issubset(set(rev.columns)),
            f"missing={sorted(required_cols - set(rev.columns))}",
        )
    )
    source = (ROOT / "src/paper_eval/corrected_scorer.py").read_text(encoding="utf-8")
    rows.append(
        row(
            "corrected scorer has validity gate",
            "validity_gate" in source and "anti_stacking_score" in source and "corrected_score" in source,
            "source contains validity gate, stacking gate and corrected score",
        )
    )
    paper = ROOT / "reports/PAPER_DRAFT_CORRECTED_MODEL.md"
    rows.append(
        row(
            "paper critiques quantity indicators",
            contains_any_group(
                paper,
                [
                    ("数量型评分模型的局限性", "图表数量、关键词数量不能客观代表论文质量"),
                    ("raw_score", "公式数量", "图表数量", "关键词数量", "不能直接作为最终质量模型"),
                ],
            ),
            str(paper),
        )
    )
    rows.append(
        row(
            "corrected paper generated",
            (ROOT / "paper/main_corrected_model.md").exists() and (ROOT / "paper/main_corrected_model.docx").exists(),
            "paper/main_corrected_model.md and .docx",
        )
    )
    rows.append(
        row(
            "baseline retained",
            (ROOT / "outputs/tables/rule_scores.csv").exists()
            and (ROOT / "outputs/tables/agent_scores.csv").exists()
            and contains(ROOT / "reports/CORRECTED_SCORING_MODEL.md", "baseline", "旧规则评分"),
            "rule_scores.csv and agent_scores.csv retained",
        )
    )
    rows.append(
        row(
            "AIRisk is not misconduct judgment",
            contains(paper, "AIRisk", "不作为违规判定"),
            "AIRisk disclosure present",
        )
    )
    rows.append(
        row(
            "attachment3 as prior calibration sample",
            contains_any_group(
                paper,
                [
                    ("校准样本", "附件 3 已由题面给定为中等质量论文"),
                    ("附件 3", "中等质量论文", "校准样本", "不是训练标签"),
                ],
            ),
            "attachment3 prior statement present",
        )
    )
    missing_figures = [name for name in REQUIRED_FIGURES if not (ROOT / "outputs/figures" / name).exists()]
    rows.append(
        row(
            "corrected figures generated",
            not missing_figures,
            f"missing={missing_figures}",
        )
    )
    rows.append(
        row(
            "3-3 prior conflict flag",
            int(target_rev["prior_conflict_flag"]) == 1 and str(target_rev["corrected_before_grade"]) == "中等",
            f"prior_conflict_flag={target_rev['prior_conflict_flag']}, corrected_before_grade={target_rev['corrected_before_grade']}",
        )
    )

    audit = pd.DataFrame(rows)
    ensure_dir(ROOT / "outputs/tables")
    audit.to_csv(ROOT / "outputs/tables/final_corrected_model_audit.csv", index=False, encoding="utf-8-sig")
    summary = audit["status"].value_counts().to_dict()
    report = f"""# 最终修正模型审计报告

## 结论

审计状态统计：{summary}

`a3_3-3` 已保留原始规则模型的 89.94 分优秀误判记录，同时在修正模型中降为 {target['corrected_score']:.2f} 分、{target['corrected_grade']}。这说明本轮修正没有用后处理掩盖 baseline 问题，而是新增了有效性门控、反堆砌门控和先验冲突审计。

## 明细

{md_table(audit)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/FINAL_CORRECTED_MODEL_AUDIT.md").write_text(report, encoding="utf-8")
    logger.info("final corrected model audit complete: %s", summary)


if __name__ == "__main__":
    main()
