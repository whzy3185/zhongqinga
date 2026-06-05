from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.utils import ensure_dir, setup_logging


QUANTITY_FEATURES = [
    "formula_count_regex",
    "table_count_regex",
    "figure_count_regex",
    "model_keyword_count",
    "algorithm_keyword_count",
    "result_keyword_count",
    "innovation_keyword_count",
]

DIMENSION_COLUMNS = [
    "structure_score",
    "logic_score",
    "method_score",
    "evidence_score",
    "expression_score",
    "innovation_score",
]


def md_table(df: pd.DataFrame, max_rows: int = 20) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def percentile(series: pd.Series, value: float) -> float:
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    if numeric.empty:
        return 0.0
    return float((numeric <= value).mean())


def conflict_level(raw_grade: str, prior: str) -> str:
    if raw_grade == prior:
        return "无冲突"
    if prior == "中等" and raw_grade in {"优秀", "不及格"}:
        return "高"
    return "中"


def likely_overrewarded_features(feature_row: pd.Series, features: pd.DataFrame) -> str:
    items: list[str] = []
    for col in QUANTITY_FEATURES:
        value = float(feature_row.get(col, 0) or 0)
        pct = percentile(features[col], value) if col in features else 0.0
        if pct >= 0.75:
            items.append(f"{col}={value:g}(P{pct:.0%})")
    return "；".join(items) if items else "无明显高分位数量特征"


def high_dimensions(rule_row: pd.Series) -> str:
    items: list[str] = []
    for col in DIMENSION_COLUMNS:
        value = float(rule_row.get(col, 0) or 0)
        if value >= 85:
            items.append(f"{col}={value:.2f}")
    return "；".join(items) if items else "无 85 分以上维度"


def build_conflict_table(revision: pd.DataFrame, features: pd.DataFrame, rule_scores: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    features_by_id = features.set_index("paper_id")
    rules_by_id = rule_scores.set_index("paper_id")
    for _, row in revision.iterrows():
        paper_id = row["paper_id"]
        raw_grade = str(row["model_raw_before_grade"])
        given_prior = str(row["given_grade_prior"])
        if raw_grade == given_prior:
            continue
        feature_row = features_by_id.loc[paper_id]
        rule_row = rules_by_id.loc[paper_id]
        rows.append(
            {
                "paper_id": paper_id,
                "raw_score": float(row["model_raw_before_score"]),
                "raw_grade": raw_grade,
                "given_prior": given_prior,
                "calibrated_score": float(row["before_score"]),
                "calibrated_grade": row["before_grade"],
                "conflict_level": conflict_level(raw_grade, given_prior),
                "likely_overrewarded_features": likely_overrewarded_features(feature_row, features),
                "high_rule_dimensions": high_dimensions(rule_row),
            }
        )
    return pd.DataFrame(rows)


def build_feature_audit(features: pd.DataFrame, paper_id: str = "a3_3-3") -> pd.DataFrame:
    row = features.set_index("paper_id").loc[paper_id]
    records: list[dict[str, Any]] = []
    for col in QUANTITY_FEATURES:
        value = float(row.get(col, 0) or 0)
        median = float(pd.to_numeric(features[col], errors="coerce").median())
        max_value = float(pd.to_numeric(features[col], errors="coerce").max())
        pct = percentile(features[col], value)
        records.append(
            {
                "quantity_feature": col,
                "value_3_3": value,
                "median_all": median,
                "max_all": max_value,
                "percentile_all": round(pct, 3),
                "overreward_risk": "高" if pct >= 0.90 else ("中" if pct >= 0.75 else "低"),
            }
        )
    return pd.DataFrame(records)


def build_dimension_audit(rule_scores: pd.DataFrame, paper_id: str = "a3_3-3") -> pd.DataFrame:
    row = rule_scores.set_index("paper_id").loc[paper_id]
    records: list[dict[str, Any]] = []
    for col in DIMENSION_COLUMNS:
        score = float(row[col])
        records.append(
            {
                "dimension": col,
                "score_3_3": score,
                "high_score_flag": score >= 85,
                "interpretation": (
                    "该维度已进入高分区，可能由数量型代理变量触发"
                    if score >= 85
                    else "该维度未达到高分区"
                ),
            }
        )
    return pd.DataFrame(records)


def generate_report(
    conflict_df: pd.DataFrame,
    feature_audit: pd.DataFrame,
    dimension_audit: pd.DataFrame,
    revision: pd.DataFrame,
) -> str:
    target = revision[revision["paper_id"] == "a3_3-3"].iloc[0]
    return f"""# 评分模型缺陷审计报告

## 1. 审计目的

本轮审计针对当前规则评分模型的客观性问题。附件 3 的题面先验明确指出 3 篇论文属于“中等质量论文”，但基线规则模型把 `a3_3-3` 原始评分为 {target['model_raw_before_score']:.2f} 分、等级为“{target['model_raw_before_grade']}”。这一结果与题面先验“{target['given_grade_prior']}”明显冲突，说明当前基线模型存在把形式完整性、公式数量、图表数量和关键词数量误当作论文真实质量的风险。

## 2. 冲突样本

{md_table(conflict_df)}

字段说明：

- `raw_score` 与 `raw_grade` 来自原始规则评分模型。
- `given_prior` 来自题面给定的附件 3 质量先验。
- `calibrated_score` 是当前后处理中用于尊重题面先验的校准分。
- `likely_overrewarded_features` 表示可能导致原始分虚高的数量型特征。

## 3. 3-3 数量型特征异常

`a3_3-3` 在多个数量型特征上处于全体 43 篇论文的高分位区间：

{md_table(feature_audit)}

这些特征包括公式数量、图表数量、模型关键词、算法关键词、结果关键词和创新关键词。它们能证明论文形式材料丰富，但不能直接证明公式有效、图表被解释、结论可追溯、假设与模型一致。因此，仅把这些数量特征线性映射为高分会造成系统性高估。

## 4. 3-3 维度分数异常

{md_table(dimension_audit)}

其中 `method_score`、`evidence_score`、`logic_score` 和 `innovation_score` 均处于高分区。结合特征表可见，这些高分很大程度来自公式、图表、算法词、模型词、结果词等数量型代理变量，而不是来自“证据链是否闭合”的直接判断。

## 5. 缺陷定位

当前基线模型的主要缺陷是：

1. `formula_count_regex`、`table_count_regex`、`figure_count_regex` 等数量指标存在直接加分作用。
2. `model_keyword_count`、`algorithm_keyword_count`、`result_keyword_count`、`innovation_keyword_count` 等关键词计数会显著抬高方法、证据、逻辑和创新维度。
3. 公式是否解释变量、图表是否被正文分析、结果是否可追溯到模型、结论是否引用具体结果，目前没有形成强门控。
4. 对“堆砌式形式完整”的惩罚不足，导致 3-3 这类形式指标较高但题面先验为中等的论文被误判为优秀。

## 6. 审计结论

当前评分模型存在“数量指标过度奖励”问题，不能直接作为最终论文质量模型。旧规则评分应保留为 baseline，用于说明数量型自动评分的可解释性和局限性；后续主模型必须引入证据链完整性、公式图表有效性、结论可追溯性和反堆砌门控，降低单纯数量指标对最终得分的直接支配作用。
"""


def main() -> None:
    logger = setup_logging("scoring_failure_audit", ROOT / "outputs/logs/23_audit_scoring_failure.log")
    revision = pd.read_csv(ROOT / "outputs/tables/attachment3_revision_plan.csv")
    features = pd.read_csv(ROOT / "outputs/tables/features.csv")
    rule_scores = pd.read_csv(ROOT / "outputs/tables/rule_scores.csv")

    conflict_df = build_conflict_table(revision, features, rule_scores)
    feature_audit = build_feature_audit(features, "a3_3-3")
    dimension_audit = build_dimension_audit(rule_scores, "a3_3-3")

    ensure_dir(ROOT / "outputs/tables")
    conflict_df.to_csv(ROOT / "outputs/tables/scoring_failure_conflicts.csv", index=False, encoding="utf-8-sig")

    report = generate_report(conflict_df, feature_audit, dimension_audit, revision)
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/SCORING_FAILURE_AUDIT.md").write_text(report, encoding="utf-8")
    logger.info("scoring failure audit complete: %d conflicts", len(conflict_df))


if __name__ == "__main__":
    main()
