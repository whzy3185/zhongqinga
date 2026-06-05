from __future__ import annotations

import math
import re
from typing import Any, Iterable


FORMULA_EXPLAIN_WORDS = [
    "其中",
    "表示",
    "变量",
    "参数",
    "约束",
    "目标函数",
    "代入",
    "求得",
    "可得",
    "说明",
    "含义",
]

FIGURE_TABLE_EXPLAIN_WORDS = [
    "由图可知",
    "由表可知",
    "结果表明",
    "可以看出",
    "说明",
    "变化趋势",
    "对比可得",
    "表明",
    "反映",
]

RESULT_EXPLAIN_WORDS = ["结果表明", "可以看出", "说明", "由此可见", "对比", "验证", "误差", "提升", "下降"]
CONCLUSION_WORDS = ["结论", "总结", "最终", "综上", "因此", "建议"]
TEMPLATE_WORDS = ["首先", "其次", "再次", "最后", "综上所述", "值得注意的是", "显著提升", "具有重要意义"]


FORMULA_PATTERNS = [
    r"[\(（]\s*\d+(\.\d+)?\s*[\)）]",
    r"[A-Za-zα-ωΑ-Ω]\s*[=<>≤≥≈]\s*[-+*/A-Za-z0-9α-ωΑ-Ω（）().,\s]+",
]
FIGURE_TABLE_PATTERN = r"(图\s*\d+|表\s*\d+|Figure\s*\d+|Table\s*\d+)"


def clamp01(value: float) -> float:
    return float(max(0.0, min(1.0, value)))


def saturate(value: float, target: float) -> float:
    if target <= 0:
        return 0.0
    return clamp01(1.0 - math.exp(-float(value) / target))


def contains_any(text: str, words: Iterable[str]) -> bool:
    return any(word.lower() in text.lower() for word in words)


def regex_positions(patterns: list[str] | str, text: str, flags: int = re.IGNORECASE) -> list[tuple[int, int, str]]:
    if isinstance(patterns, str):
        patterns = [patterns]
    spans: list[tuple[int, int, str]] = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags):
            spans.append((match.start(), match.end(), match.group(0)))
    spans.sort(key=lambda x: x[0])
    deduped: list[tuple[int, int, str]] = []
    last = -1
    for start, end, token in spans:
        if start >= last:
            deduped.append((start, end, token))
            last = end
    return deduped


def window(text: str, start: int, end: int, radius: int = 120) -> str:
    return text[max(0, start - radius) : min(len(text), end + radius)]


def effective_ratio(text: str, spans: list[tuple[int, int, str]], words: list[str], radius: int = 140) -> float:
    if not spans:
        return 0.0
    effective = sum(1 for start, end, _ in spans if contains_any(window(text, start, end, radius), words))
    return clamp01(effective / len(spans))


def section_text(pdf_data: dict[str, Any], keys: list[str], fallback_tail_ratio: float = 0.18) -> str:
    text = pdf_data.get("text", "") or ""
    sections = pdf_data.get("structure", {}).get("sections", {}) or {}
    parts: list[str] = []
    for key in keys:
        sec = sections.get(key)
        if isinstance(sec, dict):
            start = int(sec.get("start", 0) or 0)
            end = int(sec.get("end", start) or start)
            if end > start:
                parts.append(text[start:end])
    if parts:
        return "\n".join(parts)
    start = int(len(text) * (1 - fallback_tail_ratio))
    return text[start:]


def has_number(text: str) -> bool:
    return bool(re.search(r"[-+]?\d+(\.\d+)?%?", text))


def has_figure_table_ref(text: str) -> bool:
    return bool(re.search(FIGURE_TABLE_PATTERN, text, re.IGNORECASE))


def formula_effective_ratio(text: str) -> tuple[float, int, int]:
    spans = regex_positions(FORMULA_PATTERNS, text)
    if not spans:
        return 0.0, 0, 0
    effective = sum(1 for start, end, _ in spans if contains_any(window(text, start, end, 160), FORMULA_EXPLAIN_WORDS))
    return clamp01(effective / len(spans)), effective, len(spans)


def table_figure_effective_ratio(text: str) -> tuple[float, int, int]:
    spans = regex_positions(FIGURE_TABLE_PATTERN, text)
    if not spans:
        return 0.0, 0, 0
    effective = sum(1 for start, end, _ in spans if contains_any(window(text, start, end, 180), FIGURE_TABLE_EXPLAIN_WORDS))
    return clamp01(effective / len(spans)), effective, len(spans)


def conclusion_traceability_score(pdf_data: dict[str, Any]) -> float:
    text = pdf_data.get("text", "") or ""
    conclusion = section_text(pdf_data, ["conclusion", "evaluation"], fallback_tail_ratio=0.22)
    signals = [
        has_number(conclusion),
        has_figure_table_ref(conclusion),
        bool(re.search(r"[A-Za-zα-ωΑ-Ω]\s*[=<>≤≥≈]", conclusion)),
        contains_any(conclusion, RESULT_EXPLAIN_WORDS + CONCLUSION_WORDS),
    ]
    if len(conclusion.strip()) < 120:
        return 0.25 * sum(signals) / len(signals)
    score = sum(0.25 for x in signals if x)
    if "参考文献" in conclusion[:200] and not contains_any(conclusion[:200], ["模型", "结果", "结论"]):
        score *= 0.75
    if not contains_any(text, ["结论", "总结", "模型评价", "优缺点"]):
        score *= 0.85
    return clamp01(score)


def hypothesis_variable_model_chain_score(feature_row: dict[str, Any], text: str = "") -> float:
    parts = {
        "assumptions": float(feature_row.get("has_assumptions", 0) or 0),
        "symbols": float(feature_row.get("has_symbols", 0) or 0),
        "modeling": float(feature_row.get("has_modeling", 0) or 0),
        "solution": max(
            float(feature_row.get("has_solution", 0) or 0),
            1.0 if contains_any(text, ["求解", "算法", "迭代", "优化过程", "模型建立与求解"]) else 0.0,
        ),
        "results": float(feature_row.get("has_results", 0) or 0),
        "formula": 1.0 if float(feature_row.get("formula_count_regex", 0) or 0) > 0 else 0.0,
    }
    weights = {
        "assumptions": 0.16,
        "symbols": 0.16,
        "modeling": 0.20,
        "solution": 0.16,
        "results": 0.16,
        "formula": 0.16,
    }
    weighted = sum(parts[k] * weights[k] for k in weights)
    all_present_gate = min(parts.values())
    missing_count = sum(1 for value in parts.values() if value <= 0)
    missing_penalty = max(0.0, 1.0 - 0.16 * missing_count)
    return clamp01(weighted * (0.58 + 0.42 * all_present_gate) * missing_penalty)


def result_support_score(pdf_data: dict[str, Any]) -> float:
    result_text = section_text(pdf_data, ["results", "solution", "modeling"], fallback_tail_ratio=0.35)
    if len(result_text.strip()) < 80:
        return 0.0
    signals = {
        "number": has_number(result_text),
        "table": bool(re.search(r"(表\s*\d+|Table\s*\d+)", result_text, re.IGNORECASE)),
        "figure": bool(re.search(r"(图\s*\d+|Figure\s*\d+)", result_text, re.IGNORECASE)),
        "explanation": contains_any(result_text, RESULT_EXPLAIN_WORDS + FIGURE_TABLE_EXPLAIN_WORDS),
        "metric": contains_any(result_text, ["误差", "准确", "RMSE", "MAE", "相关", "权重", "得分", "排名"]),
    }
    weights = {"number": 0.22, "table": 0.18, "figure": 0.18, "explanation": 0.27, "metric": 0.15}
    return clamp01(sum(weights[k] for k, value in signals.items() if value))


def ai_template_risk_score(text: str, feature_row: dict[str, Any]) -> float:
    ai_terms = float(feature_row.get("ai_trace_keyword_count", 0) or 0)
    template_hits = sum(len(re.findall(re.escape(word), text, re.IGNORECASE)) for word in TEMPLATE_WORDS)
    has_ai_statement = float(feature_row.get("has_ai_statement", 0) or 0)
    # This is a risk prompt, not a misconduct detector; keep its weight moderate.
    risk = 0.45 * saturate(ai_terms, 40) + 0.20 * saturate(template_hits, 40)
    if ai_terms >= 8 and not has_ai_statement:
        risk += 0.05
    return clamp01(risk)


def anti_stacking_score(feature_row: dict[str, Any], validity_score: float) -> tuple[float, float]:
    formula_q = saturate(float(feature_row.get("formula_count_regex", 0) or 0), 180)
    table_q = saturate(float(feature_row.get("table_count_regex", 0) or 0), 12)
    figure_q = saturate(float(feature_row.get("figure_count_regex", 0) or 0), 18)
    keyword_q = saturate(
        float(feature_row.get("model_keyword_count", 0) or 0)
        + float(feature_row.get("algorithm_keyword_count", 0) or 0)
        + float(feature_row.get("result_keyword_count", 0) or 0)
        + float(feature_row.get("innovation_keyword_count", 0) or 0),
        380,
    )
    quantity_score = clamp01(0.25 * formula_q + 0.20 * table_q + 0.20 * figure_q + 0.35 * keyword_q)
    stacking_risk = clamp01(quantity_score * (1.0 - validity_score))
    return clamp01(1.0 - stacking_risk), quantity_score


def prior_conflict_flag(
    paper_id: str,
    feature_row: dict[str, Any],
    raw_grade: str | None = None,
    given_prior: str | None = None,
) -> int:
    if feature_row.get("attachment") != "attachment3":
        return 0
    if given_prior == "中等" and raw_grade in {"优秀", "不及格"}:
        return 1
    return 0


def extract_validity_features(
    pdf_data: dict[str, Any],
    feature_row: dict[str, Any],
    raw_grade: str | None = None,
    given_prior: str | None = None,
) -> dict[str, Any]:
    text = pdf_data.get("text", "") or ""
    formula_ratio, formula_effective, formula_total = formula_effective_ratio(text)
    figure_ratio, figure_effective, figure_total = table_figure_effective_ratio(text)
    conclusion_score = conclusion_traceability_score(pdf_data)
    chain_score = hypothesis_variable_model_chain_score(feature_row, text)
    support_score = result_support_score(pdf_data)
    validity_avg = clamp01(
        0.30 * chain_score
        + 0.25 * support_score
        + 0.20 * conclusion_score
        + 0.15 * formula_ratio
        + 0.10 * figure_ratio
    )
    anti_score, quantity_score = anti_stacking_score(feature_row, validity_avg)
    ai_risk = ai_template_risk_score(text, feature_row)
    return {
        "paper_id": pdf_data.get("paper_id"),
        "formula_effective_ratio": round(formula_ratio, 4),
        "formula_effective_count": int(formula_effective),
        "formula_candidate_count": int(formula_total),
        "table_figure_effective_ratio": round(figure_ratio, 4),
        "table_figure_effective_count": int(figure_effective),
        "table_figure_candidate_count": int(figure_total),
        "conclusion_traceability_score": round(conclusion_score, 4),
        "hypothesis_variable_model_chain_score": round(chain_score, 4),
        "result_support_score": round(support_score, 4),
        "quantity_proxy_score": round(quantity_score, 4),
        "anti_stacking_score": round(anti_score, 4),
        "ai_template_risk_score": round(ai_risk, 4),
        "prior_conflict_flag": int(prior_conflict_flag(str(pdf_data.get("paper_id")), feature_row, raw_grade, given_prior)),
        "validity_gate_preview": round(validity_avg, 4),
    }
