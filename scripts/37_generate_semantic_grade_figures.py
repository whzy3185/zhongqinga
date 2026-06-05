from __future__ import annotations

import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.semantic_calibrator import GRADE_ORDER
from paper_eval.utils import ensure_dir, setup_logging


plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

COLORS = {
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
    paper_path = ROOT / "paper/figures" / path.name
    ensure_dir(paper_path.parent)
    shutil.copy2(path, paper_path)


def main() -> None:
    logger = setup_logging("generate_semantic_grade_figures", ROOT / "outputs/logs/37_generate_semantic_grade_figures.log")
    tables = ROOT / "outputs/tables"
    figures = ROOT / "outputs/figures"
    final = pd.read_csv(tables / "attachment1_problem1_semantic_final_grades.csv").sort_values("semantic_final_score", ascending=False)
    candidates = pd.read_csv(tables / "problem1_semantic_calibration_candidates.csv")
    centers = pd.read_csv(tables / "problem1_semantic_grade_centers.csv")

    counts = final["semantic_final_grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)
    plt.figure(figsize=(8, 5))
    plt.bar(counts.index, counts.values, color=[COLORS[g] for g in counts.index])
    plt.title("问题一：等级语义校准后最终分布")
    plt.ylabel("论文篇数")
    for idx, value in enumerate(counts.values):
        plt.text(idx, value + 0.1, str(int(value)), ha="center", va="bottom")
    save_fig(figures / "problem1_semantic_grade_distribution.png")

    x = np.arange(len(final))
    plt.figure(figsize=(15, 6))
    plt.plot(x, final["p1_final_score"], marker="o", label="S_p1_final")
    plt.plot(x, final["semantic_final_score"], marker="^", label="semantic_final_score")
    plt.xticks(x, final["paper_id"], rotation=70, fontsize=8)
    plt.ylabel("分数")
    plt.title("问题一：S_p1_final 与语义校准分对比")
    plt.grid(axis="y", alpha=0.25)
    plt.legend()
    save_fig(figures / "problem1_semantic_score_comparison.png")

    plt.figure(figsize=(9, 5))
    width = 0.35
    x = np.arange(len(centers))
    plt.bar(x - width / 2, centers["p1_final_score_mean"], width=width, label="S_p1_final 中心")
    plt.bar(x + width / 2, centers["semantic_final_score_mean"], width=width, label="semantic 中心")
    plt.xticks(x, centers["semantic_final_grade"])
    plt.ylabel("等级中心")
    plt.title("问题一：语义校准前后等级中心对比")
    plt.legend()
    save_fig(figures / "problem1_grade_centers_comparison.png")

    plt.figure(figsize=(12, 5))
    plot_df = candidates.sort_values("total_objective", ascending=True)
    colors = ["#2E7D32" if bool(v) else "#90A4AE" for v in plot_df["selected"]]
    plt.bar(plot_df["method"], plot_df["total_objective"], color=colors)
    plt.ylabel("目标函数值（越小越好）")
    plt.title("问题一：等级语义校准候选方法比较")
    plt.xticks(rotation=35, ha="right", fontsize=8)
    save_fig(figures / "problem1_calibration_method_comparison.png")

    fig_list = pd.DataFrame(
        [
            {"figure": "problem1_semantic_grade_distribution.png", "description": "语义校准后附件 1 最终等级分布。"},
            {"figure": "problem1_semantic_score_comparison.png", "description": "S_p1_final 与 semantic_final_score 的逐篇对比。"},
            {"figure": "problem1_grade_centers_comparison.png", "description": "语义校准前后等级中心对比。"},
            {"figure": "problem1_calibration_method_comparison.png", "description": "候选校准方法目标函数比较。"},
        ]
    )
    fig_list.to_csv(tables / "problem1_semantic_figure_list.csv", index=False, encoding="utf-8-sig")
    logger.info("semantic grade figures generated: %d", len(fig_list))


if __name__ == "__main__":
    main()

