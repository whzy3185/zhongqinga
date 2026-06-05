from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.agents import AGENT_CLASSES, aggregate, review_disagreement, run_agents
from paper_eval.report_writer import write_markdown, md_table
from paper_eval.utils import project_path, setup_logging


def main() -> None:
    logger = setup_logging("agents", project_path("outputs/logs/05_run_multi_agent_score.log"))
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    rows = []
    disagreements = []
    for _, feat in features.iterrows():
        f = feat.to_dict()
        outputs = run_agents(f)
        agg = aggregate(outputs)
        row = {"paper_id": f["paper_id"], "file_name": f["file_name"], "attachment": f["attachment"], **agg}
        for out in outputs:
            row[f"{out['agent']}_score"] = out["score"]
            row[f"{out['agent']}_confidence"] = out["confidence"]
        rows.append(row)
        review = review_disagreement(outputs) if agg["needs_review"] else {"reason": "分歧未超过阈值", "suggestion": "无需额外复核", "adjustment": 0}
        disagreements.append({"paper_id": f["paper_id"], "agent_std": agg["agent_std"], "agent_max_gap": agg["agent_max_gap"], "needs_review": agg["needs_review"], **review})
        agent_table = pd.DataFrame(outputs)
        write_markdown(project_path("outputs/scored_papers", f"{f['paper_id']}_agent_review.md"), f"# {f['paper_id']} 多智能体评审\n\n## Agent 输出\n\n{md_table(agent_table)}\n\n## 汇总\n\n{md_table(pd.DataFrame([agg]))}\n\n## 复核建议\n\n{review['reason']}\n\n{review['suggestion']}\n")
    agent_scores = pd.DataFrame(rows)
    disag = pd.DataFrame(disagreements)
    agent_scores.to_csv(project_path("outputs/tables/agent_scores.csv"), index=False, encoding="utf-8-sig")
    disag.to_csv(project_path("outputs/tables/agent_disagreement.csv"), index=False, encoding="utf-8-sig")
    flow = "PDF结构化结果 -> 结构Agent/逻辑Agent/方法Agent/证据Agent/诚信Agent -> 加权融合 -> 分歧检测 -> 复核建议。"
    report = "# 多智能体评分系统设计\n\n" + flow + "\n\n## 评分预览\n\n" + md_table(agent_scores.head(12), 12) + "\n\n## 分歧预览\n\n" + md_table(disag.head(12), 12)
    write_markdown(project_path("reports/MULTI_AGENT_DESIGN.md"), report)
    logger.info("agent scoring complete")


if __name__ == "__main__":
    main()
