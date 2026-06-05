from __future__ import annotations

import pandas as pd


def grade_distribution(df: pd.DataFrame) -> pd.DataFrame:
    order = ["优秀", "良好", "中等", "及格", "不及格"]
    out = df["grade"].value_counts().reindex(order, fill_value=0).reset_index()
    out.columns = ["grade", "count"]
    return out


def dimension_summary(df: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in df.columns if c.endswith("_score") and c != "total_score"]
    rows = []
    for col in cols:
        rows.append({
            "dimension": col,
            "mean": df[col].mean(),
            "std": df[col].std(),
            "min": df[col].min(),
            "max": df[col].max(),
        })
    return pd.DataFrame(rows)
