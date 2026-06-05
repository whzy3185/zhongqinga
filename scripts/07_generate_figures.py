from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown
from paper_eval.utils import ensure_dir, project_path, setup_logging
from paper_eval.visualizer import (
    bar_scores,
    before_after_attachment3,
    dimension_boxplot,
    flowchart,
    grade_distribution,
    heatmap_corr,
    histogram,
    optimization_curve,
    radar,
    weight_comparison,
)


def main() -> None:
    logger = setup_logging("figures", project_path("outputs/logs/07_generate_figures.log"))
    fig_dir = project_path("outputs/figures")
    paper_fig_dir = project_path("paper/figures")
    ensure_dir(fig_dir)
    ensure_dir(paper_fig_dir)
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    scores = pd.read_csv(project_path("outputs/tables/rule_scores.csv"))
    a1 = pd.read_csv(project_path("outputs/tables/attachment1_quality_grades.csv"))
    agent = pd.read_csv(project_path("outputs/tables/agent_scores.csv"))
    weights = pd.read_csv(project_path("outputs/tables/optimized_weights.csv"))
    trace = pd.read_csv(project_path("outputs/tables/optimization_trace.csv"))
    rev = pd.read_csv(project_path("outputs/tables/attachment3_revision_plan.csv"))
    merged = features.merge(scores, on=["paper_id", "file_name", "attachment", "topic"], how="left")
    histogram(features, "page_count", "附件论文页数分布", fig_dir / "page_count_distribution.png")
    histogram(features, "char_count", "附件论文字数分布", fig_dir / "char_count_distribution.png")
    histogram(features, "section_coverage_score", "章节覆盖率分布", fig_dir / "section_coverage_distribution.png")
    bar_scores(a1, fig_dir / "attachment1_total_scores.png", "附件1论文总分柱状图")
    grade_distribution(a1, fig_dir / "attachment1_grade_distribution.png")
    dimension_boxplot(scores, fig_dir / "dimension_score_boxplot.png")
    agent_cols = [c for c in agent.columns if c.endswith("_score") and c.startswith(("Structure", "Logic", "Method", "Evidence", "Integrity"))]
    heatmap_corr(agent, agent_cols, fig_dir / "agent_score_correlation_heatmap.png", "Agent评分相关性热力图")
    heatmap_corr(agent, ["agent_std", "agent_max_gap"] + agent_cols, fig_dir / "agent_disagreement_heatmap.png", "Agent分歧热力图")
    sample = scores.iloc[0]
    radar_scores = {
        "结构": sample["structure_score"],
        "逻辑": sample["logic_score"],
        "方法": sample["method_score"],
        "证据": sample["evidence_score"],
        "表达": sample["expression_score"],
        "创新": sample["innovation_score"],
    }
    radar(radar_scores, fig_dir / "sample_paper_radar.png", f"{sample['paper_id']} 维度雷达图")
    weight_comparison(weights, fig_dir / "weight_comparison.png")
    optimization_curve(trace, fig_dir / "optimization_curve.png")
    before_after_attachment3(rev, fig_dir / "attachment3_before_after_scores.png")
    flowchart(fig_dir / "system_architecture.png", "系统总体架构", ["PDF审计", "文本解析", "特征抽取", "规则评分", "多Agent", "权重优化", "论文输出"])
    flowchart(fig_dir / "multi_agent_flow.png", "多智能体协同评分流程", ["结构Agent", "逻辑Agent", "方法Agent", "证据Agent", "诚信Agent", "融合复核"])
    flowchart(fig_dir / "weight_optimization_flow.png", "权重优化流程", ["初始权重", "目标函数", "网格搜索", "遗传算法", "模拟退火", "最优融合"])
    copied = []
    for png in fig_dir.glob("*.png"):
        shutil.copy2(png, paper_fig_dir / png.name)
        copied.append(png.name)
    lines = ["# 图表清单", ""]
    for name in sorted(copied):
        lines.append(f"- `{name}`")
    write_markdown(project_path("reports/FIGURE_LIST.md"), "\n".join(lines))
    logger.info("figures complete: %d", len(copied))


if __name__ == "__main__":
    main()
