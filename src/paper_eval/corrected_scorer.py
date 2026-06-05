from __future__ import annotations

from typing import Any


GRADE_ORDER = ["优秀", "良好", "中等", "及格", "不及格"]


def clip(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return float(max(low, min(high, value)))


def grade_from_score(score: float) -> str:
    if score >= 85:
        return "优秀"
    if score >= 75:
        return "良好"
    if score >= 65:
        return "中等"
    if score >= 55:
        return "及格"
    return "不及格"


def validity_gate(row: dict[str, Any]) -> float:
    return float(
        0.30 * float(row.get("hypothesis_variable_model_chain_score", 0) or 0)
        + 0.25 * float(row.get("result_support_score", 0) or 0)
        + 0.20 * float(row.get("conclusion_traceability_score", 0) or 0)
        + 0.15 * float(row.get("formula_effective_ratio", 0) or 0)
        + 0.10 * float(row.get("table_figure_effective_ratio", 0) or 0)
    )


def final_gate(row: dict[str, Any]) -> tuple[float, float, float]:
    g_valid = validity_gate(row)
    g_stack = float(row.get("anti_stacking_score", 0) or 0)
    g = 0.75 * g_valid + 0.25 * g_stack
    return g_valid, g_stack, g


def penalty(row: dict[str, Any]) -> float:
    g_valid = validity_gate(row)
    ai_risk = float(row.get("ai_template_risk_score", 0) or 0)
    prior_conflict = float(row.get("prior_conflict_flag", 0) or 0)
    return float(8 * ai_risk + 6 * prior_conflict + 5 * max(0.0, 0.5 - g_valid))


def corrected_score(raw_score: float, validity_row: dict[str, Any]) -> dict[str, float]:
    g_valid, g_stack, g = final_gate(validity_row)
    p = penalty(validity_row)
    score = clip(float(raw_score) * (0.65 + 0.35 * g) - p)
    return {
        "g_valid": round(g_valid, 4),
        "g_stack": round(g_stack, 4),
        "g": round(g, 4),
        "penalty": round(p, 4),
        "corrected_score": round(score, 2),
    }


def change_reason(row: dict[str, Any]) -> str:
    reasons: list[str] = []
    if float(row.get("formula_effective_ratio", 0) or 0) < 0.45 and float(row.get("formula_candidate_count", 0) or 0) >= 50:
        reasons.append("公式数量较多但有效解释比例偏低")
    if float(row.get("table_figure_effective_ratio", 0) or 0) < 0.50 and float(row.get("table_figure_candidate_count", 0) or 0) >= 10:
        reasons.append("图表数量较多但解释支撑不足")
    if float(row.get("conclusion_traceability_score", 0) or 0) < 0.55:
        reasons.append("结论可追溯性不足")
    if float(row.get("hypothesis_variable_model_chain_score", 0) or 0) < 0.55:
        reasons.append("假设-变量-模型-结果链条不完整")
    if float(row.get("anti_stacking_score", 1) or 1) < 0.70:
        reasons.append("存在形式指标堆砌风险")
    if float(row.get("ai_template_risk_score", 0) or 0) >= 0.35:
        reasons.append("AI模板化表达风险较高")
    if int(row.get("prior_conflict_flag", 0) or 0):
        reasons.append("附件3题面中等先验与原始优秀等级冲突")
    return "；".join(reasons) if reasons else "有效性门控未发现明显降分项"
