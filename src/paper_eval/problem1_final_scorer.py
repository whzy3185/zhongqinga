from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

os.environ.setdefault("OMP_NUM_THREADS", "1")
from sklearn.cluster import KMeans


SEED = 20260604
GRADE_ORDER = ["优秀", "良好", "中等", "及格", "不及格"]
GRADE_RANK = {grade: i for i, grade in enumerate(GRADE_ORDER)}


@dataclass(frozen=True)
class Problem1Paths:
    root: Path

    @property
    def tables(self) -> Path:
        return self.root / "outputs" / "tables"

    @property
    def reports(self) -> Path:
        return self.root / "reports"


def clip_score(value: float) -> float:
    return float(max(0.0, min(100.0, value)))


def fixed_threshold_grade(score: float) -> str:
    if score >= 85:
        return "优秀"
    if score >= 75:
        return "良好"
    if score >= 65:
        return "中等"
    if score >= 55:
        return "及格"
    return "不及格"


def quantile_grades(scores: pd.Series) -> pd.Series:
    """Five relative layers: 15%, 25%, 30%, 20%, 10%."""
    n = len(scores)
    ranked = scores.rank(method="first", ascending=False).astype(int)
    cut1 = int(np.ceil(0.15 * n))
    cut2 = int(np.ceil(0.40 * n))
    cut3 = int(np.ceil(0.70 * n))
    cut4 = int(np.ceil(0.90 * n))

    def assign(rank: int) -> str:
        if rank <= cut1:
            return "优秀"
        if rank <= cut2:
            return "良好"
        if rank <= cut3:
            return "中等"
        if rank <= cut4:
            return "及格"
        return "不及格"

    return ranked.map(assign)


def cluster_grades(scores: pd.Series) -> tuple[pd.Series, dict[str, float]]:
    values = scores.to_numpy(dtype=float).reshape(-1, 1)
    model = KMeans(n_clusters=5, random_state=SEED, n_init=20)
    labels = model.fit_predict(values)
    centers = model.cluster_centers_.flatten()
    order = np.argsort(-centers)
    mapping = {int(label): grade for label, grade in zip(order, GRADE_ORDER)}
    grade_series = pd.Series([mapping[int(label)] for label in labels], index=scores.index)
    center_map = {mapping[int(label)]: float(centers[int(label)]) for label in mapping}
    return grade_series, center_map


def grade_changed(old_grade: str, new_grade: str) -> bool:
    return str(old_grade) != str(new_grade)


def grade_shift(old_grade: str, new_grade: str) -> int:
    return GRADE_RANK.get(str(new_grade), 99) - GRADE_RANK.get(str(old_grade), 99)


def reason_for_row(row: pd.Series) -> str:
    reasons: list[str] = []
    raw = float(row["raw_score"])
    corrected = float(row["corrected_score"])
    final = float(row["p1_final_score"])
    g_valid = float(row["g_valid"])
    g_stack = float(row["g_stack"])
    r_ai = float(row["r_ai"])
    if raw - corrected >= 12:
        reasons.append("raw_score 与 corrected_score 差距较大，说明形式数量特征可能偏高")
    if g_valid < 0.50:
        reasons.append("有效性门控低于 0.50，证据链或结果支撑不足")
    if g_stack < 0.70:
        reasons.append("反堆砌门控低于 0.70，存在形式指标堆砌风险")
    if r_ai >= 0.30:
        reasons.append("AI 模板化表达风险较高，需人工复核表达与披露")
    if final > corrected and final < raw:
        reasons.append("温和校准分位于 raw 与 corrected 之间，保留有效性约束但不过度压低")
    if not reasons:
        reasons.append("温和有效性校准未发现明显异常")
    return "；".join(reasons)


def _read_inputs(paths: Problem1Paths) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rule = pd.read_csv(paths.tables / "rule_scores.csv")
    corrected = pd.read_csv(paths.tables / "corrected_scores.csv")
    validity = pd.read_csv(paths.tables / "validity_features.csv")
    return rule, corrected, validity


def build_problem1_final_scores(root: Path) -> dict[str, pd.DataFrame]:
    paths = Problem1Paths(root=Path(root))
    rule, corrected, validity = _read_inputs(paths)

    a1 = rule[rule["attachment"] == "attachment1"].copy()
    base = a1[
        [
            "paper_id",
            "file_name",
            "attachment",
            "topic",
            "total_score",
            "grade",
            "structure_score",
            "logic_score",
            "method_score",
            "evidence_score",
            "expression_score",
            "innovation_score",
        ]
    ].rename(columns={"total_score": "raw_score", "grade": "raw_grade"})

    corr_cols = ["paper_id", "corrected_score", "corrected_grade"]
    val_cols = [
        "paper_id",
        "validity_gate_preview",
        "anti_stacking_score",
        "ai_template_risk_score",
        "prior_conflict_flag",
    ]
    df = base.merge(corrected[corr_cols], on="paper_id", how="left")
    df = df.merge(validity[val_cols], on="paper_id", how="left")
    df = df.rename(
        columns={
            "validity_gate_preview": "g_valid",
            "anti_stacking_score": "g_stack",
            "ai_template_risk_score": "r_ai",
        }
    )

    df[["g_valid", "g_stack", "r_ai"]] = df[["g_valid", "g_stack", "r_ai"]].fillna(0.0)
    df["prior_conflict_flag"] = df["prior_conflict_flag"].fillna(0).astype(int)

    # Attachment 1 must not use the attachment-3 prior conflict flag.
    df["prior_conflict_used_for_p1"] = 0
    df["p1_penalty"] = (
        2.5 * df["r_ai"].astype(float)
        + 2.0 * np.maximum(0.0, 0.5 - df["g_valid"].astype(float))
        + 1.5 * np.maximum(0.0, 0.7 - df["g_stack"].astype(float))
    )
    df["p1_final_score"] = (
        df["raw_score"].astype(float) * (0.82 + 0.18 * df["g_valid"].astype(float)) - df["p1_penalty"]
    ).map(clip_score)
    df["p1_final_score"] = df["p1_final_score"].round(2)
    df["p1_penalty"] = df["p1_penalty"].round(4)

    df["fixed_threshold_grade"] = df["p1_final_score"].map(fixed_threshold_grade)
    df["quantile_grade"] = quantile_grades(df["p1_final_score"])
    df["cluster_grade"], center_map = cluster_grades(df["p1_final_score"])
    df["final_grade"] = df["cluster_grade"]
    df["grade_changed_from_raw"] = [
        grade_changed(old, new) for old, new in zip(df["raw_grade"], df["final_grade"])
    ]
    df["grade_changed_from_corrected"] = [
        grade_changed(old, new) for old, new in zip(df["corrected_grade"], df["final_grade"])
    ]
    df["raw_to_final_shift"] = [
        grade_shift(old, new) for old, new in zip(df["raw_grade"], df["final_grade"])
    ]
    df["corrected_to_final_shift"] = [
        grade_shift(old, new) for old, new in zip(df["corrected_grade"], df["final_grade"])
    ]
    df["reason"] = df.apply(reason_for_row, axis=1)

    score_cols = [
        "paper_id",
        "file_name",
        "topic",
        "raw_score",
        "raw_grade",
        "corrected_score",
        "corrected_grade",
        "p1_final_score",
        "g_valid",
        "g_stack",
        "r_ai",
        "p1_penalty",
        "prior_conflict_used_for_p1",
    ]
    problem1_scores = df[score_cols].sort_values("paper_id").copy()

    grade_methods = df[
        [
            "paper_id",
            "file_name",
            "raw_score",
            "corrected_score",
            "p1_final_score",
            "fixed_threshold_grade",
            "quantile_grade",
            "cluster_grade",
            "final_grade",
        ]
    ].sort_values("p1_final_score", ascending=False)

    final_grades = df[
        [
            "paper_id",
            "file_name",
            "topic",
            "p1_final_score",
            "final_grade",
            "raw_score",
            "raw_grade",
            "corrected_score",
            "corrected_grade",
            "grade_changed_from_raw",
            "grade_changed_from_corrected",
            "g_valid",
            "g_stack",
            "p1_penalty",
            "reason",
        ]
    ].sort_values("p1_final_score", ascending=False)

    score_comparison = df[
        [
            "paper_id",
            "file_name",
            "raw_score",
            "corrected_score",
            "p1_final_score",
            "raw_grade",
            "corrected_grade",
            "final_grade",
            "raw_to_final_shift",
            "corrected_to_final_shift",
            "g_valid",
            "g_stack",
            "p1_penalty",
        ]
    ].sort_values("p1_final_score", ascending=False)

    transition_rows: list[dict[str, object]] = []
    for source_col, source_name in [("raw_grade", "raw_to_final"), ("corrected_grade", "corrected_to_final")]:
        tab = pd.crosstab(df[source_col], df["final_grade"])
        for old_grade in GRADE_ORDER:
            for new_grade in GRADE_ORDER:
                transition_rows.append(
                    {
                        "transition_type": source_name,
                        "from_grade": old_grade,
                        "to_final_grade": new_grade,
                        "count": int(tab.loc[old_grade, new_grade]) if old_grade in tab.index and new_grade in tab.columns else 0,
                    }
                )
    transition = pd.DataFrame(transition_rows)

    center_df = pd.DataFrame(
        [{"grade": grade, "cluster_center": round(center_map.get(grade, np.nan), 4)} for grade in GRADE_ORDER]
    )

    return {
        "problem1_final_scores": problem1_scores,
        "attachment1_problem1_final_grades": final_grades,
        "problem1_score_comparison": score_comparison,
        "problem1_grade_methods_comparison": grade_methods,
        "problem1_grade_transition": transition,
        "problem1_cluster_centers": center_df,
        "working": df,
    }


def write_tables(frames: dict[str, pd.DataFrame], root: Path) -> None:
    tables = Path(root) / "outputs" / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    for name in [
        "problem1_final_scores",
        "attachment1_problem1_final_grades",
        "problem1_score_comparison",
        "problem1_grade_methods_comparison",
        "problem1_grade_transition",
        "problem1_cluster_centers",
    ]:
        frames[name].to_csv(tables / f"{name}.csv", index=False, encoding="utf-8-sig")


def grade_counts(series: Iterable[str]) -> dict[str, int]:
    counts = pd.Series(list(series)).value_counts().to_dict()
    return {grade: int(counts.get(grade, 0)) for grade in GRADE_ORDER}
