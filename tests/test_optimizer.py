from pathlib import Path
import sys
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.optimizer import objective, weighted_scores


class OptimizerTest(unittest.TestCase):
    def test_optimizer_objective_runs(self):
        df = pd.DataFrame({
            "StructureAgent_score": [60, 70, 80],
            "LogicAgent_score": [62, 72, 82],
            "MethodAgent_score": [58, 75, 86],
            "EvidenceAgent_score": [55, 73, 84],
            "IntegrityAgent_score": [65, 71, 79],
        })
        weights = {
            "StructureAgent": 0.2,
            "LogicAgent": 0.2,
            "MethodAgent": 0.2,
            "EvidenceAgent": 0.2,
            "IntegrityAgent": 0.2,
        }
        scores = weighted_scores(df, weights)
        self.assertEqual(len(scores), 3)
        self.assertGreater(objective(df, weights), -100)
