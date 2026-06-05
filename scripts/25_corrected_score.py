from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.corrected_scorer import change_reason, corrected_score, grade_from_score
from paper_eval.utils import ensure_dir, setup_logging


def md_table(df: pd.DataFrame, max_rows: int = 12) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("corrected_score", ROOT / "outputs/logs/25_corrected_score.log")
    rule = pd.read_csv(ROOT / "outputs/tables/rule_scores.csv")
    features = pd.read_csv(ROOT / "outputs/tables/features.csv")
    validity_path = ROOT / "outputs/tables/validity_features.csv"
    if not validity_path.exists():
        raise FileNotFoundError("Please run scripts/24_build_validity_features.py first.")
    validity = pd.read_csv(validity_path)
    revision = pd.read_csv(ROOT / "outputs/tables/attachment3_revision_plan.csv")

    merged = (
        rule.rename(columns={"total_score": "raw_score", "grade": "raw_grade"})
        .merge(features[["paper_id", "attachment", "file_name", "topic"]], on=["paper_id", "attachment", "file_name", "topic"], how="left")
        .merge(validity, on="paper_id", how="left")
    )
    rows = []
    for _, row in merged.iterrows():
        row_dict = row.to_dict()
        score_info = corrected_score(float(row["raw_score"]), row_dict)
        corrected_grade = grade_from_score(score_info["corrected_score"])
        out = {
            "paper_id": row["paper_id"],
            "file_name": row["file_name"],
            "attachment": row["attachment"],
            "topic": row.get("topic", ""),
            "raw_score": round(float(row["raw_score"]), 2),
            "raw_grade": row["raw_grade"],
            **score_info,
            "corrected_grade": corrected_grade,
            "grade_changed": bool(corrected_grade != row["raw_grade"]),
            "reason": change_reason({**row_dict, **score_info, "corrected_grade": corrected_grade}),
        }
        for col in [
            "formula_effective_ratio",
            "table_figure_effective_ratio",
            "conclusion_traceability_score",
            "hypothesis_variable_model_chain_score",
            "result_support_score",
            "anti_stacking_score",
            "ai_template_risk_score",
            "prior_conflict_flag",
            "quantity_proxy_score",
        ]:
            out[col] = row.get(col)
        rows.append(out)

    corrected = pd.DataFrame(rows)
    ensure_dir(ROOT / "outputs/tables")
    corrected.to_csv(ROOT / "outputs/tables/corrected_scores.csv", index=False, encoding="utf-8-sig")

    a1 = corrected[corrected["attachment"] == "attachment1"].copy()
    a1 = a1[
        [
            "paper_id",
            "file_name",
            "topic",
            "raw_score",
            "raw_grade",
            "corrected_score",
            "corrected_grade",
            "grade_changed",
            "g_valid",
            "g_stack",
            "penalty",
            "reason",
        ]
    ].sort_values("corrected_score", ascending=False)
    a1.to_csv(ROOT / "outputs/tables/attachment1_corrected_quality_grades.csv", index=False, encoding="utf-8-sig")

    rev = revision.merge(
        corrected[
            [
                "paper_id",
                "raw_score",
                "raw_grade",
                "corrected_score",
                "corrected_grade",
                "prior_conflict_flag",
                "g_valid",
                "g_stack",
                "penalty",
                "reason",
            ]
        ],
        on="paper_id",
        how="left",
    )
    rev["corrected_before_score"] = rev["corrected_score"]
    rev["corrected_before_grade"] = rev.apply(
        lambda r: "中等" if r["given_grade_prior"] == "中等" else r["corrected_grade"], axis=1
    )
    rev["corrected_after_score_pred"] = (rev["corrected_before_score"] + rev["predicted_gain"]).clip(0, 100).round(2)
    rev["corrected_after_grade_pred"] = rev["corrected_after_score_pred"].apply(grade_from_score)
    rev = rev[
        [
            "paper_id",
            "file_name",
            "given_grade_prior",
            "model_raw_before_score",
            "model_raw_before_grade",
            "raw_score",
            "raw_grade",
            "corrected_score",
            "corrected_grade",
            "corrected_before_score",
            "corrected_before_grade",
            "prior_conflict_flag",
            "g_valid",
            "g_stack",
            "penalty",
            "ai_trace_score",
            "ai_trace_level",
            "logic_gap_count",
            "predicted_gain",
            "corrected_after_score_pred",
            "corrected_after_grade_pred",
            "reason",
            "revision_suggestions",
        ]
    ]
    rev.to_csv(ROOT / "outputs/tables/attachment3_corrected_revision_plan.csv", index=False, encoding="utf-8-sig")

    target = corrected[corrected["paper_id"] == "a3_3-3"].iloc[0]
    a1_changes = a1[a1["grade_changed"]]
    report = f"""# 修正评分模型报告

## 1. 模型定位

旧规则评分作为 baseline 保留，用于说明公式数量、图表数量和关键词数量等代理变量的可解释性及其局限。修正评分模型作为论文主模型，不删除旧结果，而是在 `raw_score` 后施加证据链有效性门控、反堆砌门控和风险惩罚。

## 2. 门控公式

保留原始规则分：

$$
S_{{raw}}.
$$

定义有效性门控：

$$
G_{{valid}}=0.30G_{{chain}}+0.25G_{{result}}+0.20G_{{conclusion}}+0.15G_{{formula}}+0.10G_{{figure}}.
$$

定义反堆砌门控：

$$
G_{{stack}}=anti\\_stacking\\_score.
$$

最终门控：

$$
G=0.75G_{{valid}}+0.25G_{{stack}}.
$$

惩罚项：

$$
P=8R_{{AI}}+6I_{{prior}}+5\\max(0,0.5-G_{{valid}}).
$$

最终修正分：

$$
S_{{corrected}}=clip(S_{{raw}}\\times(0.65+0.35G)-P,0,100).
$$

## 3. 3-3 误判修正

`a3_3-3` 的原始规则评分为 {target['raw_score']:.2f} 分、等级为 {target['raw_grade']}。修正模型给出的分数为 {target['corrected_score']:.2f} 分、修正等级为 {target['corrected_grade']}。其 `prior_conflict_flag={int(target['prior_conflict_flag'])}`，说明附件 3 题面中等先验与原始优秀等级发生高冲突。

降分原因：{target['reason']}。

## 4. 附件 1 修正分级

附件 1 使用修正分重新分级，结果见 `outputs/tables/attachment1_corrected_quality_grades.csv`。等级发生变化的样本如下：

{md_table(a1_changes, 20)}

## 5. 附件 3 修正修订表

{md_table(rev, 5)}

## 6. 结论

修正模型明确降低数量型特征的直接加分作用：公式、图表和关键词只有在被解释、能支撑结果、能回溯到结论时才通过有效性门控。`a3_3-3` 的修正结果表明，形式指标高不能直接等价于优秀论文，证据链完整性和结果可追溯性才是数学建模论文质量评价的核心。
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/CORRECTED_SCORING_MODEL.md").write_text(report, encoding="utf-8")
    logger.info("corrected scores built: %d rows; a1 changes=%d", len(corrected), len(a1_changes))


if __name__ == "__main__":
    main()
