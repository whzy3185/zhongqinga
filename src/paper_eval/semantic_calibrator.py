from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd


EXCELLENT = "\u4f18\u79c0"
GOOD = "\u826f\u597d"
MEDIUM = "\u4e2d\u7b49"
PASS = "\u53ca\u683c"
FAIL = "\u4e0d\u53ca\u683c"
GRADE_ORDER = [EXCELLENT, GOOD, MEDIUM, PASS, FAIL]
GRADE_RANK = {grade: i for i, grade in enumerate(GRADE_ORDER)}

GRADE_RANGES = {
    EXCELLENT: (3, 5),
    GOOD: (6, 10),
    MEDIUM: (7, 11),
    PASS: (3, 8),
    FAIL: (2, 4),
}


def clip_score(value: float) -> float:
    return float(max(0.0, min(100.0, value)))


def fixed_grade(score: float) -> str:
    if score >= 85:
        return EXCELLENT
    if score >= 75:
        return GOOD
    if score >= 65:
        return MEDIUM
    if score >= 55:
        return PASS
    return FAIL


def downgrade_one(grade: str) -> str:
    return GRADE_ORDER[min(GRADE_RANK.get(grade, len(GRADE_ORDER) - 1) + 1, len(GRADE_ORDER) - 1)]


def cap_grade(grade: str, max_grade: str) -> str:
    if GRADE_RANK.get(grade, len(GRADE_ORDER) - 1) < GRADE_RANK[max_grade]:
        return max_grade
    return grade


def grade_counts(grades: pd.Series | list[str]) -> dict[str, int]:
    counts = pd.Series(grades).value_counts().to_dict()
    return {grade: int(counts.get(grade, 0)) for grade in GRADE_ORDER}


def grade_centers(scores: pd.Series | np.ndarray, grades: pd.Series | list[str]) -> dict[str, float]:
    df = pd.DataFrame({"score": list(scores), "grade": list(grades)})
    grouped = df.groupby("grade")["score"].mean()
    return {grade: round(float(grouped.get(grade, np.nan)), 4) for grade in GRADE_ORDER}


def spearman(a: pd.Series | np.ndarray, b: pd.Series | np.ndarray) -> float:
    s1 = pd.Series(a).rank(method="average")
    s2 = pd.Series(b).rank(method="average")
    corr = s1.corr(s2, method="pearson")
    return 0.0 if pd.isna(corr) else float(corr)


def semantic_center_penalty(centers: dict[str, float]) -> float:
    penalty = 0.0
    if not np.isnan(centers[EXCELLENT]):
        penalty += max(0.0, 83.0 - centers[EXCELLENT]) / 5.0
    if not np.isnan(centers[GOOD]):
        penalty += max(0.0, 75.0 - centers[GOOD], centers[GOOD] - 84.0) / 5.0
    if not np.isnan(centers[MEDIUM]):
        penalty += max(0.0, 65.0 - centers[MEDIUM], centers[MEDIUM] - 74.0) / 5.0
    if not np.isnan(centers[PASS]):
        penalty += max(0.0, 55.0 - centers[PASS], centers[PASS] - 64.0) / 5.0
    if not np.isnan(centers[FAIL]):
        penalty += max(0.0, centers[FAIL] - 55.0) / 5.0
    return float(penalty)


def distribution_penalty(counts: dict[str, int]) -> float:
    penalty = 0.0
    for grade, (low, high) in GRADE_RANGES.items():
        value = counts.get(grade, 0)
        if value < low:
            penalty += (low - value) / max(1, low)
        elif value > high:
            penalty += (value - high) / max(1, high)
    return float(penalty)


def evaluate_candidate(method: str, base: pd.DataFrame, scores: np.ndarray, grades: list[str]) -> dict[str, object]:
    counts = grade_counts(grades)
    centers = grade_centers(scores, grades)
    rank_corr = spearman(base["p1_final_score"], scores)
    abs_change = np.abs(scores - base["p1_final_score"].to_numpy(dtype=float))
    mean_change = float(abs_change.mean())
    max_change = float(abs_change.max())

    p_distribution = distribution_penalty(counts)
    p_semantic = semantic_center_penalty(centers)
    p_rank = max(0.0, 0.95 - rank_corr) * 10.0
    p_change = max(0.0, mean_change - 5.0) / 5.0 + max(0.0, max_change - 10.0) / 10.0
    objective = 0.35 * p_distribution + 0.30 * p_semantic + 0.20 * p_rank + 0.15 * p_change

    row: dict[str, object] = {
        "method": method,
        "excellent_count": counts[EXCELLENT],
        "good_count": counts[GOOD],
        "medium_count": counts[MEDIUM],
        "pass_count": counts[PASS],
        "fail_count": counts[FAIL],
        "excellent_center": centers[EXCELLENT],
        "good_center": centers[GOOD],
        "medium_center": centers[MEDIUM],
        "pass_center": centers[PASS],
        "fail_center": centers[FAIL],
        "spearman_with_p1_final": round(rank_corr, 4),
        "mean_abs_score_change": round(mean_change, 4),
        "max_abs_score_change": round(max_change, 4),
        "distribution_penalty": round(p_distribution, 4),
        "semantic_penalty": round(p_semantic, 4),
        "rank_penalty": round(p_rank, 4),
        "change_penalty": round(p_change, 4),
        "total_objective": round(float(objective), 6),
        "selected": False,
    }
    return row


def apply_semantic_caps(row: pd.Series, grade: str) -> str:
    score = float(row["p1_final_score"])
    g_valid = float(row["g_valid"])
    g_stack = float(row["g_stack"])
    if score < 80 and not (g_valid >= 0.85 and g_stack >= 0.85):
        grade = cap_grade(grade, GOOD)
    if score < 65:
        grade = cap_grade(grade, MEDIUM)
    if score < 55:
        grade = cap_grade(grade, PASS)
    if float(row["raw_score"]) - float(row["corrected_score"]) > 12 and g_valid < 0.55:
        grade = downgrade_one(grade)
    return grade


def constrained_cluster(base: pd.DataFrame) -> tuple[np.ndarray, list[str], str]:
    scores = base["p1_final_score"].to_numpy(dtype=float)
    grades = [apply_semantic_caps(row, str(row["cluster_grade"])) for _, row in base.iterrows()]
    return scores, grades, "A_constrained_cluster"


def score_semantic_grid(base: pd.DataFrame) -> tuple[np.ndarray, list[str], str]:
    best: tuple[float, np.ndarray, list[str], str] | None = None
    p1 = base["p1_final_score"].to_numpy(dtype=float)
    g_valid = base["g_valid"].to_numpy(dtype=float)
    g_stack = base["g_stack"].to_numpy(dtype=float)
    r_ai = base["r_ai"].to_numpy(dtype=float)

    for a, b, c, d in product(np.arange(1.000, 1.071, 0.005), [0.0, 0.5, 1.0, 1.5], [0.0, 0.5, 1.0], [0.0, 0.5, 1.0]):
        scores = np.clip(a * p1 + b * (g_valid - 0.6) + c * (g_stack - 0.75) - d * r_ai, 0, 100)
        grades = [fixed_grade(v) for v in scores]
        metric = evaluate_candidate("B_score_semantic_grid", base, scores, grades)
        objective = float(metric["total_objective"])
        if best is None or objective < best[0]:
            name = f"B_score_semantic_grid(a={a:.3f},b={b:.1f},c={c:.1f},d={d:.1f})"
            best = (objective, scores, grades, name)
    assert best is not None
    return best[1], best[2], best[3]


def rank_hybrid(base: pd.DataFrame) -> tuple[np.ndarray, list[str], str]:
    sorted_df = base.sort_values("p1_final_score", ascending=False).copy()
    best: tuple[float, list[str], tuple[int, int, int, int, int]] | None = None
    for excellent in range(3, 6):
        for good in range(6, 11):
            for medium in range(7, 12):
                for pass_count in range(3, 9):
                    fail_count = len(base) - excellent - good - medium - pass_count
                    if not (2 <= fail_count <= 4):
                        continue
                    assigned: list[str] = []
                    for grade, n in zip(GRADE_ORDER, [excellent, good, medium, pass_count, fail_count]):
                        assigned.extend([grade] * n)
                    tmp = sorted_df.copy()
                    tmp["candidate_grade"] = assigned
                    capped: list[str] = []
                    for _, row in tmp.iterrows():
                        grade = str(row["candidate_grade"])
                        fixed = fixed_grade(float(row["p1_final_score"]))
                        # A relative rank may exceed the fixed-threshold grade by at most one level.
                        if GRADE_RANK[grade] < max(0, GRADE_RANK[fixed] - 1):
                            grade = GRADE_ORDER[max(0, GRADE_RANK[fixed] - 1)]
                        if grade == EXCELLENT and float(row["p1_final_score"]) < 80:
                            grade = GOOD
                        if grade == GOOD and float(row["p1_final_score"]) < 65:
                            grade = MEDIUM
                        capped.append(grade)
                    metric = evaluate_candidate("C_quantile_threshold_hybrid", tmp, tmp["p1_final_score"].to_numpy(dtype=float), capped)
                    objective = float(metric["total_objective"])
                    if best is None or objective < best[0]:
                        best = (objective, capped, (excellent, good, medium, pass_count, fail_count))
    assert best is not None
    sorted_df["semantic_grade"] = best[1]
    restored = sorted_df.sort_index()
    return (
        restored["p1_final_score"].to_numpy(dtype=float),
        restored["semantic_grade"].tolist(),
        f"C_quantile_threshold_hybrid(counts={best[2]})",
    )


def jenks_breaks(values: np.ndarray, k: int = 5) -> list[float]:
    data = np.sort(values.astype(float))
    n = len(data)
    lower = np.zeros((n + 1, k + 1), dtype=int)
    var = np.full((n + 1, k + 1), np.inf)
    for i in range(1, k + 1):
        lower[1, i] = 1
        var[1, i] = 0.0
        for j in range(2, n + 1):
            var[j, i] = np.inf
    for l in range(2, n + 1):
        s1 = s2 = w = 0.0
        for m in range(1, l + 1):
            i3 = l - m + 1
            val = data[i3 - 1]
            s2 += val * val
            s1 += val
            w += 1
            variance = s2 - (s1 * s1) / w
            i4 = i3 - 1
            if i4 != 0:
                for j in range(2, k + 1):
                    if var[l, j] >= variance + var[i4, j - 1]:
                        lower[l, j] = i3
                        var[l, j] = variance + var[i4, j - 1]
        lower[l, 1] = 1
        var[l, 1] = variance
    breaks = [float(data[-1])]
    count = k
    idx = n
    while count > 1:
        pos = int(lower[idx, count] - 2)
        breaks.append(float(data[pos]))
        idx = int(lower[idx, count] - 1)
        count -= 1
    breaks.append(float(data[0]))
    return sorted(breaks)


def natural_breaks(base: pd.DataFrame) -> tuple[np.ndarray, list[str], str]:
    scores = base["p1_final_score"].to_numpy(dtype=float)
    breaks = jenks_breaks(scores, 5)
    bins = [-np.inf] + breaks[1:-1] + [np.inf]
    numeric = np.digitize(scores, bins[1:-1], right=True)
    # digitize low to high, map high class to excellent.
    grades = [GRADE_ORDER[4 - int(v)] for v in numeric]
    capped = [apply_semantic_caps(row, grade) for (_, row), grade in zip(base.iterrows(), grades)]
    return scores, capped, "D_jenks_natural_breaks_with_semantic_caps"


def build_base_table(root: Path) -> pd.DataFrame:
    final = pd.read_csv(root / "outputs/tables/attachment1_problem1_final_grades.csv")
    methods = pd.read_csv(root / "outputs/tables/problem1_grade_methods_comparison.csv")
    scores = pd.read_csv(root / "outputs/tables/problem1_final_scores.csv")
    keep = final.merge(
        methods[["paper_id", "fixed_threshold_grade", "quantile_grade", "cluster_grade"]],
        on="paper_id",
        how="left",
    )
    keep = keep.merge(scores[["paper_id", "r_ai", "prior_conflict_used_for_p1"]], on="paper_id", how="left", suffixes=("", "_scores"))
    if "r_ai_scores" in keep.columns:
        keep["r_ai"] = keep["r_ai_scores"].combine_first(keep.get("r_ai"))
        keep = keep.drop(columns=["r_ai_scores"])
    keep["r_ai"] = keep["r_ai"].fillna(0.0)
    keep["prior_conflict_used_for_semantic"] = 0
    return keep.reset_index(drop=True)


def build_semantic_calibration(root: Path) -> dict[str, pd.DataFrame]:
    root = Path(root)
    base = build_base_table(root)
    candidates: list[tuple[np.ndarray, list[str], str]] = [
        constrained_cluster(base),
        score_semantic_grid(base),
        rank_hybrid(base),
        natural_breaks(base),
    ]
    candidate_rows = []
    detailed: dict[str, tuple[np.ndarray, list[str], str]] = {}
    for scores, grades, method in candidates:
        row = evaluate_candidate(method, base, scores, grades)
        candidate_rows.append(row)
        detailed[method] = (scores, grades, method)
    candidates_df = pd.DataFrame(candidate_rows).sort_values(
        ["total_objective", "mean_abs_score_change", "max_abs_score_change", "semantic_penalty", "distribution_penalty"],
        ascending=True,
    ).reset_index(drop=True)
    selected_method = str(candidates_df.iloc[0]["method"])
    candidates_df.loc[candidates_df["method"] == selected_method, "selected"] = True
    selected_scores, selected_grades, _ = detailed[selected_method]

    final = base.copy()
    final["semantic_final_score"] = np.round(selected_scores, 2)
    final["semantic_final_grade"] = selected_grades
    final["semantic_method"] = selected_method
    final["semantic_score_delta"] = np.round(final["semantic_final_score"] - final["p1_final_score"], 4)
    final["calibration_reason"] = final.apply(calibration_reason, axis=1)

    output_cols = [
        "paper_id",
        "file_name",
        "topic",
        "raw_score",
        "corrected_score",
        "p1_final_score",
        "semantic_final_score",
        "fixed_threshold_grade",
        "cluster_grade",
        "quantile_grade",
        "semantic_final_grade",
        "g_valid",
        "g_stack",
        "r_ai",
        "prior_conflict_used_for_semantic",
        "semantic_method",
        "semantic_score_delta",
        "calibration_reason",
    ]
    semantic_final = final[output_cols].sort_values("semantic_final_score", ascending=False)

    comparison = final[
        [
            "paper_id",
            "file_name",
            "raw_score",
            "corrected_score",
            "p1_final_score",
            "semantic_final_score",
            "raw_grade",
            "corrected_grade",
            "fixed_threshold_grade",
            "quantile_grade",
            "cluster_grade",
            "semantic_final_grade",
            "semantic_score_delta",
        ]
    ].sort_values("semantic_final_score", ascending=False)

    centers = center_table(final)
    return {
        "problem1_semantic_calibration_candidates": candidates_df,
        "attachment1_problem1_semantic_final_grades": semantic_final,
        "problem1_semantic_grade_comparison": comparison,
        "problem1_semantic_grade_centers": centers,
        "working": final,
    }


def calibration_reason(row: pd.Series) -> str:
    reasons: list[str] = []
    if row["cluster_grade"] != row["semantic_final_grade"]:
        reasons.append("KMeans 相对分层经过等级语义约束校准")
    if float(row["p1_final_score"]) < 80 and row["cluster_grade"] == EXCELLENT:
        reasons.append("p1_final_score 低于 80，不直接命名为绝对优秀")
    if float(row["g_valid"]) < 0.55:
        reasons.append("有效性门控偏低，保留降级复核提示")
    if abs(float(row["semantic_score_delta"])) <= 1e-9:
        reasons.append("仅调整等级语义，不改变综合分排序")
    else:
        reasons.append("分数语义校准幅度受均值和最大变化约束")
    return "；".join(reasons)


def center_table(df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for grade in GRADE_ORDER:
        sub = df[df["semantic_final_grade"] == grade]
        rows.append(
            {
                "semantic_final_grade": grade,
                "paper_count": int(len(sub)),
                "p1_final_score_mean": round(float(sub["p1_final_score"].mean()), 4) if len(sub) else np.nan,
                "semantic_final_score_mean": round(float(sub["semantic_final_score"].mean()), 4) if len(sub) else np.nan,
                "semantic_final_score_min": round(float(sub["semantic_final_score"].min()), 4) if len(sub) else np.nan,
                "semantic_final_score_max": round(float(sub["semantic_final_score"].max()), 4) if len(sub) else np.nan,
                "semantic_final_score_std": round(float(sub["semantic_final_score"].std(ddof=0)), 4) if len(sub) else np.nan,
            }
        )
    return pd.DataFrame(rows)
