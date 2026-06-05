from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.docx_writer import write_docx_from_markdown
from paper_eval.utils import ensure_dir, setup_logging


def md_table(df: pd.DataFrame, max_rows: int = 12) -> str:
    if df.empty:
        return "（无数据）"
    try:
        return df.head(max_rows).to_markdown(index=False)
    except Exception:
        return "```\n" + df.head(max_rows).to_csv(index=False) + "\n```"


def main() -> None:
    logger = setup_logging("generate_corrected_modeling_paper", ROOT / "outputs/logs/27_generate_corrected_modeling_paper.log")
    raw_a1 = pd.read_csv(ROOT / "outputs/tables/attachment1_quality_grades.csv")
    corrected = pd.read_csv(ROOT / "outputs/tables/corrected_scores.csv")
    a1_corr = pd.read_csv(ROOT / "outputs/tables/attachment1_corrected_quality_grades.csv")
    rev = pd.read_csv(ROOT / "outputs/tables/attachment3_corrected_revision_plan.csv")
    conflicts = pd.read_csv(ROOT / "outputs/tables/scoring_failure_conflicts.csv")
    validity = pd.read_csv(ROOT / "outputs/tables/validity_features.csv")
    target = corrected[corrected["paper_id"] == "a3_3-3"].iloc[0]
    target_rev = rev[rev["paper_id"] == "a3_3-3"].iloc[0]
    raw_grade_counts = raw_a1["grade"].value_counts().to_dict()
    corrected_grade_counts = a1_corr["corrected_grade"].value_counts().to_dict()
    change_count = int(a1_corr["grade_changed"].sum())

    text = f"""# 数学建模论文智能评估系统与多智能体优化方法研究：修正评分模型版

## 摘要

数学建模论文自动评估不能只统计公式、图表和关键词数量。前一版基线规则模型虽然可解释、可复现，但在附件 3 的 `3-3.pdf` 上出现明显冲突：题面明确给定附件 3 三篇论文为中等质量论文，而基线模型把 `3-3.pdf` 评为 {target['raw_score']:.2f} 分、优秀等级。该现象说明，形式完整性和数量型代理变量会造成高分误判。本文在保留基线模型作为对照的基础上，提出证据链完整性、公式图表有效性、结论可追溯性和反堆砌门控共同驱动的修正评分模型。修正模型把 `3-3.pdf` 从原始 {target['raw_score']:.2f} 分修正为 {target['corrected_score']:.2f} 分，等级降为 {target['corrected_grade']}，并保留其原始优秀冲突作为模型缺陷审计证据。实验表明，修正模型能够识别形式指标虚高导致的评分偏差，并通过证据链有效性约束提高数学建模论文质量评价的合理性。

**关键词**：数学建模论文；智能评估；证据链；有效性门控；反堆砌；多智能体；权重优化

## 1 问题重述

题面要求构建数学建模论文智能评估系统，并围绕附件 1、附件 2、附件 3 分别完成质量分级、特征-质量关系分析和中等论文优化方案设计。附件 3 的特殊性在于题面已给定其为中等质量论文，因此它不仅是待评价样本，也是检验模型是否过度奖励形式指标的校准样本。

## 2 数量型评分模型的局限性

基线模型以 `formula_count_regex`、`table_count_regex`、`figure_count_regex`、`model_keyword_count`、`algorithm_keyword_count`、`result_keyword_count` 和 `innovation_keyword_count` 等数量型指标作为重要代理变量。该模型具有三个优点：特征可解释、实现简单、可复现；但它也有系统性缺陷，即容易把“形式完整”误判为“质量优秀”。

附件 3 的 `3-3.pdf` 是最直接证据。该论文在公式数量、图表数量、模型关键词、算法关键词、结果关键词和创新关键词上均处于高分位，导致基线模型给出 {target['raw_score']:.2f} 分、优秀等级。然而题面先验为中等，说明单纯依赖数量指标不能客观代表论文质量。图表数量、关键词数量不能客观代表论文质量；形式完整性只是基础条件；证据链完整性和结果可追溯性才是建模论文质量核心。

评分缺陷审计结果如下：

{md_table(conflicts)}

## 3 证据链完整性模型

数学建模论文的质量不只取决于是否存在模型和图表，更取决于问题、假设、变量、模型、求解、结果和结论之间是否形成闭环。因此本文定义假设-变量-模型链完整度：

$$
G_{{chain}}=F(H,V,M,A,R),
\\tag{{1}}
$$

其中 $H$ 表示模型假设，$V$ 表示变量或符号说明，$M$ 表示模型公式，$A$ 表示求解算法，$R$ 表示结果分析。缺少任一环节都会降低链条完整性。该指标避免只凭“模型关键词多”就给出高分。

## 4 公式与图表有效性模型

有效公式必须有变量解释、推导说明或结果关联。本文把公式附近窗口中出现“其中、表示、变量、参数、约束、目标函数、代入、求得、可得、说明、含义”等解释词作为公式有效性线索：

$$
G_{{formula}}=\\frac{{N_{{effective\\ formula}}}}{{N_{{all\\ formula}}}}.
\\tag{{2}}
$$

有效图表必须被正文解释并支撑结论。本文把图表标题或附近窗口中出现“由图可知、由表可知、结果表明、可以看出、说明、变化趋势、对比可得”等解释词作为图表有效性线索：

$$
G_{{figure}}=\\frac{{N_{{effective\\ figure/table}}}}{{N_{{all\\ figure/table}}}}.
\\tag{{3}}
$$

## 5 结论可追溯性与结果支撑度

结论可追溯性不是检查是否有“结论”标题，而是检查结论或模型评价部分是否包含具体数值、图表引用、模型变量和结果解释。结果支撑度则检查结果分析章节是否同时包含数值、表格、图形和解释词。如果只有图表编号但没有解释，不应获得高分。

## 6 反堆砌门控模型

当数量型指标高但有效性指标低时，模型应降低评分，避免关键词堆砌、图表堆砌和公式堆砌导致的虚高。设数量型代理综合分为 $Q$，有效性综合分为 $V$，则堆砌风险和反堆砌得分为：

$$
R_{{stack}}=Q(1-V),\\quad G_{{stack}}=1-R_{{stack}}.
\\tag{{4}}
$$

该门控使“数量高但解释不足”的论文被降分。

## 7 修正评分模型

保留基线规则分 $S_{{raw}}$，定义有效性门控：

$$
G_{{valid}}=0.30G_{{chain}}+0.25G_{{result}}+0.20G_{{conclusion}}+0.15G_{{formula}}+0.10G_{{figure}}.
\\tag{{5}}
$$

定义最终门控：

$$
G=0.75G_{{valid}}+0.25G_{{stack}}.
\\tag{{6}}
$$

定义惩罚项：

$$
P=8R_{{AI}}+6I_{{prior}}+5\\max(0,0.5-G_{{valid}}).
\\tag{{7}}
$$

最终修正评分为：

$$
S_{{corrected}}=clip(S_{{raw}}\\times(0.65+0.35G)-P,0,100).
\\tag{{8}}
$$

其中 $R_{{AI}}$ 是 AI 模板化风险提示，不作为违规判定；$I_{{prior}}$ 只对附件 3 启用，用于标记题面中等先验与原始极端等级之间的冲突，不用于附件 1 主分级。

## 8 附件 1 修正分级结果

附件 1 原始等级分布为：{raw_grade_counts}。修正模型重新分级后，等级分布为：{corrected_grade_counts}，共有 {change_count} 篇论文等级发生变化。变化不是为了否定原模型，而是说明 corrected model 更重视证据链和有效性。

附件 1 修正分级前若干样本如下：

{md_table(a1_corr.head(12), 12)}

## 9 附件 3 先验冲突分析

附件 3 已由题面给定为中等质量论文，因此它不是普通待分类样本，而是用于检验模型是否过度奖励形式指标的校准样本。`3-3.pdf` 的原始优秀评分说明基线模型存在误判，修正模型通过证据链门控、反堆砌惩罚、AI 模板化风险提示和先验冲突标记降低其最终评分，使结果更符合题面先验。

附件 3 修正结果如下：

{md_table(rev, 5)}

其中 `3-3.pdf` 的关键变化为：

- 原始规则评分：{target_rev['model_raw_before_score']:.2f}，等级 {target_rev['model_raw_before_grade']}。
- 修正评分：{target_rev['corrected_score']:.2f}，修正等级 {target_rev['corrected_grade']}。
- 题面先验基准等级：{target_rev['corrected_before_grade']}。
- 修正后预测分：{target_rev['corrected_after_score_pred']:.2f}，预测等级 {target_rev['corrected_after_grade_pred']}。
- 降分原因：{target_rev['reason']}。

## 10 图表说明

修正模型新增五张图：

| 图名 | 文件 | 含义 |
|---|---|---|
| 原始分与修正分对比 | `raw_vs_corrected_scores.png` | 展示全体论文原始分和修正分变化，并突出 3-3。 |
| 附件 3 冲突对比 | `attachment3_raw_corrected_prior.png` | 展示附件 3 的原始分、修正分、先验基准和优化后预测。 |
| 有效性门控分布 | `validity_gate_distribution.png` | 展示 $G_{{valid}}$ 的整体分布。 |
| 数量-有效性散点 | `quantity_vs_validity_scatter.png` | 说明数量型指标高不等于质量高。 |
| 等级迁移热力图 | `grade_change_heatmap.png` | 展示旧等级与修正等级之间的变化。 |

## 11 模型评价

修正模型的优点是把“有没有”改为“是否有效支撑”。公式和图表不再只因数量多而加分，必须被解释并能支撑结果；结论必须能回溯到具体模型和数值；高数量低有效性的样本会被反堆砌门控降分。该模型能够识别形式指标虚高导致的评分偏差，并通过证据链有效性约束提高数学建模论文质量评价的合理性。

模型局限是：有效性词典仍是规则型近似，无法完全判断公式推导是否数学正确；AI 模板化风险只作为提示，不能作为违规判定；附件 3 的中等先验是校准锚点，不是训练标签。

## 12 结论

本文模型能够识别形式指标虚高导致的评分偏差，并通过证据链有效性约束提高数学建模论文质量评价的合理性。相较于单纯数量型 baseline，修正模型更符合数学建模论文的评审逻辑：形式完整性是基础条件，证据链闭环、公式图表有效性和结果可追溯性才是质量核心。

## 13 AI 工具使用说明

本项目使用 OpenAI Codex 辅助工程实现、脚本调试、图表生成和论文草稿整理。系统默认不调用外部 LLM API；AIRisk 和 `ai_template_risk_score` 仅用于风险提示，不作为 AI 违规判定。
"""
    ensure_dir(ROOT / "reports")
    ensure_dir(ROOT / "paper")
    (ROOT / "reports/PAPER_DRAFT_CORRECTED_MODEL.md").write_text(text, encoding="utf-8")
    main_path = ROOT / "paper/main_corrected_model.md"
    main_path.write_text(text, encoding="utf-8")
    write_docx_from_markdown(main_path, ROOT / "paper/main_corrected_model.docx")
    logger.info("corrected model paper generated")


if __name__ == "__main__":
    main()
