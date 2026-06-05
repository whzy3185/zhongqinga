from __future__ import annotations

from typing import Any


def detect_logic_gaps(features: dict[str, Any]) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    if not int(features.get("has_assumptions", 0)):
        gaps.append({"type": "假设缺口", "severity": "高", "description": "未稳定识别模型假设，问题条件到模型约束的衔接不足。"})
    if not int(features.get("has_symbols", 0)):
        gaps.append({"type": "变量缺口", "severity": "高", "description": "未稳定识别符号说明，公式变量可解释性不足。"})
    if float(features.get("formula_density", 0)) < 0.8:
        gaps.append({"type": "推导缺口", "severity": "中", "description": "公式密度偏低，模型从文字描述到数学表达的过渡不足。"})
    if int(features.get("table_count_regex", 0)) == 0 and int(features.get("figure_count_regex", 0)) == 0:
        gaps.append({"type": "结果证据缺口", "severity": "高", "description": "未识别到图表结果，结论缺少可核验数值证据。"})
    if int(features.get("sensitivity_keyword_count", 0)) == 0:
        gaps.append({"type": "稳定性缺口", "severity": "中", "description": "未识别灵敏度、稳定性或鲁棒性分析。"})
    if float(features.get("logic_connector_density", 0)) < 1.0:
        gaps.append({"type": "逻辑衔接缺口", "severity": "中", "description": "逻辑连接词密度偏低，章节间承接可能不足。"})
    if int(features.get("reference_count", 0)) < 3:
        gaps.append({"type": "引用缺口", "severity": "中", "description": "参考文献或正文引用较少，规范依据不足。"})
    return gaps
