from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import md_table, write_markdown
from paper_eval.utils import project_path, setup_logging


REQUIRED_FILES = [
    "reports/PROBLEM_READING.md",
    "reports/ASSUMPTIONS.md",
    "reports/PAPER_DRAFT.md",
    "reports/AI_USAGE_DISCLOSURE.md",
    "reports/OPTIONAL_LLM_JUDGE.md",
    "reports/FINAL_PAPER_ASSEMBLY.md",
    "reports/SUBMISSION_MANIFEST.md",
    "outputs/tables/features.csv",
    "outputs/tables/attachment1_quality_grades.csv",
    "outputs/tables/attachment2_feature_quality_relation.csv",
    "outputs/tables/attachment2_prediction_stability.csv",
    "outputs/tables/agent_scores.csv",
    "outputs/tables/optimized_weights.csv",
    "outputs/tables/attachment3_revision_plan.csv",
    "outputs/tables/optional_llm_review.csv",
    "paper/main_with_figures.docx",
    "paper/main_with_figures.pdf",
    "submission/A题论文_数学建模论文智能评估系统.pdf",
    "submission/A题论文_数学建模论文智能评估系统.docx",
    "submission/A题支撑材料_zhongqingA.zip",
    "submission/AI工具使用详情说明.md",
    "submission/SUBMISSION_MANIFEST.md",
]


def file_row(rel_path: str) -> dict[str, object]:
    p = project_path(rel_path)
    return {
        "item": rel_path,
        "check_type": "file_exists",
        "status": "PASS" if p.exists() and p.stat().st_size > 0 else "FAIL",
        "detail": f"{p.stat().st_size} bytes" if p.exists() else "missing",
    }


def pdf_row(rel_path: str, min_pages: int = 8, max_pages: int = 30) -> dict[str, object]:
    p = project_path(rel_path)
    if not p.exists():
        return {"item": rel_path, "check_type": "pdf_pages", "status": "FAIL", "detail": "missing"}
    try:
        pages = len(PdfReader(str(p)).pages)
        status = "PASS" if min_pages <= pages <= max_pages else "WARN"
        return {"item": rel_path, "check_type": "pdf_pages", "status": status, "detail": f"{pages} pages"}
    except Exception as exc:
        return {"item": rel_path, "check_type": "pdf_pages", "status": "FAIL", "detail": str(exc)}


def zip_row(rel_path: str) -> dict[str, object]:
    p = project_path(rel_path)
    if not p.exists():
        return {"item": rel_path, "check_type": "zip_contents", "status": "FAIL", "detail": "missing"}
    required_inside = [
        "A_paper_eval_system_materials/scripts/09_run_all.py",
        "A_paper_eval_system_materials/src/paper_eval/rule_scorer.py",
        "A_paper_eval_system_materials/reports/PAPER_DRAFT.md",
        "A_paper_eval_system_materials/outputs/tables/features.csv",
    ]
    with zipfile.ZipFile(p) as z:
        names = set(z.namelist())
    missing = [x for x in required_inside if x not in names]
    return {
        "item": rel_path,
        "check_type": "zip_contents",
        "status": "PASS" if not missing else "FAIL",
        "detail": f"{len(names)} files; missing={missing}",
    }


def data_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    features = pd.read_csv(project_path("outputs/tables/features.csv"))
    a1 = pd.read_csv(project_path("outputs/tables/attachment1_quality_grades.csv"))
    rev = pd.read_csv(project_path("outputs/tables/attachment3_revision_plan.csv"))
    llm = pd.read_csv(project_path("outputs/tables/optional_llm_review.csv"))
    rows.append({
        "item": "features.csv",
        "check_type": "row_count",
        "status": "PASS" if len(features) == 43 else "FAIL",
        "detail": f"{len(features)} rows; attachments={features['attachment'].value_counts().to_dict()}",
    })
    rows.append({
        "item": "attachment1_quality_grades.csv",
        "check_type": "grade_count",
        "status": "PASS" if len(a1) == 30 and set(a1["grade"]).issubset({"优秀", "良好", "中等", "及格", "不及格"}) else "FAIL",
        "detail": str(a1["grade"].value_counts().to_dict()),
    })
    rows.append({
        "item": "attachment3_revision_plan.csv",
        "check_type": "given_prior",
        "status": "PASS" if len(rev) == 3 and set(rev["before_grade"]) == {"中等"} else "FAIL",
        "detail": rev[["paper_id", "before_grade", "after_grade_pred"]].to_dict("records"),
    })
    rows.append({
        "item": "optional_llm_review.csv",
        "check_type": "external_api",
        "status": "PASS" if len(llm) == 43 and (llm["external_api_called"] == False).all() else "FAIL",
        "detail": f"{len(llm)} rows; external_api_called={llm['external_api_called'].unique().tolist()}",
    })
    ocr = features[features["needs_ocr"] == 1][["paper_id", "file_name", "attachment"]].to_dict("records")
    rows.append({
        "item": "OCR candidates",
        "check_type": "ocr_status",
        "status": "WARN" if len(ocr) else "PASS",
        "detail": str(ocr),
    })
    return rows


def main() -> None:
    logger = setup_logging("final_quality_audit", project_path("outputs/logs/13_final_quality_audit.log"))
    rows = [file_row(p) for p in REQUIRED_FILES]
    rows.append(pdf_row("paper/main_with_figures.pdf"))
    rows.append(pdf_row("submission/A题论文_数学建模论文智能评估系统.pdf"))
    rows.append(zip_row("submission/A题支撑材料_zhongqingA.zip"))
    rows.extend(data_rows())
    df = pd.DataFrame(rows)
    df.to_csv(project_path("outputs/tables/final_quality_audit.csv"), index=False, encoding="utf-8-sig")
    summary = df["status"].value_counts().to_dict()
    conclusion = (
        "当前存在 `WARN` 或 `FAIL`，请优先查看明细中的对应项目。"
        if summary.get("WARN", 0) or summary.get("FAIL", 0)
        else "OCR 候选样本已完成本地 OCR 并回填下游链路；当前审计无 WARN。"
    )
    report = f"""# 最终质量审计报告

## 结论

审计状态统计：{summary}

{conclusion}

## 明细

{md_table(df, 80)}
"""
    write_markdown(project_path("reports/FINAL_QUALITY_AUDIT.md"), report)
    logger.info("final quality audit complete: %s", summary)


if __name__ == "__main__":
    main()
