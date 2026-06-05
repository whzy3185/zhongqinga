from __future__ import annotations

import itertools
import math
import random
from typing import Any

import numpy as np
import pandas as pd

from .utils import normalize_weights, set_seed


AGENT_NAMES = ["StructureAgent", "LogicAgent", "MethodAgent", "EvidenceAgent", "IntegrityAgent"]


def weighted_scores(df: pd.DataFrame, weights: dict[str, float]) -> np.ndarray:
    w = normalize_weights(weights)
    arr = np.zeros(len(df))
    for agent in AGENT_NAMES:
        arr += df[f"{agent}_score"].to_numpy(float) * w[agent]
    return arr


def objective(df: pd.DataFrame, weights: dict[str, float]) -> float:
    scores = weighted_scores(df, weights)
    if len(scores) == 0:
        return -1e9
    spread = float(np.std(scores))
    q_spread = float(np.percentile(scores, 80) - np.percentile(scores, 20)) if len(scores) >= 5 else spread
    agent_matrix = df[[f"{a}_score" for a in AGENT_NAMES]].to_numpy(float)
    disagreement = float(np.mean(np.std(agent_matrix, axis=1))) if len(agent_matrix) else 0.0
    # Bootstrap stability: lower variation of ranking under resampling is better.
    rng = np.random.default_rng(20260604)
    boot_means = []
    for _ in range(40):
        idx = rng.choice(len(scores), size=len(scores), replace=True)
        boot_means.append(float(np.mean(scores[idx])))
    stability_penalty = float(np.std(boot_means))
    entropy = -sum(v * math.log(max(v, 1e-9)) for v in normalize_weights(weights).values())
    return 1.4 * q_spread + 0.7 * spread + 0.8 * entropy - 0.45 * disagreement - 0.25 * stability_penalty


def _valid_weights(vals: list[float], low: float, high: float) -> bool:
    return abs(sum(vals) - 1.0) < 1e-8 and all(low <= v <= high for v in vals)


def grid_search(df: pd.DataFrame, step: float = 0.05, low: float = 0.05, high: float = 0.45) -> tuple[dict[str, float], list[dict[str, Any]]]:
    values = [round(x, 2) for x in np.arange(low, high + 1e-9, step)]
    best_w = {a: 1 / len(AGENT_NAMES) for a in AGENT_NAMES}
    best_obj = -1e9
    trace = []
    for combo in itertools.product(values, repeat=len(AGENT_NAMES) - 1):
        last = round(1.0 - sum(combo), 2)
        vals = list(combo) + [last]
        if not _valid_weights(vals, low, high):
            continue
        weights = dict(zip(AGENT_NAMES, vals))
        obj = objective(df, weights)
        trace.append({"iteration": len(trace), "objective": obj, "method": "grid"})
        if obj > best_obj:
            best_obj, best_w = obj, weights
    return best_w, trace


def _repair(vec: np.ndarray, low: float, high: float) -> np.ndarray:
    vec = np.clip(vec, low, high)
    for _ in range(80):
        diff = 1.0 - vec.sum()
        if abs(diff) < 1e-9:
            break
        room = (high - vec) if diff > 0 else (vec - low)
        if room.sum() <= 1e-12:
            break
        vec += diff * room / room.sum()
        vec = np.clip(vec, low, high)
    return vec / vec.sum()


def genetic_algorithm(df: pd.DataFrame, population: int = 36, generations: int = 60, low: float = 0.05, high: float = 0.45, mutation_scale: float = 0.08) -> tuple[dict[str, float], list[dict[str, Any]]]:
    set_seed()
    rng = np.random.default_rng(20260604)
    pop = [_repair(rng.dirichlet(np.ones(len(AGENT_NAMES))), low, high) for _ in range(population)]
    trace = []
    for gen in range(generations):
        scored = [(objective(df, dict(zip(AGENT_NAMES, ind))), ind) for ind in pop]
        scored.sort(reverse=True, key=lambda x: x[0])
        trace.append({"iteration": gen, "objective": scored[0][0], "method": "ga"})
        elites = [ind for _, ind in scored[: max(4, population // 5)]]
        new_pop = elites[:]
        while len(new_pop) < population:
            p1, p2 = random.sample(elites, 2)
            alpha = rng.random()
            child = alpha * p1 + (1 - alpha) * p2 + rng.normal(0, mutation_scale, len(AGENT_NAMES))
            new_pop.append(_repair(child, low, high))
        pop = new_pop
    best = max(pop, key=lambda ind: objective(df, dict(zip(AGENT_NAMES, ind))))
    return dict(zip(AGENT_NAMES, map(float, best))), trace


def simulated_annealing(df: pd.DataFrame, iterations: int = 500, low: float = 0.05, high: float = 0.45, initial_temp: float = 1.0, cooling: float = 0.985) -> tuple[dict[str, float], list[dict[str, Any]]]:
    rng = np.random.default_rng(20260604)
    current = _repair(np.ones(len(AGENT_NAMES)) / len(AGENT_NAMES), low, high)
    current_obj = objective(df, dict(zip(AGENT_NAMES, current)))
    best, best_obj = current.copy(), current_obj
    temp = initial_temp
    trace = []
    for i in range(iterations):
        proposal = _repair(current + rng.normal(0, 0.04, len(AGENT_NAMES)), low, high)
        prop_obj = objective(df, dict(zip(AGENT_NAMES, proposal)))
        accept = prop_obj > current_obj or rng.random() < math.exp((prop_obj - current_obj) / max(temp, 1e-9))
        if accept:
            current, current_obj = proposal, prop_obj
        if current_obj > best_obj:
            best, best_obj = current.copy(), current_obj
        trace.append({"iteration": i, "objective": best_obj, "method": "sa"})
        temp *= cooling
    return dict(zip(AGENT_NAMES, map(float, best))), trace


def compare_methods(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    methods = {
        "grid": grid_search,
        "ga": genetic_algorithm,
        "sa": simulated_annealing,
    }
    rows = []
    traces = []
    for name, func in methods.items():
        weights, trace = func(df)
        scores = weighted_scores(df, weights)
        rows.append({
            "method": name,
            "objective": objective(df, weights),
            "mean_score": float(np.mean(scores)),
            "std_score": float(np.std(scores)),
            **weights,
        })
        traces.extend(trace)
    return pd.DataFrame(rows).sort_values("objective", ascending=False), pd.DataFrame(traces)
