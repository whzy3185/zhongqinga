from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.problem1_final_scorer import GRADE_ORDER, build_problem1_final_scores, grade_counts, write_tables
from paper_eval.utils import ensure_dir, setup_logging


def md_table(df: pd.DataFrame, max_rows: int = 12) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("problem1_final_score", ROOT / "outputs/logs/30_problem1_final_score.log")
    frames = build_problem1_final_scores(ROOT)
    write_tables(frames, ROOT)

    final_grades = frames["attachment1_problem1_final_grades"]
    methods = frames["problem1_grade_methods_comparison"]
    score_cmp = frames["problem1_score_comparison"]
    centers = frames["problem1_cluster_centers"]

    raw_counts = grade_counts(final_grades["raw_grade"])
    corrected_counts = grade_counts(final_grades["corrected_grade"])
    fixed_counts = grade_counts(methods["fixed_threshold_grade"])
    quantile_counts = grade_counts(methods["quantile_grade"])
    cluster_counts = grade_counts(methods["cluster_grade"])

    top_changes = final_grades.assign(
        raw_abs_delta=(final_grades["p1_final_score"] - final_grades["raw_score"]).abs(),
        corrected_abs_delta=(final_grades["p1_final_score"] - final_grades["corrected_score"]).abs(),
    ).sort_values(["raw_abs_delta", "corrected_abs_delta"], ascending=False)

    text = f"""# 问题一最终评分模型

## 模型定位

旧规则分 `raw_score` 能反映论文结构和形式完整性，但会过度奖励公式数量、图表数量和关键词数量。强修正分 `corrected_score` 能识别 `a3_3-3` 这类形式指标虚高样本，但直接用于附件 1 时门控较强，会把整体分布压低。因此，问题一新增温和有效性校准分 `S_p1_final`，作为附件 1 的最终质量评价分。

## 评分公式

设原始规则分为 `S_raw`，有效性门控为 `G_valid`，反堆砌门控为 `G_stack`，AI 模板化表达风险为 `R_AI`。附件 1 不使用附件 3 的 `prior_conflict_flag`。问题一最终分定义为：

$$
S_{{p1\\_final}}=clip(S_{{raw}}\\times(0.82+0.18G_{{valid}})-P_{{p1}},0,100)
$$

其中：

$$
P_{{p1}}=2.5R_{{AI}}+2.0\\max(0,0.5-G_{{valid}})+1.5\\max(0,0.7-G_{{stack}})
$$

该公式保留 `raw_score` 的整体排序信息，同时用有效性门控和反堆砌门控进行温和校准，避免数量型 baseline 过宽，也避免 corrected model 过严。

## 三种分级方法

固定阈值分级用于解释等级含义；分位数分级用于观察样本内相对位置；KMeans 聚类分级用于问题一最终分级。聚类分级不是按奖项比例强行分配，而是对综合评价分的自然分层。

## 分布对比

| 方法 | 优秀 | 良好 | 中等 | 及格 | 不及格 |
|---|---:|---:|---:|---:|---:|
| raw_score 固定阈值 | {raw_counts['优秀']} | {raw_counts['良好']} | {raw_counts['中等']} | {raw_counts['及格']} | {raw_counts['不及格']} |
| corrected_score 固定阈值 | {corrected_counts['优秀']} | {corrected_counts['良好']} | {corrected_counts['中等']} | {corrected_counts['及格']} | {corrected_counts['不及格']} |
| S_p1_final 固定阈值 | {fixed_counts['优秀']} | {fixed_counts['良好']} | {fixed_counts['中等']} | {fixed_counts['及格']} | {fixed_counts['不及格']} |
| S_p1_final 分位数 | {quantile_counts['优秀']} | {quantile_counts['良好']} | {quantile_counts['中等']} | {quantile_counts['及格']} | {quantile_counts['不及格']} |
| S_p1_final 聚类最终 | {cluster_counts['优秀']} | {cluster_counts['良好']} | {cluster_counts['中等']} | {cluster_counts['及格']} | {cluster_counts['不及格']} |

## 聚类中心

{md_table(centers, 10)}

## 附件 1 最终分级前 12 篇

{md_table(final_grades[['paper_id','file_name','topic','p1_final_score','final_grade','raw_score','raw_grade','corrected_score','corrected_grade','g_valid','g_stack']], 12)}

## 等级变化最大的样本

{md_table(top_changes[['paper_id','file_name','raw_score','corrected_score','p1_final_score','raw_grade','corrected_grade','final_grade','reason']], 10)}

## 结论

问题一最终结果不是简单采用数量型 baseline，也不是过度保守的 corrected score，而是采用温和校准后的综合评价分与聚类分级。`S_p1_final` 是本文问题一主评分；`raw_score` 和 `corrected_score` 保留为 baseline 与误判修正对照。
"""
    ensure_dir(ROOT / "reports")
    (ROOT / "reports/PROBLEM1_FINAL_SCORING_MODEL.md").write_text(text, encoding="utf-8")
    logger.info("problem1 final score generated: %s", cluster_counts)


if __name__ == "__main__":
    main()
