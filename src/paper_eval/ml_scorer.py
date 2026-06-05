from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import LeaveOneOut, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from .utils import set_seed


DROP_COLUMNS = {"paper_id", "file_name", "attachment", "topic", "grade"}


def numeric_feature_columns(df: pd.DataFrame) -> list[str]:
    cols = []
    for c in df.columns:
        if c in DROP_COLUMNS or c.endswith("_score") or c == "total_score":
            continue
        if pd.api.types.is_numeric_dtype(df[c]):
            cols.append(c)
    return cols


def train_weak_regressors(df: pd.DataFrame, target_col: str = "total_score") -> tuple[pd.DataFrame, pd.DataFrame]:
    set_seed()
    feature_cols = numeric_feature_columns(df)
    X = df[feature_cols].fillna(0).to_numpy(float)
    y = df[target_col].to_numpy(float)
    if len(df) <= 12:
        splitter = LeaveOneOut()
        cv_name = "LOOCV"
    else:
        splitter = KFold(n_splits=min(5, len(df)), shuffle=True, random_state=20260604)
        cv_name = "KFold"
    models = {
        "Ridge": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=1.0))]),
        "RandomForestRegressor": RandomForestRegressor(n_estimators=120, random_state=20260604, min_samples_leaf=2),
        "GradientBoostingRegressor": GradientBoostingRegressor(random_state=20260604),
    }
    metrics = []
    pred_rows = []
    for name, model in models.items():
        preds = np.zeros(len(df))
        for train_idx, test_idx in splitter.split(X):
            model.fit(X[train_idx], y[train_idx])
            preds[test_idx] = model.predict(X[test_idx])
        mae = mean_absolute_error(y, preds)
        rmse = float(np.sqrt(mean_squared_error(y, preds)))
        sp = spearmanr(y, preds).correlation if len(np.unique(preds)) > 1 else 0.0
        metrics.append({"model": name, "cv": cv_name, "mae": mae, "rmse": rmse, "spearman": 0 if np.isnan(sp) else sp, "sample_size": len(df), "label_type": "weak_rule_score"})
        for pid, truth, pred in zip(df["paper_id"], y, preds):
            pred_rows.append({"paper_id": pid, "model": name, "weak_target": truth, "prediction": pred})
    return pd.DataFrame(metrics), pd.DataFrame(pred_rows)


def feature_importance(df: pd.DataFrame, target_col: str = "total_score") -> pd.DataFrame:
    feature_cols = numeric_feature_columns(df)
    X = df[feature_cols].fillna(0).to_numpy(float)
    y = df[target_col].to_numpy(float)
    model = RandomForestRegressor(n_estimators=200, random_state=20260604, min_samples_leaf=2)
    model.fit(X, y)
    return pd.DataFrame({"feature": feature_cols, "importance": model.feature_importances_}).sort_values("importance", ascending=False)


def feature_quality_relation(df: pd.DataFrame, target_col: str = "total_score") -> pd.DataFrame:
    rows = []
    for col in numeric_feature_columns(df):
        x = df[col].fillna(0).to_numpy(float)
        y = df[target_col].to_numpy(float)
        if len(np.unique(x)) <= 1:
            corr, p = 0.0, 1.0
        else:
            res = spearmanr(x, y)
            corr, p = float(res.correlation or 0), float(res.pvalue or 1)
        rows.append({"feature": col, "spearman": corr, "p_value": p, "abs_spearman": abs(corr)})
    return pd.DataFrame(rows).sort_values("abs_spearman", ascending=False)


def bootstrap_stability(df: pd.DataFrame, target_col: str = "total_score", rounds: int = 160) -> pd.DataFrame:
    rng = np.random.default_rng(20260604)
    cols = numeric_feature_columns(df)
    rows = []
    if len(df) < 3:
        return pd.DataFrame(rows)
    for b in range(rounds):
        idx = rng.choice(len(df), size=len(df), replace=True)
        sample = df.iloc[idx].reset_index(drop=True)
        rel = feature_quality_relation(sample, target_col).head(8)
        for _, r in rel.iterrows():
            rows.append({"round": b, "feature": r["feature"], "spearman": r["spearman"]})
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    summary = out.groupby("feature").agg(mean_spearman=("spearman", "mean"), std_spearman=("spearman", "std"), selected_times=("feature", "size")).reset_index()
    return summary.sort_values(["selected_times", "mean_spearman"], ascending=False)
