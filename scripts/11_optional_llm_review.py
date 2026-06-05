from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.llm_judge import OptionalLLMJudgeAgent
from paper_eval.report_writer import md_table, write_markdown
from paper_eval.utils import project_path, setup_logging


def main() -> None:
    logger = setup_logging("optional_llm_review", project_path("outputs/logs/11_optional_llm_review.log"))
    rule = pd.read_csv(project_path("outputs/tables/rule_scores.csv"))
    agent = pd.read_csv(project_path("outputs/tables/agent_scores.csv"))
    judge = OptionalLLMJudgeAgent()
    rows = []
    for _, r in rule.iterrows():
        a = agent[agent["paper_id"] == r["paper_id"]]
        if a.empty:
            continue
        rows.append(judge.review(r["paper_id"], r.to_dict(), a.iloc[0].to_dict()))
    out = pd.DataFrame(rows)
    out.to_csv(project_path("outputs/tables/optional_llm_review.csv"), index=False, encoding="utf-8-sig")
    report = """# 可选 LLMJudgeAgent 复核说明

本模块仅提供可选 LLM 评审接口和本地一致性复核，不调用任何外部 API。默认结论来自规则评分与多智能体融合评分的差异，用于定位需要人工复核的样本。

## 设计原则

- 本地规则评分和多 Agent 评分是主评分来源。
- LLMJudgeAgent 只可作为解释增强或复核建议。
- 若未来启用外部 LLM API，必须记录模型、版本、提示词、调用日期、采纳内容和人工修改情况。

## 复核结果预览

""" + md_table(out.head(20), 20)
    write_markdown(project_path("reports/OPTIONAL_LLM_JUDGE.md"), report)
    logger.info("optional llm review complete: %d rows", len(out))


if __name__ == "__main__":
    main()
