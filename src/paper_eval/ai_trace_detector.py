from __future__ import annotations

import re
from typing import Any


GENERIC_PATTERNS = [
    "具有重要意义", "提供理论依据", "提供实践参考", "综上所述", "进一步提升",
    "具有较强的可操作性", "为相关研究提供", "奠定基础", "系统性分析",
]
AI_TOOL_PATTERNS = ["ChatGPT", "DeepSeek", "Claude", "Gemini", "文心", "通义", "Kimi", "豆包", "AI 工具", "人工智能工具"]


def detect_ai_trace(text: str, features: dict[str, Any]) -> dict[str, Any]:
    generic_count = sum(len(re.findall(re.escape(p), text)) for p in GENERIC_PATTERNS)
    tool_count = sum(len(re.findall(re.escape(p), text, flags=re.IGNORECASE)) for p in AI_TOOL_PATTERNS)
    sentence_like = re.split(r"[。！？；\n]", text)
    sentence_like = [s.strip() for s in sentence_like if len(s.strip()) > 12]
    repeated_prefix = 0
    prefixes = {}
    for s in sentence_like:
        prefix = s[:8]
        prefixes[prefix] = prefixes.get(prefix, 0) + 1
    repeated_prefix = sum(v for v in prefixes.values() if v >= 3)
    long_uniform = sum(1 for s in sentence_like if 60 <= len(s) <= 120)
    uniform_ratio = long_uniform / max(1, len(sentence_like))
    no_ai_statement_penalty = 12 if tool_count > 0 and not int(features.get("has_ai_statement", 0)) else 0
    raw = generic_count * 2.2 + tool_count * 8 + repeated_prefix * 1.5 + uniform_ratio * 30 + no_ai_statement_penalty
    score = min(100, raw)
    if score >= 60:
        level = "高"
    elif score >= 30:
        level = "中"
    else:
        level = "低"
    evidence = [
        f"模板化表达出现 {generic_count} 次",
        f"AI 工具相关词出现 {tool_count} 次",
        f"重复句首线索 {repeated_prefix} 个",
        f"均匀长句比例 {uniform_ratio:.2f}",
    ]
    return {"ai_trace_score": round(score, 2), "ai_trace_level": level, "evidence": evidence}
