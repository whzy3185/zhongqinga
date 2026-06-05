from __future__ import annotations

import math
import re
from typing import Any

from .structure_parser import parse_structure
from .utils import safe_div


LOGIC_WORDS = [
    "首先", "其次", "再次", "最后", "因此", "所以", "由于", "然而", "同时", "进一步",
    "综上", "由此", "可见", "针对", "为了", "基于", "从而", "此外", "若", "则",
]
MODEL_WORDS = [
    "目标函数", "约束", "规划", "回归", "分类", "聚类", "预测", "评价", "优化", "TOPSIS",
    "熵权", "层次分析", "AHP", "主成分", "随机森林", "神经网络", "遗传算法", "模拟退火",
]
ALGO_WORDS = ["算法", "步骤", "迭代", "训练", "求解", "流程", "伪代码", "初始化", "收敛"]
RESULT_WORDS = ["结果", "得分", "排名", "表明", "显示", "误差", "RMSE", "MAE", "准确率", "相关"]
SENSITIVITY_WORDS = ["灵敏度", "敏感性", "扰动", "稳定性", "鲁棒", "置信区间", "bootstrap", "Bootstrap"]
EVALUATION_WORDS = ["优点", "缺点", "局限", "改进", "评价", "检验", "验证"]
INNOVATION_WORDS = ["创新", "改进", "融合", "动态", "多目标", "多模型", "推广", "迁移", "优化策略"]
AI_TRACE_WORDS = ["大语言模型", "ChatGPT", "DeepSeek", "文心", "通义", "AI", "人工智能", "生成式"]


def _count_words(text: str, words: list[str]) -> int:
    return sum(len(re.findall(re.escape(w), text, flags=re.IGNORECASE)) for w in words)


def extract_features(pdf_data: dict[str, Any]) -> dict[str, Any]:
    text = pdf_data.get("text", "") or ""
    parsed = parse_structure(text)
    char_count = len(text)
    paragraphs = [p for p in re.split(r"\n\s*\n|。", text) if len(p.strip()) > 8]
    abstract_len = parsed.get("sections", {}).get("abstract", {}).get("length", 0)
    keyword_text = parsed.get("sections", {}).get("keywords", {}).get("content_preview", "")
    keyword_count = len(re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]+", keyword_text[:120])) if keyword_text else 0
    formula_count = len(re.findall(r"[\(（]\s*\d+(\.\d+)?\s*[\)）]", text)) + len(re.findall(r"[A-Za-zα-ωΑ-Ω]\s*[=≤≥<>]\s*[-+*/A-Za-z0-9α-ωΑ-Ω]", text))
    table_count = len(re.findall(r"(表\s*\d+|Table\s*\d+)", text, flags=re.IGNORECASE))
    figure_count = len(re.findall(r"(图\s*\d+|Figure\s*\d+)", text, flags=re.IGNORECASE))
    reference_count = len(re.findall(r"\[\d+\]", text))
    assumption_count = len(re.findall(r"假设\s*\d*|假设[一二三四五六七八九十]", text))
    numeric_count = len(re.findall(r"[-+]?\d+(\.\d+)?%?", text))
    math_symbols = len(re.findall(r"[=≤≥∑∏√∞≈≠∈∂α-ωΑ-Ω]", text))
    section_presence = parsed["presence"]
    has = lambda k: 1 if section_presence.get(k, False) else 0
    first_page_text = "\n".join(pdf_data.get("page_texts", [])[:1])
    topic = ""
    m = re.search(r"(选题|题号)\s*([ABC])\s*题?", first_page_text)
    if m:
        topic = m.group(2)
    return {
        "paper_id": pdf_data.get("paper_id"),
        "file_name": pdf_data.get("file_name"),
        "attachment": pdf_data.get("attachment"),
        "topic": topic,
        "page_count": pdf_data.get("page_count", 0),
        "file_size": pdf_data.get("file_size", 0),
        "char_count": char_count,
        "paragraph_count": len(paragraphs),
        "readable_text": int(bool(pdf_data.get("readable_text"))),
        "needs_ocr": int(bool(pdf_data.get("needs_ocr"))),
        "abstract_len": abstract_len,
        "keyword_count": min(keyword_count, 12),
        "section_count": parsed["section_count"],
        "section_coverage_score": parsed["section_coverage"],
        "structure_order_score": parsed["structure_order_score"],
        "has_abstract": has("abstract"),
        "has_keywords": has("keywords"),
        "has_assumptions": has("assumptions"),
        "has_symbols": has("symbols"),
        "has_modeling": has("modeling"),
        "has_solution": has("solution"),
        "has_results": has("results"),
        "has_sensitivity": has("sensitivity"),
        "has_evaluation": has("evaluation"),
        "has_references": has("references"),
        "has_ai_statement": has("ai_statement"),
        "formula_count_regex": formula_count,
        "table_count_regex": table_count,
        "figure_count_regex": figure_count,
        "reference_count": reference_count,
        "assumption_count": assumption_count,
        "logic_connector_count": _count_words(text, LOGIC_WORDS),
        "model_keyword_count": _count_words(text, MODEL_WORDS),
        "algorithm_keyword_count": _count_words(text, ALGO_WORDS),
        "result_keyword_count": _count_words(text, RESULT_WORDS),
        "sensitivity_keyword_count": _count_words(text, SENSITIVITY_WORDS),
        "evaluation_keyword_count": _count_words(text, EVALUATION_WORDS),
        "innovation_keyword_count": _count_words(text, INNOVATION_WORDS),
        "ai_trace_keyword_count": _count_words(text, AI_TRACE_WORDS),
        "math_symbol_density": safe_div(math_symbols * 1000, max(char_count, 1)),
        "numeric_result_density": safe_div(numeric_count * 1000, max(char_count, 1)),
        "logic_connector_density": safe_div(_count_words(text, LOGIC_WORDS) * 1000, max(char_count, 1)),
        "formula_density": safe_div(formula_count * 1000, max(char_count, 1)),
        "table_density": safe_div(table_count * 1000, max(char_count, 1)),
        "figure_density": safe_div(figure_count * 1000, max(char_count, 1)),
    }
