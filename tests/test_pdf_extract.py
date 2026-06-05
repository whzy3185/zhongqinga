from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.io_pdf import extract_pdf
from paper_eval.utils import source_root


class PdfExtractTest(unittest.TestCase):
    def test_problem_pdf_extracts_text(self):
        pdf = next(source_root().glob("A题*.pdf"))
        data = extract_pdf(pdf)
        self.assertEqual(data["page_count"], 2)
        self.assertGreater(data["text_chars"], 500)
        self.assertTrue("问题 1" in data["text"] or "问题1" in data["text"])
