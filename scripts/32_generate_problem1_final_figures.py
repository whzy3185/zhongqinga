from __future__ import annotations

import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.problem1_final_scorer import GRADE_ORDER
from paper_eval.utils import ensure_dir, setup_logging


plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

GRADE_COLORS = {
    "优秀": "#2E7D32",
    "良好": "#1976D2",
    "中等": "#F9A825",
    "及格": "#EF6C00",
    "不及格": "#C62828",
}


def save_fig(path: Path) -> None:
    ensure_dir(path.parent)
    plt.tight_layout()
    plt.savefig(path, dpi=220)
    plt.close()
    paper_path = ROOT / "paper" / "figures" / path.name
    ensure_dir(paper_path.parent)
    shutil.copy2(path, paper_path)


def main() -> None:
    logger = setup_logging("generate_problem1_final_figures", ROOT / "outputs/logs/32_generate_problem1_final_figures.log")
    tables = ROOT / "outputs/tables"
    figures = ROOT / "outputs/figures"
    final = pd.read_csv(tables / "attachment1_problem1_final_grades.csv").sort_values("p1_final_score", ascending=False)
    methods = pd.read_csv(tables / "problem1_grade_methods_comparison.csv")

    x = np.arange(len(final))
    labels = final["paper_id"].tolist()

    plt.figure(figsize=(15, 6))
    plt.plot(x, final["raw_score"], marker="o", linewidth=1.8, label="raw_score")
    plt.plot(x, final["corrected_score"], marker="s", linewidth=1.8, label="corrected_score")
    plt.plot(x, final["p1_final_score"], marker="^", linewidth=2.2, label="S_p1_final")
    plt.xticks(x, labels, rotation=70, fontsize=8)
    plt.ylabel("分数")
    plt.title("问题一：raw、corrected 与 S_p1_final 分数对比")
    plt.grid(axis="y", alpha=0.25)
    plt.legend()
    save_fig(figures / "problem1_raw_corrected_final_scores.png")

    dist_rows = []
    for name, col in [
        ("raw_grade", "raw_grade"),
        ("corrected_grade", "corrected_grade"),
        ("final_grade", "final_grade"),
    ]:
        counts = final[col].value_counts().to_dict()
        for grade in GRADE_ORDER:
            dist_rows.append({"method": name, "grade": grade, "count": counts.get(grade, 0)})
    dist = pd.DataFrame(dist_rows)
    pivot = dist.pivot(index="method", columns="grade", values="count").reindex(
        ["raw_grade", "corrected_grade", "final_grade"]
    )[GRADE_ORDER]
    ax = pivot.plot(kind="bar", stacked=False, figsize=(10, 5), color=[GRADE_COLORS[g] for g in GRADE_ORDER])
    ax.set_title("问题一：三种评分口径的等级分布对比")
    ax.set_ylabel("论文篇数")
    ax.set_xlabel("")
    ax.legend(title="等级")
    plt.xticks(rotation=0)
    save_fig(figures / "problem1_grade_distribution_comparison.png")

    counts = final["final_grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)
    plt.figure(figsize=(8, 5))
    plt.bar(counts.index, counts.values, color=[GRADE_COLORS[g] for g in counts.index])
    plt.title("问题一：KMeans 聚类最终分级分布")
    plt.ylabel("论文篇数")
    for idx, value in enumerate(counts.values):
        plt.text(idx, value + 0.1, str(int(value)), ha="center", va="bottom")
    save_fig(figures / "problem1_cluster_grade_distribution.png")

    rank_df = final[["paper_id", "raw_score", "corrected_score", "p1_final_score"]].copy()
    for col in ["raw_score", "corrected_score", "p1_final_score"]:
        rank_df[col + "_rank"] = rank_df[col].rank(ascending=False, method="min")
    rank_df = rank_df.sort_values("p1_final_score_rank")
    x = np.arange(len(rank_df))
    plt.figure(figsize=(15, 6))
    plt.plot(x, rank_df["raw_score_rank"], marker="o", label="raw_score 排名")
    plt.plot(x, rank_df["corrected_score_rank"], marker="s", label="corrected_score 排名")
    plt.plot(x, rank_df["p1_final_score_rank"], marker="^", linewidth=2.2, label="S_p1_final 排名")
    plt.xticks(x, rank_df["paper_id"], rotation=70, fontsize=8)
    plt.gca().invert_yaxis()
    plt.ylabel("排名（越高越好）")
    plt.title("问题一：三种分数排序对比")
    plt.grid(axis="y", alpha=0.25)
    plt.legend()
    save_fig(figures / "problem1_score_rank_comparison.png")

    figure_list = pd.DataFrame(
        [
            {
                "figure": "problem1_raw_corrected_final_scores.png",
                "description": "展示 raw_score、corrected_score 与 S_p1_final 的逐篇对比。",
            },
            {
                "figure": "problem1_grade_distribution_comparison.png",
                "description": "展示 raw、corrected、final 三种评分口径的等级分布差异。",
            },
            {
                "figure": "problem1_cluster_grade_distribution.png",
                "description": "展示 KMeans 聚类后的问题一最终分级分布。",
            },
            {
                "figure": "problem1_score_rank_comparison.png",
                "description": "展示 S_p1_final 对 raw_score 排序的保留与有效性校正。",
            },
        ]
    )
    figure_list.to_csv(tables / "problem1_final_figure_list.csv", index=False, encoding="utf-8-sig")
    logger.info("problem1 figures generated: %d", len(figure_list))


if __name__ == "__main__":
    main()

