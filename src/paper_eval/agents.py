from __future__ import annotations

import statistics
from typing import Any

from .rule_scorer import dimension_scores
from .utils import clamp, grade_from_score, normalize_weights


class BaseAgent:
    name = "BaseAgent"
    score_key = "score"

    def evidence(self, features: dict[str, Any]) -> tuple[list[str], list[str]]:
        return [], []

    def confidence(self, features: dict[str, Any], score: float) -> float:
        base = 0.78 if int(features.get("readable_text", 0)) else 0.35
        if int(features.get("needs_ocr", 0)):
            base -= 0.18
        if float(features.get("char_count", 0)) < 5000:
            base -= 0.08
        return float(max(0.25, min(0.95, base)))

    def run(self, features: dict[str, Any]) -> dict[str, Any]:
        dims = dimension_scores(features)
        score = self.calculate(features, dims)
        ev, weak = self.evidence(features)
        return {
            "agent": self.name,
            "score": round(clamp(score), 2),
            "confidence": round(self.confidence(features, score), 3),
            "evidence": ev[:5],
            "weakness": weak[:5],
        }

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        return 0.0


class StructureAgent(BaseAgent):
    name = "StructureAgent"

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        return dims["structure"]

    def evidence(self, f: dict[str, Any]) -> tuple[list[str], list[str]]:
        ev = [f"章节覆盖率 {float(f.get('section_coverage_score', 0)):.2f}", f"检测章节数 {int(f.get('section_count', 0))}"]
        weak = []
        for key, name in [("has_assumptions", "模型假设"), ("has_symbols", "符号说明"), ("has_references", "参考文献")]:
            if not int(f.get(key, 0)):
                weak.append(f"未稳定识别{name}")
        return ev, weak


class LogicAgent(BaseAgent):
    name = "LogicAgent"

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        return dims["logic"]

    def evidence(self, f: dict[str, Any]) -> tuple[list[str], list[str]]:
        ev = [f"逻辑连接词密度 {float(f.get('logic_connector_density', 0)):.2f}", f"章节顺序得分 {float(f.get('structure_order_score', 0)):.2f}"]
        weak = []
        if not int(f.get("has_results", 0)):
            weak.append("结果分析链路不足")
        if float(f.get("logic_connector_density", 0)) < 1.0:
            weak.append("逻辑连接词密度偏低")
        return ev, weak


class MethodAgent(BaseAgent):
    name = "MethodAgent"

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        return dims["method"]

    def evidence(self, f: dict[str, Any]) -> tuple[list[str], list[str]]:
        ev = [f"公式线索 {int(f.get('formula_count_regex', 0))}", f"建模关键词 {int(f.get('model_keyword_count', 0))}"]
        weak = []
        if float(f.get("formula_density", 0)) < 0.8:
            weak.append("公式密度偏低")
        if not int(f.get("has_symbols", 0)):
            weak.append("变量或符号解释不足")
        return ev, weak


class EvidenceAgent(BaseAgent):
    name = "EvidenceAgent"

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        return dims["evidence"]

    def evidence(self, f: dict[str, Any]) -> tuple[list[str], list[str]]:
        ev = [f"表格 {int(f.get('table_count_regex', 0))}", f"图形 {int(f.get('figure_count_regex', 0))}", f"灵敏度线索 {int(f.get('sensitivity_keyword_count', 0))}"]
        weak = []
        if int(f.get("table_count_regex", 0)) == 0:
            weak.append("缺少可识别结果表")
        if int(f.get("sensitivity_keyword_count", 0)) == 0:
            weak.append("缺少灵敏度或稳定性分析")
        return ev, weak


class IntegrityAgent(BaseAgent):
    name = "IntegrityAgent"

    def calculate(self, features: dict[str, Any], dims: dict[str, float]) -> float:
        ai_risk_penalty = min(12, float(features.get("ai_trace_keyword_count", 0)) * 1.5)
        page_penalty = max(0, float(features.get("page_count", 0)) - 25) * 0.25
        return dims["expression"] * 0.72 + dims["innovation"] * 0.28 - ai_risk_penalty - page_penalty

    def evidence(self, f: dict[str, Any]) -> tuple[list[str], list[str]]:
        ev = [f"参考文献引用线索 {int(f.get('reference_count', 0))}", f"AI 相关词 {int(f.get('ai_trace_keyword_count', 0))}"]
        weak = []
        if int(f.get("reference_count", 0)) < 3:
            weak.append("参考文献引用偏少")
        if int(f.get("ai_trace_keyword_count", 0)) > 2 and not int(f.get("has_ai_statement", 0)):
            weak.append("出现 AI 相关线索但未识别到明确声明")
        return ev, weak


AGENT_CLASSES = [StructureAgent, LogicAgent, MethodAgent, EvidenceAgent, IntegrityAgent]


def run_agents(features: dict[str, Any]) -> list[dict[str, Any]]:
    return [cls().run(features) for cls in AGENT_CLASSES]


def aggregate(agent_outputs: list[dict[str, Any]], weights: dict[str, float] | None = None) -> dict[str, Any]:
    if weights is None:
        weights = {
            "StructureAgent": 0.18,
            "LogicAgent": 0.18,
            "MethodAgent": 0.24,
            "EvidenceAgent": 0.22,
            "IntegrityAgent": 0.18,
        }
    weights = normalize_weights(weights)
    scores = [float(a["score"]) for a in agent_outputs]
    conf = [float(a["confidence"]) for a in agent_outputs]
    mean_score = statistics.mean(scores) if scores else 0.0
    weighted = sum(float(a["score"]) * weights.get(a["agent"], 0.0) for a in agent_outputs)
    conf_total = sum(conf) or 1.0
    conf_weighted = sum(s * c for s, c in zip(scores, conf)) / conf_total
    std = statistics.pstdev(scores) if len(scores) > 1 else 0.0
    max_gap = max(scores) - min(scores) if scores else 0.0
    return {
        "mean_score": round(mean_score, 2),
        "weighted_score": round(clamp(weighted), 2),
        "confidence_weighted_score": round(clamp(conf_weighted), 2),
        "agent_std": round(std, 2),
        "agent_max_gap": round(max_gap, 2),
        "grade": grade_from_score(weighted),
        "needs_review": bool(max_gap >= 28 or std >= 12),
    }


def review_disagreement(agent_outputs: list[dict[str, Any]]) -> dict[str, Any]:
    sorted_agents = sorted(agent_outputs, key=lambda x: float(x["score"]))
    if not sorted_agents:
        return {"reason": "", "suggestion": "", "adjustment": 0}
    low = sorted_agents[0]
    high = sorted_agents[-1]
    reason = f"{high['agent']} 给出最高分 {high['score']}，{low['agent']} 给出最低分 {low['score']}。"
    suggestion = "建议人工复核低分 Agent 指出的证据缺口，并优先核验 OCR、公式、图表和参考文献识别结果。"
    adjustment = 0
    if "OCR" in " ".join(low.get("weakness", [])):
        adjustment = 2
    return {"reason": reason, "suggestion": suggestion, "adjustment": adjustment}
