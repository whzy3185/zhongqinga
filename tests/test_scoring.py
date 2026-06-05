from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.rule_scorer import score_paper


class ScoringTest(unittest.TestCase):
    def test_score_range_and_grade(self):
        features = {
            "paper_id": "demo",
            "file_name": "demo.pdf",
            "attachment": "attachment1",
            "topic": "A",
            "needs_ocr": 0,
            "has_abstract": 1,
            "has_keywords": 1,
            "has_assumptions": 1,
            "has_symbols": 1,
            "has_modeling": 1,
            "has_solution": 1,
            "has_results": 1,
            "has_references": 1,
            "structure_order_score": 0.9,
            "abstract_len": 800,
            "logic_connector_density": 2.0,
            "result_keyword_count": 20,
            "formula_density": 1.5,
            "model_keyword_count": 30,
            "assumption_count": 4,
            "formula_count_regex": 12,
            "algorithm_keyword_count": 10,
            "table_count_regex": 5,
            "figure_count_regex": 4,
            "sensitivity_keyword_count": 4,
            "numeric_result_density": 6,
            "evaluation_keyword_count": 6,
            "reference_count": 8,
            "page_count": 20,
            "has_ai_statement": 0,
            "innovation_keyword_count": 8,
        }
        score = score_paper(features)
        self.assertGreaterEqual(score["total_score"], 0)
        self.assertLessEqual(score["total_score"], 100)
        self.assertIn(score["grade"], {"优秀", "良好", "中等", "及格", "不及格"})
