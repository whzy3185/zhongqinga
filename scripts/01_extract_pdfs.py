from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.io_pdf import extract_pdf
from paper_eval.structure_parser import parse_structure
from paper_eval.utils import dump_json, project_path, setup_logging, source_root
from paper_eval.report_writer import write_markdown, md_table


def main() -> None:
    logger = setup_logging("extract", project_path("outputs/logs/01_extract_pdfs.log"))
    src = source_root()
    rows = []
    for pdf in sorted(src.rglob("*.pdf")):
        data = extract_pdf(pdf)
        data["structure"] = parse_structure(data["text"])
        dump_json(data, project_path("data/extracted", f"{data['paper_id']}.json"))
        rows.append({
            "paper_id": data["paper_id"],
            "file_name": data["file_name"],
            "attachment": data["attachment"],
            "page_count": data["page_count"],
            "char_count": data["text_chars"],
            "section_count": data["structure"]["section_count"],
            "has_abstract": data["structure"]["presence"].get("abstract", False),
            "has_references": data["structure"]["presence"].get("references", False),
            "needs_ocr": data["needs_ocr"],
        })
        logger.info("extracted %s chars=%s", data["paper_id"], data["text_chars"])
    summary = pd.DataFrame(rows)
    summary.to_csv(project_path("outputs/tables/extraction_summary.csv"), index=False, encoding="utf-8-sig")
    write_markdown(project_path("reports/EXTRACTION_SUMMARY.md"), "# PDF 批量解析摘要\n\n" + md_table(summary, 80))


if __name__ == "__main__":
    main()
