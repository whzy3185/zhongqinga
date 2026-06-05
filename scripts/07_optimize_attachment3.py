from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown, md_table
from paper_eval.revision_planner import build_revision_plan
from paper_eval.utils import project_path, read_json, setup_logging


def main() -> None:
    logger = setup_logging("attachment3", project_path("outputs/logs/07_optimize_attachment3.log"))
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    scores = pd.read_csv(project_path("outputs/tables/rule_scores.csv"))
    rows = []
    for _, feat in features[features["attachment"] == "attachment3"].iterrows():
        f = feat.to_dict()
        score = scores[scores["paper_id"] == f["paper_id"]].iloc[0].to_dict()
        pdf_data = read_json(project_path("data/extracted", f"{f['paper_id']}.json"))
        plan = build_revision_plan(pdf_data, f, score)
        rows.append({
            "paper_id": plan["paper_id"],
            "file_name": plan["file_name"],
            "given_grade_prior": plan["given_grade_prior"],
            "model_raw_before_score": plan["model_raw_before_score"],
            "model_raw_before_grade": plan["model_raw_before_grade"],
            "before_score": plan["before_score"],
            "before_grade": plan["before_grade"],
            "ai_trace_score": plan["ai_trace_score"],
            "ai_trace_level": plan["ai_trace_level"],
            "logic_gap_count": plan["logic_gap_count"],
            "predicted_gain": plan["predicted_gain"],
            "after_score_pred": plan["after_score_pred"],
            "after_grade_pred": plan["after_grade_pred"],
            "revision_suggestions": "；".join(plan["revision_suggestions"]),
        })
        gap_text = "\n".join([f"- [{g['severity']}] {g['type']}：{g['description']}" for g in plan["logic_gaps"]]) or "无明显逻辑断层。"
        sug_text = "\n".join([f"- {s}" for s in plan["revision_suggestions"]])
        write_markdown(project_path("outputs/scored_papers", f"{plan['paper_id']}_revision.md"), f"# {plan['paper_id']} 修改方案\n\n- 题面先验等级：{plan['given_grade_prior']}\n- 模型原始初评分：{plan['model_raw_before_score']}（{plan['model_raw_before_grade']}）\n- 校准后优化前得分：{plan['before_score']}（{plan['before_grade']}）\n- AI 辅助程度：{plan['ai_trace_level']}，风险分 {plan['ai_trace_score']}\n- 预测提分：{plan['predicted_gain']}\n- 优化后预测：{plan['after_score_pred']}（{plan['after_grade_pred']}）\n\n## AI 痕迹证据\n\n" + "\n".join([f"- {e}" for e in plan["ai_evidence"]]) + f"\n\n## 逻辑断层\n\n{gap_text}\n\n## 修改建议\n\n{sug_text}\n")
    df = pd.DataFrame(rows)
    df.to_csv(project_path("outputs/tables/attachment3_revision_plan.csv"), index=False, encoding="utf-8-sig")
    report = "# 附件3论文优化结果\n\n" + md_table(df, 10)
    write_markdown(project_path("reports/ATTACHMENT3_OPTIMIZATION.md"), report)
    logger.info("attachment3 revision complete")


if __name__ == "__main__":
    main()
