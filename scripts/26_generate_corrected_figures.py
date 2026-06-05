from __future__ import annotations

import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.utils import ensure_dir, setup_logging
from paper_eval.visualizer import setup_chinese_font


FIGURE_DIR = ROOT / "outputs/figures"
PAPER_FIGURE_DIR = ROOT / "paper/figures"


def save(name: str) -> None:
    ensure_dir(FIGURE_DIR)
    ensure_dir(PAPER_FIGURE_DIR)
    path = FIGURE_DIR / name
    plt.tight_layout()
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    shutil.copy2(path, PAPER_FIGURE_DIR / name)


def raw_vs_corrected(scores: pd.DataFrame) -> None:
    setup_chinese_font()
    plt.figure(figsize=(8, 6))
    sns.scatterplot(data=scores, x="raw_score", y="corrected_score", hue="attachment", s=70, alpha=0.85)
    lim_min = min(scores["raw_score"].min(), scores["corrected_score"].min()) - 3
    lim_max = max(scores["raw_score"].max(), scores["corrected_score"].max()) + 3
    plt.plot([lim_min, lim_max], [lim_min, lim_max], "--", color="#666", linewidth=1)
    target = scores[scores["paper_id"] == "a3_3-3"].iloc[0]
    plt.scatter([target["raw_score"]], [target["corrected_score"]], s=170, facecolors="none", edgecolors="#c0392b", linewidths=2.5)
    plt.text(target["raw_score"] + 0.6, target["corrected_score"] - 1.2, "3-3 原始优秀冲突", color="#c0392b")
    plt.xlabel("原始规则分")
    plt.ylabel("修正评分")
    plt.title("原始规则分与修正评分对比")
    plt.xlim(lim_min, lim_max)
    plt.ylim(lim_min, lim_max)
    save("raw_vs_corrected_scores.png")


def attachment3_comparison(rev: pd.DataFrame) -> None:
    setup_chinese_font()
    plot_df = rev[
        [
            "paper_id",
            "raw_score",
            "corrected_score",
            "corrected_before_score",
            "corrected_after_score_pred",
        ]
    ].rename(
        columns={
            "raw_score": "原始规则分",
            "corrected_score": "修正评分",
            "corrected_before_score": "题面先验基准分",
            "corrected_after_score_pred": "修正后预测分",
        }
    )
    long = plot_df.melt(id_vars="paper_id", var_name="score_type", value_name="score")
    plt.figure(figsize=(9, 5.4))
    sns.barplot(data=long, x="paper_id", y="score", hue="score_type", palette="Set2")
    plt.axhspan(65, 75, color="#f7dc6f", alpha=0.18, label="中等区间")
    plt.axhline(85, color="#c0392b", linestyle="--", linewidth=1, label="优秀阈值")
    plt.title("附件3原始评分、修正评分与先验基准对比")
    plt.xlabel("附件3论文")
    plt.ylabel("分数")
    plt.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0))
    save("attachment3_raw_corrected_prior.png")


def validity_distribution(scores: pd.DataFrame) -> None:
    setup_chinese_font()
    plt.figure(figsize=(8, 5))
    sns.histplot(scores["g_valid"], bins=12, kde=True, color="#2f6f73")
    target = scores.loc[scores["paper_id"] == "a3_3-3", "g_valid"].iloc[0]
    plt.axvline(target, color="#c0392b", linestyle="--", linewidth=1.6, label=f"3-3: {target:.2f}")
    plt.title("有效性门控 G_valid 分布")
    plt.xlabel("G_valid")
    plt.ylabel("论文数量")
    plt.legend()
    save("validity_gate_distribution.png")


def quantity_vs_validity(scores: pd.DataFrame) -> None:
    setup_chinese_font()
    plt.figure(figsize=(8, 6))
    sns.scatterplot(
        data=scores,
        x="quantity_proxy_score",
        y="g_valid",
        hue="attachment",
        size="raw_score",
        sizes=(35, 130),
        alpha=0.82,
    )
    target = scores[scores["paper_id"] == "a3_3-3"].iloc[0]
    plt.scatter([target["quantity_proxy_score"]], [target["g_valid"]], s=190, facecolors="none", edgecolors="#c0392b", linewidths=2.5)
    plt.text(target["quantity_proxy_score"] - 0.18, target["g_valid"] + 0.035, "3-3 数量高但需门控", color="#c0392b")
    plt.xlabel("数量型代理综合分")
    plt.ylabel("有效性门控 G_valid")
    plt.title("数量型特征不等于有效质量")
    plt.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0))
    save("quantity_vs_validity_scatter.png")


def grade_change_heatmap(scores: pd.DataFrame) -> None:
    setup_chinese_font()
    order = ["优秀", "良好", "中等", "及格", "不及格"]
    table = pd.crosstab(scores["raw_grade"], scores["corrected_grade"]).reindex(index=order, columns=order, fill_value=0)
    plt.figure(figsize=(7, 5.5))
    sns.heatmap(table, annot=True, fmt="d", cmap="YlGnBu", cbar=False)
    plt.title("旧等级与修正等级变化热力图")
    plt.xlabel("修正等级")
    plt.ylabel("原始等级")
    save("grade_change_heatmap.png")


def main() -> None:
    logger = setup_logging("generate_corrected_figures", ROOT / "outputs/logs/26_generate_corrected_figures.log")
    scores = pd.read_csv(ROOT / "outputs/tables/corrected_scores.csv")
    rev = pd.read_csv(ROOT / "outputs/tables/attachment3_corrected_revision_plan.csv")
    raw_vs_corrected(scores)
    attachment3_comparison(rev)
    validity_distribution(scores)
    quantity_vs_validity(scores)
    grade_change_heatmap(scores)
    report = """# 修正模型图表清单

| 图 | 文件 | 说明 |
|---|---|---|
| 1 | raw_vs_corrected_scores.png | 全部论文原始规则分与修正评分对比，突出 3-3 原始优秀冲突。 |
| 2 | attachment3_raw_corrected_prior.png | 附件 3 三篇论文的原始分、修正分、题面先验基准分和优化后预测分。 |
| 3 | validity_gate_distribution.png | 有效性门控 G_valid 的全体分布。 |
| 4 | quantity_vs_validity_scatter.png | 数量型代理分与有效性门控的关系，说明数量高不等于质量高。 |
| 5 | grade_change_heatmap.png | 旧等级与修正等级之间的迁移矩阵。 |
"""
    (ROOT / "reports/CORRECTED_FIGURE_LIST.md").write_text(report, encoding="utf-8")
    logger.info("corrected figures generated")


if __name__ == "__main__":
    main()
