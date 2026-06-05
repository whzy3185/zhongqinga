from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class LLMJudgeConfig:
    enabled: bool = False
    provider: str = "disabled"
    model: str = "none"


class OptionalLLMJudgeAgent:
    """Optional interface for future LLM judging.

    The competition workflow is fully local by default. This class deliberately
    does not call an external API. It records how an LLM judge would be used and
    returns a local consistency review from rule and multi-agent scores.
    """

    name = "OptionalLLMJudgeAgent"

    def __init__(self, config: LLMJudgeConfig | None = None):
        self.config = config or LLMJudgeConfig()

    def review(self, paper_id: str, rule_score: dict[str, Any], agent_score: dict[str, Any]) -> dict[str, Any]:
        rule_total = float(rule_score.get("total_score", 0))
        agent_total = float(agent_score.get("weighted_score", 0))
        gap = abs(rule_total - agent_total)
        if gap >= 12:
            conclusion = "规则评分与多智能体融合分差异较大，建议人工复核结构识别、OCR 状态和维度证据。"
            risk = "高"
        elif gap >= 6:
            conclusion = "规则评分与多智能体融合分存在中等差异，建议检查低分维度解释是否充分。"
            risk = "中"
        else:
            conclusion = "规则评分与多智能体融合分基本一致，可作为稳定弱监督结果。"
            risk = "低"
        return {
            "paper_id": paper_id,
            "agent": self.name,
            "enabled": self.config.enabled,
            "provider": self.config.provider,
            "model": self.config.model,
            "rule_total_score": round(rule_total, 2),
            "agent_weighted_score": round(agent_total, 2),
            "score_gap": round(gap, 2),
            "review_risk": risk,
            "conclusion": conclusion,
            "external_api_called": False,
        }
