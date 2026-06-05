from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.optimizer import compare_methods, objective, weighted_scores
from paper_eval.report_writer import write_markdown, md_table
from paper_eval.utils import project_path, setup_logging


def main() -> None:
    logger = setup_logging("optimize", project_path("outputs/logs/06_optimize_weights.log"))
    agent_scores = pd.read_csv(project_path("outputs/tables/agent_scores.csv"))
    comparison, trace = compare_methods(agent_scores)
    comparison.to_csv(project_path("outputs/tables/optimized_weights.csv"), index=False, encoding="utf-8-sig")
    comparison.to_csv(project_path("outputs/tables/optimization_comparison.csv"), index=False, encoding="utf-8-sig")
    trace.to_csv(project_path("outputs/tables/optimization_trace.csv"), index=False, encoding="utf-8-sig")
    best = comparison.iloc[0]
    report = f"""# 权重优化结果

无真实专家标签时，目标函数兼顾区分度、权重熵、Agent 一致性和 Bootstrap 稳定性。三种优化方法均已运行：Grid Search、Genetic Algorithm、Simulated Annealing。

## 算法对比

{md_table(comparison)}

## 最优方法

最优方法为 `{best['method']}`，目标函数 `{best['objective']:.4f}`。
"""
    write_markdown(project_path("reports/OPTIMIZATION_RESULTS.md"), report)
    logger.info("optimization complete")


if __name__ == "__main__":
    main()
