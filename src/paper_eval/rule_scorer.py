from __future__ import annotations

from typing import Any

from .rubric import Rubric
from .utils import clamp, grade_from_score


def _cap(value: float, target: float, max_score: float) -> float:
    if target <= 0:
        return 0.0
    return clamp(value / target * max_score, 0, max_score)


def dimension_scores(features: dict[str, Any]) -> dict[str, float]:
    readable_penalty = 0.45 if int(features.get("needs_ocr", 0)) else 1.0
    section_items = [
        "has_abstract", "has_keywords", "has_assumptions", "has_symbols",
        "has_modeling", "has_solution", "has_results", "has_references",
    ]
    structure = (
        sum(float(features.get(k, 0)) for k in section_items) / len(section_items) * 65
        + float(features.get("structure_order_score", 0)) * 20
        + _cap(float(features.get("abstract_len", 0)), 900, 15)
    )
    logic = (
        _cap(float(features.get("logic_connector_density", 0)), 2.5, 30)
        + float(features.get("structure_order_score", 0)) * 25
        + min(25, float(features.get("has_results", 0)) * 10 + float(features.get("has_modeling", 0)) * 10 + float(features.get("has_evaluation", 0)) * 5)
        + _cap(float(features.get("result_keyword_count", 0)), 35, 20)
    )
    method = (
        _cap(float(features.get("formula_density", 0)), 1.8, 30)
        + _cap(float(features.get("model_keyword_count", 0)), 45, 25)
        + _cap(float(features.get("assumption_count", 0)), 5, 15)
        + float(features.get("has_symbols", 0)) * 10
        + min(20, float(features.get("formula_count_regex", 0)) * 1.5)
    )
    evidence = (
        _cap(float(features.get("algorithm_keyword_count", 0)), 18, 18)
        + _cap(float(features.get("table_count_regex", 0)), 8, 17)
        + _cap(float(features.get("figure_count_regex", 0)), 8, 17)
        + _cap(float(features.get("sensitivity_keyword_count", 0)), 8, 17)
        + _cap(float(features.get("numeric_result_density", 0)), 8, 16)
        + _cap(float(features.get("evaluation_keyword_count", 0)), 10, 15)
    )
    expression = (
        float(features.get("has_references", 0)) * 25
        + _cap(float(features.get("reference_count", 0)), 10, 20)
        + _cap(float(features.get("table_count_regex", 0)) + float(features.get("figure_count_regex", 0)), 12, 20)
        + _cap(float(features.get("formula_count_regex", 0)), 10, 15)
        + (10 if float(features.get("page_count", 0)) <= 25 else max(0, 10 - (float(features.get("page_count", 0)) - 25) * 0.5))
        + (10 if float(features.get("has_ai_statement", 0)) else 5)
    )
    innovation = (
        _cap(float(features.get("innovation_keyword_count", 0)), 15, 35)
        + _cap(float(features.get("model_keyword_count", 0)), 55, 25)
        + _cap(float(features.get("sensitivity_keyword_count", 0)), 8, 15)
        + _cap(float(features.get("figure_count_regex", 0)) + float(features.get("table_count_regex", 0)), 18, 15)
        + float(features.get("has_evaluation", 0)) * 10
    )
    scores = {
        "structure": structure,
        "logic": logic,
        "method": method,
        "evidence": evidence,
        "expression": expression,
        "innovation": innovation,
    }
    return {k: clamp(v * readable_penalty) for k, v in scores.items()}


def score_paper(features: dict[str, Any], rubric: Rubric | None = None) -> dict[str, Any]:
    rubric = rubric or Rubric()
    dims = dimension_scores(features)
    weights = rubric.weights()
    total = sum(dims[k] * weights[k] for k in weights)
    total = clamp(total)
    return {
        "paper_id": features["paper_id"],
        "file_name": features["file_name"],
        "attachment": features["attachment"],
        "topic": features.get("topic", ""),
        "total_score": round(total, 2),
        "grade": grade_from_score(total),
        **{f"{k}_score": round(v, 2) for k, v in dims.items()},
    }


def score_explanation(features: dict[str, Any], score: dict[str, Any]) -> str:
    strong = []
    weak = []
    if score["structure_score"] >= 75:
        strong.append("结构要素覆盖较充分")
    else:
        weak.append("摘要、假设、符号、模型、求解或参考文献等结构项存在缺口")
    if score["method_score"] >= 75:
        strong.append("模型关键词、公式与变量线索较丰富")
    else:
        weak.append("公式密度、变量说明或模型选择解释不足")
    if score["evidence_score"] >= 75:
        strong.append("结果表图、算法和稳定性分析线索较充分")
    else:
        weak.append("结果展示、灵敏度分析或对比实验不足")
    if int(features.get("needs_ocr", 0)):
        weak.append("PDF 文本不可直接抽取，需要 OCR 后复核")
    strong_text = "；".join(strong) if strong else "未形成明显优势"
    weak_text = "；".join(weak) if weak else "主要指标无明显短板"
    return f"总分 {score['total_score']}，等级 {score['grade']}。优势：{strong_text}。不足：{weak_text}。"
