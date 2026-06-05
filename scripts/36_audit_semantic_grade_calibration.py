from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.semantic_calibrator import EXCELLENT, FAIL, GRADE_ORDER, PASS, grade_counts, spearman
from paper_eval.utils import ensure_dir, setup_logging


def exists(rel: str) -> bool:
    p = ROOT / rel
    return p.exists() and p.stat().st_size > 0


def md_table(df: pd.DataFrame, max_rows: int = 40) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("audit_semantic_grade_calibration", ROOT / "outputs/logs/36_audit_semantic_grade_calibration.log")
    rows: list[dict[str, object]] = []
    required = [
        "outputs/tables/problem1_semantic_calibration_candidates.csv",
        "outputs/tables/attachment1_problem1_semantic_final_grades.csv",
        "outputs/tables/problem1_semantic_grade_comparison.csv",
        "outputs/tables/problem1_semantic_grade_centers.csv",
        "reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md",
    ]
    for rel in required:
        rows.append({"check_item": rel, "status": "PASS" if exists(rel) else "FAIL", "detail": "exists" if exists(rel) else "missing"})

    final = pd.read_csv(ROOT / "outputs/tables/attachment1_problem1_semantic_final_grades.csv")
    candidates = pd.read_csv(ROOT / "outputs/tables/problem1_semantic_calibration_candidates.csv")
    centers = pd.read_csv(ROOT / "outputs/tables/problem1_semantic_grade_centers.csv")
    selected = candidates[candidates["selected"] == True].iloc[0]
    counts = grade_counts(final["semantic_final_grade"])
    corr = spearman(final["p1_final_score"], final["semantic_final_score"])
    mean_change = float((final["semantic_final_score"] - final["p1_final_score"]).abs().mean())
    max_change = float((final["semantic_final_score"] - final["p1_final_score"]).abs().max())
    excellent_center = float(centers.loc[centers["semantic_final_grade"] == EXCELLENT, "semantic_final_score_mean"].iloc[0])

    corrected = pd.read_csv(ROOT / "outputs/tables/corrected_scores.csv")
    a3 = corrected[corrected["paper_id"] == "a3_3-3"].iloc[0]
    paper_text = (ROOT / "reports/PAPER_DRAFT_CORRECTED_MODEL.md").read_text(encoding="utf-8") if exists("reports/PAPER_DRAFT_CORRECTED_MODEL.md") else ""

    checks = [
        ("是否优秀数量在 3-5", 3 <= counts[EXCELLENT] <= 5, str(counts)),
        ("是否不及格数量在 2-4", 2 <= counts[FAIL] <= 4, str(counts)),
        ("是否及格数量不少于 3", counts[PASS] >= 3, str(counts)),
        ("是否优秀中心不低于 83", excellent_center >= 83.0, f"excellent_center={excellent_center:.4f}"),
        ("semantic_final_score 与 S_p1_final Spearman >= 0.95", corr >= 0.95, f"Spearman={corr:.4f}"),
        ("平均分数变化小于 5", mean_change < 5.0, f"mean_abs_change={mean_change:.4f}"),
        ("最大分数变化小于 10", max_change < 10.0, f"max_abs_change={max_change:.4f}"),
        ("没有使用附件 3 prior_conflict_flag", "prior_conflict_used_for_semantic" in final.columns and (final["prior_conflict_used_for_semantic"] == 0).all(), str(final.get("prior_conflict_used_for_semantic", pd.Series(dtype=int)).unique().tolist())),
        ("a3_3-3 在 corrected model 中仍不为优秀", str(a3["corrected_grade"]) != EXCELLENT, f"corrected_grade={a3['corrected_grade']}, score={a3['corrected_score']}"),
        ("没有把分位数分级伪装成奖项比例", "不是单纯按比例" in paper_text or "不能伪装成奖项比例" in paper_text, "paper semantic section checked"),
        ("论文解释 KMeans 的优秀不等于绝对优秀", "KMeans" in paper_text and "不能直接等同于绝对质量等级" in paper_text, "paper semantic section checked"),
    ]
    for item, ok, detail in checks:
        rows.append({"check_item": item, "status": "PASS" if ok else "FAIL", "detail": detail})

    audit = pd.DataFrame(rows)
    audit.to_csv(ROOT / "outputs/tables/final_semantic_grade_audit.csv", index=False, encoding="utf-8-sig")
    summary = audit["status"].value_counts().to_dict()
    report = f"""# 最终等级语义校准审计

## 状态统计

{summary}

## 最终选择

- 方法：{selected['method']}
- 目标函数值：{selected['total_objective']}
- Spearman：{corr:.4f}
- 平均分数变化：{mean_change:.4f}
- 最大分数变化：{max_change:.4f}

## 审计明细

{md_table(audit, 40)}

## 候选方法比较

{md_table(candidates, 10)}

## 等级中心

{md_table(centers, 10)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/FINAL_SEMANTIC_GRADE_AUDIT.md").write_text(report, encoding="utf-8")
    logger.info("semantic grade audit complete: %s", summary)


if __name__ == "__main__":
    main()

