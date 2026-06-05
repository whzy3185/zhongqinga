from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pypdf import PdfReader
from rapidocr_onnxruntime import RapidOCR

from paper_eval.io_pdf import extract_pdf
from paper_eval.structure_parser import parse_structure
from paper_eval.text_cleaner import clean_pdf_text
from paper_eval.utils import dump_json, project_path, setup_logging, source_root
from paper_eval.report_writer import md_table, write_markdown

import pandas as pd


TARGET_NAMES = {"25.pdf", "2-8.pdf"}


def find_targets() -> list[Path]:
    return sorted([p for p in source_root().rglob("*.pdf") if p.name in TARGET_NAMES], key=lambda x: x.name)


def ocr_page_image(ocr: RapidOCR, image_path: Path) -> tuple[str, int, float]:
    result, _ = ocr(str(image_path))
    if not result:
        return "", 0, 0.0
    rows = []
    confidences = []
    for box, text, conf in result:
        try:
            c = float(conf)
        except Exception:
            c = 0.0
        if c < 0.35 or not str(text).strip():
            continue
        y = min(pt[1] for pt in box)
        x = min(pt[0] for pt in box)
        rows.append((y, x, str(text).strip(), c))
        confidences.append(c)
    rows.sort(key=lambda item: (round(item[0] / 12) * 12, item[1]))
    text = "\n".join(item[2] for item in rows)
    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0
    return text, len(rows), avg_conf


def ocr_pdf(pdf_path: Path, ocr: RapidOCR) -> dict[str, object]:
    logger = setup_logging("ocr_candidates")
    reader = PdfReader(str(pdf_path))
    image_dir = project_path("outputs", "ocr_candidates", "page_images", pdf_path.stem)
    text_dir = project_path("outputs", "ocr_candidates", "texts")
    image_dir.mkdir(parents=True, exist_ok=True)
    text_dir.mkdir(parents=True, exist_ok=True)
    page_texts = []
    page_rows = []
    page_confs = []
    for i, page in enumerate(reader.pages, start=1):
        if not page.images:
            page_texts.append("")
            page_rows.append(0)
            page_confs.append(0.0)
            continue
        img = page.images[0]
        image_path = image_dir / f"page_{i:03d}_{img.name}"
        if not image_path.exists():
            image_path.write_bytes(img.data)
        text, row_count, avg_conf = ocr_page_image(ocr, image_path)
        page_texts.append(text)
        page_rows.append(row_count)
        page_confs.append(avg_conf)
        logger.info("ocr %s page %d/%d rows=%d conf=%.3f", pdf_path.name, i, len(reader.pages), row_count, avg_conf)
    full_text, cleaned_pages = clean_pdf_text(page_texts)
    base = extract_pdf(pdf_path)
    base["page_texts"] = cleaned_pages
    base["text"] = full_text
    base["text_chars"] = len(full_text)
    base["readable_text"] = len(full_text) > 100
    base["needs_ocr"] = False
    base["ocr_applied"] = True
    base["ocr_engine"] = "rapidocr_onnxruntime"
    base["ocr_page_rows"] = page_rows
    base["ocr_page_avg_confidence"] = page_confs
    base["ocr_avg_confidence"] = sum(page_confs) / len(page_confs) if page_confs else 0.0
    base["structure"] = parse_structure(full_text)
    dump_json(base, project_path("data", "extracted", f"{base['paper_id']}.json"))
    text_path = text_dir / f"{base['paper_id']}.txt"
    text_path.write_text(full_text, encoding="utf-8")
    return {
        "paper_id": base["paper_id"],
        "file_name": base["file_name"],
        "page_count": base["page_count"],
        "ocr_chars": len(full_text),
        "ocr_avg_confidence": base["ocr_avg_confidence"],
        "ocr_text_path": str(text_path.relative_to(project_path())),
        "json_path": str(project_path("data", "extracted", f"{base['paper_id']}.json").relative_to(project_path())),
    }


def main() -> None:
    logger = setup_logging("ocr_candidates", project_path("outputs/logs/15_ocr_candidates.log"))
    targets = find_targets()
    if not targets:
        raise FileNotFoundError("No OCR candidate PDF found by name.")
    ocr = RapidOCR()
    rows = []
    for pdf in targets:
        rows.append(ocr_pdf(pdf, ocr))
    df = pd.DataFrame(rows)
    df.to_csv(project_path("outputs/tables/ocr_results.csv"), index=False, encoding="utf-8-sig")
    report = "# OCR 候选 PDF 处理结果\n\n使用 `rapidocr_onnxruntime` 对图片型 PDF 进行本地 OCR，OCR 文本已回填到 `data/extracted/`，后续特征、评分、论文和提交包均使用 OCR 后文本。\n\n" + md_table(df, 10)
    write_markdown(project_path("reports/OCR_RESULTS.md"), report)
    logger.info("ocr complete: %d files", len(df))


if __name__ == "__main__":
    main()
