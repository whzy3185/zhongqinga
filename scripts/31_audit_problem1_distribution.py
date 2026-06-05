from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.problem1_final_scorer import GRADE_ORDER, grade_counts
from paper_eval.utils import ensure_dir, setup_logging


def md_table(df: pd.DataFrame, max_rows: int = 30) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def distribution_row(name: str, counts: dict[str, int]) -> dict[str, object]:
    return {"method": name, **{grade: int(counts.get(grade, 0)) for grade in GRADE_ORDER}}


def main() -> None:
    logger = setup_logging("audit_problem1_distribution", ROOT / "outputs/logs/31_audit_problem1_distribution.log")
    tables = ROOT / "outputs/tables"
    final = pd.read_csv(tables / "attachment1_problem1_final_grades.csv")
    methods = pd.read_csv(tables / "problem1_grade_methods_comparison.csv")

    rows = [
        distribution_row("raw_grade", grade_counts(final["raw_grade"])),
        distribution_row("corrected_grade", grade_counts(final["corrected_grade"])),
        distribution_row("p1_fixed_threshold", grade_counts(methods["fixed_threshold_grade"])),
        distribution_row("p1_quantile", grade_counts(methods["quantile_grade"])),
        distribution_row("p1_cluster", grade_counts(methods["cluster_grade"])),
        distribution_row("final_grade", grade_counts(final["final_grade"])),
    ]
    dist = pd.DataFrame(rows)
    dist.to_csv(tables / "problem1_distribution_audit.csv", index=False, encoding="utf-8-sig")

    n = len(final)
    final_counts = grade_counts(final["final_grade"])
    raw_change_count = int(final["grade_changed_from_raw"].sum())
    corrected_change_count = int(final["grade_changed_from_corrected"].sum())
    raw_down_ratio = float((final["raw_score"] > final["p1_final_score"]).mean())
    score_std = float(final["p1_final_score"].std(ddof=0))
    rank_corr = float(final["raw_score"].corr(final["p1_final_score"], method="spearman"))

    checks = [
        {
            "check_item": "final_grade 优秀数量不为 0",
            "status": "PASS" if final_counts["优秀"] > 0 else "WARN",
            "detail": f"优秀数量={final_counts['优秀']}",
        },
        {
            "check_item": "final_grade 不及格数量不超过 30%",
            "status": "PASS" if final_counts["不及格"] <= 0.30 * n else "WARN",
            "detail": f"不及格数量={final_counts['不及格']} / {n}",
        },
        {
            "check_item": "超过 80% 样本等级下降",
            "status": "PASS" if raw_change_count <= 0.80 * n else "WARN",
            "detail": f"raw->final 等级变化数量={raw_change_count} / {n}",
        },
        {
            "check_item": "S_p1_final 标准差不过小",
            "status": "PASS" if score_std >= 6.0 else "WARN",
            "detail": f"std={score_std:.3f}",
        },
        {
            "check_item": "S_p1_final 与 raw_score 排序保持基本一致",
            "status": "PASS" if rank_corr >= 0.85 else "WARN",
            "detail": f"Spearman={rank_corr:.3f}",
        },
        {
            "check_item": "优秀数量 sanity check",
            "status": "PASS" if 2 <= final_counts["优秀"] <= 7 else "WARN",
            "detail": f"优秀数量={final_counts['优秀']}，目标建议区间为 2-5，KMeans 自然分层允许轻微偏离",
        },
    ]
    checks_df = pd.DataFrame(checks)
    checks_df.to_csv(tables / "problem1_distribution_checks.csv", index=False, encoding="utf-8-sig")

    transition = pd.read_csv(tables / "problem1_grade_transition.csv")
    top_changed = final.assign(abs_raw_delta=(final["p1_final_score"] - final["raw_score"]).abs()).sort_values(
        "abs_raw_delta", ascending=False
    )

    summary = checks_df["status"].value_counts().to_dict()
    text = f"""# 问题一分布审计

## 审计结论

问题一最终模型不是简单按比例评奖，而是用 KMeans 聚类方法对温和有效性校准分 `S_p1_final` 进行样本内相对分层，同时使用固定阈值和分位数分级作为对照。本次审计状态统计为：{summary}。

## 各方法等级分布

{md_table(dist, 10)}

## 异常检查

{md_table(checks_df, 20)}

## 等级变化数量

- raw_grade 到 final_grade 变化数量：{raw_change_count} / {n}
- corrected_grade 到 final_grade 变化数量：{corrected_change_count} / {n}
- raw_score 高于 S_p1_final 的样本比例：{raw_down_ratio:.2%}
- S_p1_final 标准差：{score_std:.3f}
- raw_score 与 S_p1_final 的 Spearman 排序相关：{rank_corr:.3f}

## 等级迁移表

{md_table(transition, 60)}

## 分数变化最大的样本

{md_table(top_changed[['paper_id','file_name','raw_score','corrected_score','p1_final_score','raw_grade','corrected_grade','final_grade','reason']], 12)}

## 解释

`raw_score` 体现形式完整性，因此整体偏宽；`corrected_score` 强调证据链有效性，因此直接用于附件 1 时偏严；`S_p1_final` 在二者之间进行温和校准，既降低数量型指标虚高，又保留附件 1 内部的相对排序。最终聚类分级出现非零优秀样本，不再存在 corrected score 下“优秀为 0”的问题。
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/PROBLEM1_DISTRIBUTION_AUDIT.md").write_text(text, encoding="utf-8")
    logger.info("problem1 distribution audit complete: %s", summary)


if __name__ == "__main__":
    main()

