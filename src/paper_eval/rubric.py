from __future__ import annotations

from pathlib import Path
from typing import Any

from .utils import load_yaml, project_path


class Rubric:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else project_path("configs", "scoring_rubric.yaml")
        self.config = load_yaml(self.path)
        self.dimensions = self.config["dimensions"]
        self.validate()

    def validate(self) -> None:
        weights = [float(v["weight"]) for v in self.dimensions.values()]
        if abs(sum(weights) - 1.0) > 1e-6:
            raise ValueError(f"Rubric weights must sum to 1, got {sum(weights):.6f}")

    def weights(self) -> dict[str, float]:
        return {key: float(value["weight"]) for key, value in self.dimensions.items()}

    def names(self) -> dict[str, str]:
        return {key: value["name"] for key, value in self.dimensions.items()}
