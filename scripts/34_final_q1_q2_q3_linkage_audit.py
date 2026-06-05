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


def md_table(df: pd.DataFrame, max_rows: int = 40) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("final_q1_q2_q3_linkage_audit", ROOT / "outputs/logs/34_final_q1_q2_q3_linkage_audit.log")
    rows: list[dict[str, object]] = []
    required = [
        "reports/PROBLEM3_LINKAGE_WITH_Q1_Q2.md",
        "reports/ATTACHMENT3_Q1_Q2_BASED_REVISION.md",
        "outputs/tables/problem2_key_feature_weights.csv",
        "outputs/tables/attachment3_gap_matrix.csv",
        "outputs/tables/attachment3_revision_gain_from_q1_q2.csv",
    ]
    for rel in required:
        rows.append({"check_item": rel, "status": "PASS" if exists(rel) else "FAIL", "detail": "exists" if exists(rel) else "missing"})

    paper_text = (ROOT / "reports/PAPER_DRAFT_CORRECTED_MODEL.md").read_text(encoding="utf-8") if exists("reports/PAPER_DRAFT_CORRECTED_MODEL.md") else ""
    text_checks = [
        ("问题三章节明确引用问题一评价模型", "问题一" in paper_text and "短板诊断" in paper_text and "S_p1_final" in paper_text),
        ("问题三章节明确引用问题二关键特征权重", "问题二关键特征" in paper_text and "beta" in paper_text.lower() or "\\beta" in paper_text),
        ("问题三不是孤立 AI 检测", "不是独立" in paper_text or "不再孤立" in paper_text or "不是违规判定" in paper_text),
        ("声明 AIRisk 不是违规判定", "AIRisk" in paper_text and "不作为违规判定" in paper_text),
        ("声明附件 3 是中等先验校准样本", "附件 3" in paper_text and "校准样本" in paper_text and "不是训练标签" in paper_text),
        ("给出 3-1、3-2、3-3 逐篇修改优先级", "3-1" in paper_text and "3-2" in paper_text and "3-3" in paper_text and "修改重点" in paper_text),
    ]
    for item, ok in text_checks:
        rows.append({"check_item": item, "status": "PASS" if ok else "FAIL", "detail": "paper text checked"})

    weights = pd.read_csv(ROOT / "outputs/tables/problem2_key_feature_weights.csv")
    gaps = pd.read_csv(ROOT / "outputs/tables/attachment3_gap_matrix.csv")
    gains = pd.read_csv(ROOT / "outputs/tables/attachment3_revision_gain_from_q1_q2.csv")
    rows.extend(
        [
            {
                "check_item": "问题二关键特征数量为 5-8 个",
                "status": "PASS" if 5 <= len(weights) <= 8 else "FAIL",
                "detail": f"count={len(weights)}",
            },
            {
                "check_item": "附件 3 短板矩阵覆盖 3 篇论文",
                "status": "PASS" if set(gaps["paper_id"]) == {"a3_3-1", "a3_3-2", "a3_3-3"} else "FAIL",
                "detail": str(gaps["paper_id"].tolist()),
            },
            {
                "check_item": "附件 3 收益预测覆盖 3 篇论文",
                "status": "PASS" if set(gains["paper_id"]) == {"a3_3-1", "a3_3-2", "a3_3-3"} else "FAIL",
                "detail": str(gains.groupby("paper_id").size().to_dict()),
            },
            {
                "check_item": "3-3 修改建议强调非数量堆砌",
                "status": "PASS"
                if gains[(gains["paper_id"] == "a3_3-3")]["revision_action"].str.contains("不再增加公式").any()
                else "FAIL",
                "detail": "check 3-3 revision action",
            },
        ]
    )

    summary_rows = gains.sort_values(["paper_id", "revision_priority_rank"]).groupby("paper_id").head(3)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "outputs/tables/final_q1_q2_q3_linkage_audit.csv", index=False, encoding="utf-8-sig")
    summary = df["status"].value_counts().to_dict()
    report = f"""# 最终 Q1-Q2-Q3 继承关系审计

## 状态统计

{summary}

## 审计明细

{md_table(df, 60)}

## 附件 3 修改优先级摘要

{md_table(summary_rows[['paper_id','main_gap_from_q1','key_feature_from_q2','revision_action','total_predicted_gain','after_score','after_grade','revision_priority_rank']], 12)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/FINAL_Q1_Q2_Q3_LINKAGE_AUDIT.md").write_text(report, encoding="utf-8")
    logger.info("final q1-q2-q3 linkage audit complete: %s", summary)


if __name__ == "__main__":
    main()

