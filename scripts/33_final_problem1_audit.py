from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.utils import ensure_dir, setup_logging


def exists(rel: str) -> bool:
    p = ROOT / rel
    return p.exists() and p.stat().st_size > 0


def md_table(df: pd.DataFrame, max_rows: int = 30) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("final_problem1_audit", ROOT / "outputs/logs/33_final_problem1_audit.log")
    rows: list[dict[str, object]] = []

    required = [
        "outputs/tables/problem1_final_scores.csv",
        "outputs/tables/attachment1_problem1_final_grades.csv",
        "outputs/tables/problem1_score_comparison.csv",
        "outputs/tables/problem1_grade_methods_comparison.csv",
        "outputs/tables/problem1_grade_transition.csv",
        "reports/PROBLEM1_FINAL_SCORING_MODEL.md",
        "reports/PROBLEM1_DISTRIBUTION_AUDIT.md",
    ]
    for rel in required:
        rows.append({"check_item": rel, "status": "PASS" if exists(rel) else "FAIL", "detail": "exists" if exists(rel) else "missing"})

    final = pd.read_csv(ROOT / "outputs/tables/attachment1_problem1_final_grades.csv")
    methods = pd.read_csv(ROOT / "outputs/tables/problem1_grade_methods_comparison.csv")
    scores = pd.read_csv(ROOT / "outputs/tables/problem1_final_scores.csv")
    grade_counts = final["final_grade"].value_counts().to_dict()
    fail_count = int(grade_counts.get("不及格", 0))
    excellent_count = int(grade_counts.get("优秀", 0))

    rows.extend(
        [
            {
                "check_item": "三种分级方法对比字段完整",
                "status": "PASS"
                if {"fixed_threshold_grade", "quantile_grade", "cluster_grade", "final_grade"}.issubset(methods.columns)
                else "FAIL",
                "detail": ",".join(methods.columns),
            },
            {
                "check_item": "final_grade 中优秀数量不为 0",
                "status": "PASS" if excellent_count > 0 else "FAIL",
                "detail": f"优秀={excellent_count}",
            },
            {
                "check_item": "final_grade 中不及格数量不超过 30%",
                "status": "PASS" if fail_count <= 0.30 * len(final) else "WARN",
                "detail": f"不及格={fail_count}/{len(final)}",
            },
            {
                "check_item": "附件 1 未使用 prior_conflict_flag",
                "status": "PASS" if "prior_conflict_used_for_p1" in scores.columns and (scores["prior_conflict_used_for_p1"] == 0).all() else "FAIL",
                "detail": str(scores.get("prior_conflict_used_for_p1", pd.Series(dtype=int)).unique().tolist()),
            },
        ]
    )

    paper_text = (ROOT / "reports/PAPER_DRAFT_CORRECTED_MODEL.md").read_text(encoding="utf-8") if exists("reports/PAPER_DRAFT_CORRECTED_MODEL.md") else ""
    paper_checks = [
        ("论文解释 raw_score 局限", "raw_score" in paper_text and "公式数量" in paper_text and "关键词" in paper_text),
        ("论文解释 corrected_score 局限", "corrected_score" in paper_text and "偏严" in paper_text),
        ("论文使用 S_p1_final 作为问题一主结果", "S_p1_final" in paper_text and "问题一最终分" in paper_text),
    ]
    for item, ok in paper_checks:
        rows.append({"check_item": item, "status": "PASS" if ok else "FAIL", "detail": "paper text checked"})

    figures = [
        "outputs/figures/problem1_raw_corrected_final_scores.png",
        "outputs/figures/problem1_grade_distribution_comparison.png",
        "outputs/figures/problem1_cluster_grade_distribution.png",
        "outputs/figures/problem1_score_rank_comparison.png",
    ]
    for rel in figures:
        rows.append({"check_item": rel, "status": "PASS" if exists(rel) else "FAIL", "detail": "exists" if exists(rel) else "missing"})

    work_text = (ROOT / "WORK_CONTINUATION.md").read_text(encoding="utf-8", errors="ignore") if exists("WORK_CONTINUATION.md") else ""
    rows.append(
        {
            "check_item": "WORK_CONTINUATION.md 已更新本轮问题一",
            "status": "PASS" if "S_p1_final" in work_text and "问题一最终分级分布" in work_text else "WARN",
            "detail": "check S_p1_final section",
        }
    )

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "outputs/tables/final_problem1_audit.csv", index=False, encoding="utf-8-sig")
    summary = df["status"].value_counts().to_dict()
    report = f"""# 最终问题一审计

## 状态统计

{summary}

## 最终等级分布

{grade_counts}

## 明细

{md_table(df, 50)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/FINAL_PROBLEM1_AUDIT.md").write_text(report, encoding="utf-8")
    logger.info("final problem1 audit complete: %s", summary)


if __name__ == "__main__":
    main()

