from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.ml_scorer import bootstrap_stability, feature_importance, feature_quality_relation, train_weak_regressors
from paper_eval.report_writer import write_markdown, md_table
from paper_eval.visualizer import setup_chinese_font, savefig
from paper_eval.utils import project_path, setup_logging


def main() -> None:
    logger = setup_logging("ml", project_path("outputs/logs/04_train_ml_baseline.log"))
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    scores = pd.read_csv(project_path("outputs/tables/rule_scores.csv"))
    df = features.merge(scores[["paper_id", "total_score", "grade"]], on="paper_id", how="left")
    metrics, preds = train_weak_regressors(df)
    metrics.to_csv(project_path("outputs/tables/ml_metrics.csv"), index=False, encoding="utf-8-sig")
    preds.to_csv(project_path("outputs/tables/ml_predictions.csv"), index=False, encoding="utf-8-sig")
    imp = feature_importance(df)
    imp.to_csv(project_path("outputs/tables/feature_importance.csv"), index=False, encoding="utf-8-sig")
    setup_chinese_font()
    plt.figure(figsize=(8, 6))
    sns.barplot(data=imp.head(15), x="importance", y="feature", color="#4f7f91")
    plt.title("弱监督模型特征重要性")
    savefig(project_path("outputs/figures/feature_importance.png"))

    a2 = df[df["attachment"] == "attachment2"].copy()
    rel = feature_quality_relation(a2)
    stab = bootstrap_stability(a2)
    rel.to_csv(project_path("outputs/tables/attachment2_feature_quality_relation.csv"), index=False, encoding="utf-8-sig")
    stab.to_csv(project_path("outputs/tables/attachment2_prediction_stability.csv"), index=False, encoding="utf-8-sig")
    report = f"""# 弱监督机器学习与附件2关联分析

题面未提供专家评分，因此本阶段以规则评分作为弱质量标签。所有 MAE、RMSE 和 Spearman 仅衡量模型对弱标签的拟合与稳定性，不代表真实专家评分准确率。

## 弱监督预测指标

{md_table(metrics)}

## 附件2关键特征相关

{md_table(rel.head(12), 12)}

## Bootstrap 稳定性

{md_table(stab.head(12), 12)}
"""
    write_markdown(project_path("reports/ML_BASELINE.md"), report)
    logger.info("ml baseline complete")


if __name__ == "__main__":
    main()
