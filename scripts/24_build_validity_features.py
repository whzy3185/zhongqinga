from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.utils import ensure_dir, read_json, setup_logging
from paper_eval.validity_features import extract_validity_features


def md_table(df: pd.DataFrame, max_rows: int = 12) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("build_validity_features", ROOT / "outputs/logs/24_build_validity_features.log")
    features = pd.read_csv(ROOT / "outputs/tables/features.csv")
    rules = pd.read_csv(ROOT / "outputs/tables/rule_scores.csv").set_index("paper_id")
    revision_path = ROOT / "outputs/tables/attachment3_revision_plan.csv"
    revision = pd.read_csv(revision_path).set_index("paper_id") if revision_path.exists() else pd.DataFrame()

    rows = []
    for _, feature_row in features.iterrows():
        paper_id = feature_row["paper_id"]
        json_path = ROOT / "data/extracted" / f"{paper_id}.json"
        if not json_path.exists():
            continue
        raw_grade = str(rules.loc[paper_id, "grade"]) if paper_id in rules.index else None
        given_prior = None
        if not revision.empty and paper_id in revision.index:
            given_prior = str(revision.loc[paper_id, "given_grade_prior"])
            raw_grade = str(revision.loc[paper_id, "model_raw_before_grade"])
        rows.append(extract_validity_features(read_json(json_path), feature_row.to_dict(), raw_grade, given_prior))

    validity = pd.DataFrame(rows)
    ensure_dir(ROOT / "outputs/tables")
    validity.to_csv(ROOT / "outputs/tables/validity_features.csv", index=False, encoding="utf-8-sig")

    target = validity[validity["paper_id"] == "a3_3-3"]
    report = f"""# 有效性特征设计报告

## 设计动机

原始规则模型把公式数量、图表数量、模型关键词数量和算法关键词数量作为重要代理变量，适合作为 baseline，但会把形式完整、代码附录丰富或关键词堆砌误判为高质量。修正模型新增有效性特征，目标是回答“这些公式、图表和结论是否真的支撑建模论证”，而不是只回答“出现了多少次”。

## 新增特征

| 特征 | 含义 |
|---|---|
| `formula_effective_ratio` | 公式附近是否出现变量、参数、约束、目标函数、求得、可得、说明等解释词。 |
| `table_figure_effective_ratio` | 图表附近是否出现由图可知、由表可知、结果表明、可以看出、变化趋势、对比可得等解释词。 |
| `conclusion_traceability_score` | 结论或模型评价章节是否包含具体数值、图表引用、变量公式和结果解释。 |
| `hypothesis_variable_model_chain_score` | 假设、符号、模型、求解、结果五段链条是否同时存在，缺一项则明显降分。 |
| `result_support_score` | 结果章节是否同时包含数值、表格、图形和解释性文字。 |
| `anti_stacking_score` | 数量型指标很高但有效性不足时降低分数，抑制公式、图表和关键词堆砌。 |
| `ai_template_risk_score` | 模板化表达与 AI 相关词风险提示，归一化到 0-1，不作为违规判定。 |
| `prior_conflict_flag` | 仅对附件 3 启用，标记题面中等先验与原始规则等级之间的高冲突。 |

## 为什么比单纯数量指标更适合

数学建模论文质量的核心是问题、假设、变量、模型、求解、结果和结论之间形成可追溯闭环。公式多但没有变量解释，图表多但没有结果解读，关键词多但没有结论支撑，都不能说明论文质量高。有效性特征把“存在性”提升为“支撑性”和“可解释性”，因此更适合评价建模论文的真实质量。

## 3-3 样本有效性特征

{md_table(target)}

## 全体分布摘要

{md_table(validity.describe().reset_index(), 12)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/VALIDITY_FEATURE_DESIGN.md").write_text(report, encoding="utf-8")
    logger.info("validity features built: %d rows", len(validity))


if __name__ == "__main__":
    main()
