from __future__ import annotations

import re
from typing import Any


SECTION_ALIASES: dict[str, list[str]] = {
    "abstract": ["摘要", "摘 要"],
    "keywords": ["关键词", "关键字"],
    "problem_restatement": ["问题重述", "问题的重述", "问题背景"],
    "problem_analysis": ["问题分析", "问题的分析"],
    "assumptions": ["模型假设", "基本假设", "假设"],
    "symbols": ["符号说明", "符号约定", "变量说明"],
    "modeling": ["模型建立", "模型的建立", "模型构建"],
    "solution": ["模型求解", "模型的求解", "求解", "算法设计"],
    "results": ["结果分析", "结果", "结果展示", "实验结果"],
    "sensitivity": ["灵敏度分析", "敏感性分析"],
    "evaluation": ["模型评价", "模型优缺点", "优缺点", "模型检验"],
    "references": ["参考文献", "参考资料"],
    "appendix": ["附录", "支撑材料"],
    "ai_statement": ["AI工具", "AI 工具", "人工智能工具", "使用声明"],
}

EXPECTED_ORDER = [
    "abstract",
    "keywords",
    "problem_restatement",
    "problem_analysis",
    "assumptions",
    "symbols",
    "modeling",
    "solution",
    "results",
    "sensitivity",
    "evaluation",
    "references",
    "appendix",
]


def _find_section_positions(text: str) -> list[tuple[int, str, str]]:
    positions: list[tuple[int, str, str]] = []
    for key, aliases in SECTION_ALIASES.items():
        for alias in aliases:
            pattern = rf"(^|\n)\s*((第?[一二三四五六七八九十]+[、.．])|(\d+(\.\d+)*[、.．\s]))?\s*{re.escape(alias)}\s*[:：]?"
            for m in re.finditer(pattern, text):
                positions.append((m.start(), key, alias))
    positions.sort(key=lambda x: x[0])
    deduped: list[tuple[int, str, str]] = []
    used_keys: set[str] = set()
    for pos, key, alias in positions:
        if key not in used_keys:
            deduped.append((pos, key, alias))
            used_keys.add(key)
    return deduped


def parse_structure(text: str) -> dict[str, Any]:
    positions = _find_section_positions(text)
    sections: dict[str, dict[str, Any]] = {}
    for i, (pos, key, alias) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        content = text[pos:end].strip()
        sections[key] = {
            "alias": alias,
            "start": pos,
            "end": end,
            "length": len(content),
            "content_preview": content[:300],
        }
    presence = {key: key in sections for key in SECTION_ALIASES}
    order_indices = [EXPECTED_ORDER.index(key) for _, key, _ in positions if key in EXPECTED_ORDER]
    inversions = sum(1 for i in range(len(order_indices)) for j in range(i + 1, len(order_indices)) if order_indices[i] > order_indices[j])
    max_inv = max(1, len(order_indices) * (len(order_indices) - 1) / 2)
    order_score = max(0.0, 1.0 - inversions / max_inv)
    return {
        "sections": sections,
        "presence": presence,
        "section_count": len(sections),
        "section_coverage": sum(1 for k in EXPECTED_ORDER if k in sections) / len(EXPECTED_ORDER),
        "structure_order_score": order_score,
        "detected_order": [key for _, key, _ in positions],
    }


def section_text(parsed: dict[str, Any], key: str, fallback: str = "") -> str:
    return parsed.get("sections", {}).get(key, {}).get("content_preview", fallback)
