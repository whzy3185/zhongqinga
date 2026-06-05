from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown, md_table
from paper_eval.rule_scorer import score_explanation, score_paper
from paper_eval.utils import project_path, setup_logging


def main() -> None:
    logger = setup_logging("rule_score", project_path("outputs/logs/03_rule_score.log"))
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    rows = []
    for _, feat in features.iterrows():
        f = feat.to_dict()
        score = score_paper(f)
        rows.append(score)
        explanation = score_explanation(f, score)
        write_markdown(project_path("outputs/scored_papers", f"{score['paper_id']}_score.md"), f"# {score['paper_id']} 规则评分\n\n{explanation}\n\n## 维度分\n\n{md_table(pd.DataFrame([score]))}\n")
    scores = pd.DataFrame(rows)
    scores.to_csv(project_path("outputs/tables/rule_scores.csv"), index=False, encoding="utf-8-sig")
    a1 = scores[scores["attachment"] == "attachment1"].sort_values("total_score", ascending=False)
    a1.to_csv(project_path("outputs/tables/attachment1_quality_grades.csv"), index=False, encoding="utf-8-sig")
    report = "# 规则评分基线模型\n\n评分采用六维加权模型，分级为优秀、良好、中等、及格、不及格。\n\n## 附件1分级预览\n\n" + md_table(a1, 30)
    write_markdown(project_path("reports/RULE_BASELINE.md"), report)
    logger.info("scored %d papers", len(scores))


if __name__ == "__main__":
    main()
