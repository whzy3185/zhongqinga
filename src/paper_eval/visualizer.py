from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
import seaborn as sns

from .utils import ensure_dir


def setup_chinese_font() -> None:
    sns.set_style("whitegrid")
    family = "Microsoft YaHei"
    for font_path in [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]:
        if font_path.exists():
            try:
                font_manager.fontManager.addfont(str(font_path))
                family = font_manager.FontProperties(fname=str(font_path)).get_name()
                break
            except Exception:
                continue
    plt.rcParams["font.family"] = family
    plt.rcParams["font.sans-serif"] = [family, "Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    sns.set_theme(style="whitegrid", font=family)


def savefig(path: str | Path) -> None:
    path = Path(path)
    ensure_dir(path.parent)
    plt.tight_layout()
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()


def histogram(df: pd.DataFrame, col: str, title: str, path: str | Path) -> None:
    setup_chinese_font()
    plt.figure(figsize=(8, 4.8))
    sns.histplot(df[col].dropna(), kde=True, color="#2f6f73")
    plt.title(title)
    plt.xlabel(col)
    plt.ylabel("论文数量")
    savefig(path)


def bar_scores(df: pd.DataFrame, path: str | Path, title: str = "论文总分柱状图") -> None:
    setup_chinese_font()
    data = df.sort_values("total_score", ascending=False)
    plt.figure(figsize=(12, 5))
    sns.barplot(data=data, x="paper_id", y="total_score", hue="grade", dodge=False)
    plt.xticks(rotation=70, ha="right")
    plt.title(title)
    plt.xlabel("论文编号")
    plt.ylabel("总分")
    savefig(path)


def grade_distribution(df: pd.DataFrame, path: str | Path) -> None:
    setup_chinese_font()
    order = ["优秀", "良好", "中等", "及格", "不及格"]
    counts = df["grade"].value_counts().reindex(order, fill_value=0)
    plt.figure(figsize=(7, 4.8))
    sns.barplot(x=counts.index, y=counts.values, hue=counts.index, palette="Set2", legend=False)
    plt.title("附件论文五级质量分布")
    plt.xlabel("质量等级")
    plt.ylabel("数量")
    savefig(path)


def dimension_boxplot(df: pd.DataFrame, path: str | Path) -> None:
    setup_chinese_font()
    cols = [c for c in df.columns if c.endswith("_score") and c != "total_score"]
    long = df[["paper_id"] + cols].melt(id_vars="paper_id", var_name="dimension", value_name="score")
    plt.figure(figsize=(10, 5))
    sns.boxplot(data=long, x="dimension", y="score", hue="dimension", palette="Set3", legend=False)
    plt.xticks(rotation=30, ha="right")
    plt.title("各维度得分箱线图")
    plt.xlabel("维度")
    plt.ylabel("得分")
    savefig(path)


def heatmap_corr(df: pd.DataFrame, cols: list[str], path: str | Path, title: str) -> None:
    setup_chinese_font()
    corr = df[cols].corr(method="spearman").fillna(0)
    plt.figure(figsize=(9, 7))
    sns.heatmap(corr, cmap="vlag", center=0, annot=False)
    plt.title(title)
    savefig(path)


def radar(scores: dict[str, float], path: str | Path, title: str) -> None:
    setup_chinese_font()
    labels = list(scores.keys())
    values = list(scores.values())
    values += values[:1]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]
    fig = plt.figure(figsize=(6, 6))
    ax = plt.subplot(111, polar=True)
    ax.plot(angles, values, color="#7a4e2d", linewidth=2)
    ax.fill(angles, values, color="#c08a5b", alpha=0.25)
    ax.set_thetagrids(np.degrees(angles[:-1]), labels)
    ax.set_ylim(0, 100)
    ax.set_title(title)
    savefig(path)


def weight_comparison(weights_df: pd.DataFrame, path: str | Path) -> None:
    setup_chinese_font()
    long = weights_df.melt(id_vars="method", var_name="agent", value_name="weight")
    long = long[long["agent"].str.endswith("Agent")]
    plt.figure(figsize=(9, 5))
    sns.barplot(data=long, x="agent", y="weight", hue="method")
    plt.xticks(rotation=25, ha="right")
    plt.title("不同优化算法的 Agent 权重")
    plt.xlabel("Agent")
    plt.ylabel("权重")
    savefig(path)


def optimization_curve(trace_df: pd.DataFrame, path: str | Path) -> None:
    setup_chinese_font()
    plt.figure(figsize=(9, 5))
    sns.lineplot(data=trace_df, x="iteration", y="objective", hue="method")
    plt.title("权重优化收敛曲线")
    plt.xlabel("迭代次数")
    plt.ylabel("目标函数")
    savefig(path)


def before_after_attachment3(df: pd.DataFrame, path: str | Path) -> None:
    setup_chinese_font()
    long = df[["paper_id", "before_score", "after_score_pred"]].melt(id_vars="paper_id", var_name="stage", value_name="score")
    plt.figure(figsize=(8, 5))
    sns.barplot(data=long, x="paper_id", y="score", hue="stage", palette=["#657a9b", "#d18c45"])
    plt.title("附件3优化前后预测得分对比")
    plt.xlabel("论文编号")
    plt.ylabel("得分")
    savefig(path)


def flowchart(path: str | Path, title: str, boxes: list[str]) -> None:
    setup_chinese_font()
    plt.figure(figsize=(12, 3.8))
    ax = plt.gca()
    ax.axis("off")
    xs = np.linspace(0.08, 0.92, len(boxes))
    for i, (x, box) in enumerate(zip(xs, boxes)):
        ax.text(x, 0.55, box, ha="center", va="center", fontsize=11,
                bbox=dict(boxstyle="round,pad=0.35", fc="#eef2f0", ec="#3f6b5f", lw=1.4))
        if i < len(boxes) - 1:
            ax.annotate("", xy=(xs[i + 1] - 0.055, 0.55), xytext=(x + 0.055, 0.55),
                        arrowprops=dict(arrowstyle="->", color="#3f6b5f", lw=1.4))
    ax.set_title(title, fontsize=14)
    savefig(path)
