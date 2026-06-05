from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.feature_extractor import extract_features


class FeatureExtractorTest(unittest.TestCase):
    def test_feature_extractor_minimal_text(self):
        data = {
            "paper_id": "demo",
            "file_name": "demo.pdf",
            "attachment": "attachment1",
            "page_count": 3,
            "file_size": 100,
            "readable_text": True,
            "needs_ocr": False,
            "page_texts": ["摘要 本文建立模型。关键词 模型 优化"],
            "text": "摘要 本文建立模型。关键词 模型 优化\n模型假设 假设1\n符号说明 x 为变量\n模型建立 y=x\n模型求解 算法步骤\n结果分析 表1 结果\n参考文献 [1]",
        }
        f = extract_features(data)
        self.assertEqual(f["has_abstract"], 1)
        self.assertGreaterEqual(f["formula_count_regex"], 1)
        self.assertGreaterEqual(f["reference_count"], 1)
