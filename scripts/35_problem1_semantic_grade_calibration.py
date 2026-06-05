from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.docx_writer import write_docx_from_markdown
from paper_eval.semantic_calibrator import (
    EXCELLENT,
    GRADE_ORDER,
    build_semantic_calibration,
    grade_counts,
    spearman,
)
from paper_eval.utils import ensure_dir, setup_logging


def md_table(df: pd.DataFrame, max_rows: int = 20) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def write_outputs(frames: dict[str, pd.DataFrame]) -> None:
    tables = ROOT / "outputs/tables"
    ensure_dir(tables)
    for name in [
        "problem1_semantic_calibration_candidates",
        "attachment1_problem1_semantic_final_grades",
        "problem1_semantic_grade_comparison",
        "problem1_semantic_grade_centers",
    ]:
        frames[name].to_csv(tables / f"{name}.csv", index=False, encoding="utf-8-sig")


def update_paper(frames: dict[str, pd.DataFrame]) -> None:
    candidates = frames["problem1_semantic_calibration_candidates"]
    final = frames["attachment1_problem1_semantic_final_grades"]
    centers = frames["problem1_semantic_grade_centers"]
    selected = candidates[candidates["selected"] == True].iloc[0]
    counts = grade_counts(final["semantic_final_grade"])
    corr = spearman(final["p1_final_score"], final["semantic_final_score"])
    mean_change = float((final["semantic_final_score"] - final["p1_final_score"]).abs().mean())
    max_change = float((final["semantic_final_score"] - final["p1_final_score"]).abs().max())

    section = f"""
### 4.5 等级语义校准与最终分级确定

KMeans 聚类只能进行样本内相对分层，不能直接等同于绝对质量等级。上一轮结果中，KMeans 的“优秀”簇中心约为 81.53，这说明它更像附件 1 内部的第一梯队，而不是绝对意义上的优秀论文。数学建模论文中的“优秀、良好、中等、及格、不及格”具有语义含义，不能只由聚类编号决定。

因此本文新增等级语义校准层，保留 `raw_score`、`corrected_score`、`S_p1_final` 和 `cluster_grade`，但新增 `semantic_final_score` 与 `semantic_final_grade` 作为问题一最终提交用结果。候选方法包括约束聚类、分数语义校准、分位数-阈值混合分级和稳健自然断点法，并用如下目标函数自动选择：

$$
Obj=0.35P_{{distribution}}+0.30P_{{semantic}}+0.20P_{{rank}}+0.15P_{{change}}
\\tag{{12}}
$$

其中，分布惩罚防止优秀或不及格数量异常；语义惩罚防止低中心簇被命名为优秀；排序惩罚保证结果不偏离原综合评价；变化惩罚防止人为大幅改分。最终选择的方法为 `{selected['method']}`，与 `S_p1_final` 的 Spearman 相关为 {corr:.4f}，平均分数变化为 {mean_change:.2f}，最大分数变化为 {max_change:.2f}。

候选方法比较如下：

{md_table(candidates, 8)}

语义校准后附件 1 最终分布为：优秀 {counts[GRADE_ORDER[0]]} 篇、良好 {counts[GRADE_ORDER[1]]} 篇、中等 {counts[GRADE_ORDER[2]]} 篇、及格 {counts[GRADE_ORDER[3]]} 篇、不及格 {counts[GRADE_ORDER[4]]} 篇。各等级中心如下：

{md_table(centers, 10)}

最终表述中，`semantic_final_grade` 是问题一最终提交分级；`cluster_grade` 仅作为样本内相对分层结果保留；`fixed_threshold_grade` 和 `quantile_grade` 作为对照。最终分级不是单纯按比例分配，也不是单纯按固定阈值，而是在综合评价分基础上，通过等级语义约束获得更稳定、可解释的五级质量划分。
"""

    for rel in ["reports/PAPER_DRAFT_CORRECTED_MODEL.md", "paper/main_corrected_model.md"]:
        path = ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        marker = "### 4.5 等级语义校准与最终分级确定"
        if marker in text:
            start = text.find(marker)
            next_section = text.find("\n## 5 ", start)
            if next_section != -1:
                text = text[:start] + section.strip() + "\n" + text[next_section:]
            else:
                text = text[:start] + section.strip() + "\n"
        elif "\n## 5 " in text:
            text = text.replace("\n## 5 ", "\n" + section.strip() + "\n\n## 5 ", 1)
        else:
            text = text.rstrip() + "\n\n" + section.strip() + "\n"
        path.write_text(text, encoding="utf-8")

    write_docx_from_markdown(ROOT / "paper/main_corrected_model.md", ROOT / "paper/main_corrected_model.docx")


def write_report(frames: dict[str, pd.DataFrame]) -> None:
    candidates = frames["problem1_semantic_calibration_candidates"]
    final = frames["attachment1_problem1_semantic_final_grades"]
    centers = frames["problem1_semantic_grade_centers"]
    selected = candidates[candidates["selected"] == True].iloc[0]
    counts = grade_counts(final["semantic_final_grade"])
    text = f"""# 问题一等级语义校准模型

## 任务链逻辑评估

原任务链的核心担忧成立：KMeans 的“优秀”簇中心约为 81.53，只能说明样本内相对最高梯队，不能直接等同于绝对语义上的优秀。若论文直接把该簇命名为优秀，会存在等级语义偏宽风险。

需要小幅修正的逻辑点如下：

1. `cluster_grade` 应保留为相对分层 baseline，而不应作为最终提交等级。
2. 附件 1 的等级校准不得使用附件 3 的 `prior_conflict_flag`。
3. 分级分布只能作为稳健性约束，不能伪装成奖项比例。
4. 校准必须保持与 `S_p1_final` 高度一致，避免为了分布好看而改写排序。

## 候选方法比较

{md_table(candidates, 10)}

## 最终选择

最终选择 `{selected['method']}`，目标函数值为 {selected['total_objective']:.6f}。该方法把 KMeans 的相对分层结果转化为带语义约束的最终等级，且保持与 `S_p1_final` 的排序一致。

## 最终等级分布

- 优秀：{counts[GRADE_ORDER[0]]} 篇
- 良好：{counts[GRADE_ORDER[1]]} 篇
- 中等：{counts[GRADE_ORDER[2]]} 篇
- 及格：{counts[GRADE_ORDER[3]]} 篇
- 不及格：{counts[GRADE_ORDER[4]]} 篇

## 等级中心

{md_table(centers, 10)}

## 最终分级表前 12 行

{md_table(final[['paper_id','file_name','p1_final_score','semantic_final_score','fixed_threshold_grade','cluster_grade','quantile_grade','semantic_final_grade','calibration_reason']], 12)}
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/PROBLEM1_SEMANTIC_GRADE_CALIBRATION.md").write_text(text, encoding="utf-8")


def main() -> None:
    logger = setup_logging("problem1_semantic_grade_calibration", ROOT / "outputs/logs/35_problem1_semantic_grade_calibration.log")
    frames = build_semantic_calibration(ROOT)
    write_outputs(frames)
    write_report(frames)
    update_paper(frames)
    selected = frames["problem1_semantic_calibration_candidates"].query("selected == True").iloc[0]
    logger.info("semantic calibration selected: %s objective=%s", selected["method"], selected["total_objective"])


if __name__ == "__main__":
    main()

