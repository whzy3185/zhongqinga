from __future__ import annotations

import json
import logging
import random
import re
from pathlib import Path
from typing import Any

import numpy as np

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SEED = 20260604


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def load_yaml(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    if yaml is None:
        raise RuntimeError("PyYAML is required to read config files.")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def dump_json(obj: Any, path: str | Path) -> None:
    path = Path(path)
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        json.dump(sanitize_for_json(obj), f, ensure_ascii=False, indent=2)


def read_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def strip_surrogates(text: str) -> str:
    return re.sub(r"[\ud800-\udfff]", "", text)


def sanitize_for_json(obj: Any) -> Any:
    if isinstance(obj, str):
        return strip_surrogates(obj)
    if isinstance(obj, list):
        return [sanitize_for_json(x) for x in obj]
    if isinstance(obj, dict):
        return {sanitize_for_json(k): sanitize_for_json(v) for k, v in obj.items()}
    return obj


def setup_logging(name: str, log_path: str | Path | None = None) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    stream = logging.StreamHandler()
    stream.setFormatter(formatter)
    logger.addHandler(stream)
    if log_path is not None:
        ensure_dir(Path(log_path).parent)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    return logger


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)


def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return float(max(low, min(high, value)))


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator == 0:
        return default
    return float(numerator) / float(denominator)


def grade_from_score(score: float) -> str:
    if score >= 85:
        return "优秀"
    if score >= 75:
        return "良好"
    if score >= 65:
        return "中等"
    if score >= 55:
        return "及格"
    return "不及格"


def normalize_weights(weights: dict[str, float]) -> dict[str, float]:
    total = sum(max(0.0, float(v)) for v in weights.values())
    if total <= 0:
        n = len(weights)
        return {k: 1.0 / n for k in weights}
    return {k: max(0.0, float(v)) / total for k, v in weights.items()}


def source_root() -> Path:
    cfg = load_yaml(project_path("configs", "base.yaml"))
    return Path(cfg["source_root"])


def attachment_from_path(path: str | Path) -> str:
    s = str(path).replace("\\", "/")
    if "附件1" in s:
        return "attachment1"
    if "附件2" in s:
        return "attachment2"
    if "附件3" in s:
        return "attachment3"
    return "problem_docs"


def paper_id_from_path(path: str | Path) -> str:
    p = Path(path)
    attachment = attachment_from_path(path)
    stem = p.stem.replace(" ", "_")
    prefix = {"attachment1": "a1", "attachment2": "a2", "attachment3": "a3"}.get(attachment, "doc")
    return f"{prefix}_{stem}"
