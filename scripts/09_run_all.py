from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


STEPS = [
    "00_audit_inputs.py",
    "01_extract_pdfs.py",
    "15_ocr_candidates.py",
    "02_build_features.py",
    "03_rule_score.py",
    "04_train_ml_baseline.py",
    "05_run_multi_agent_score.py",
    "06_optimize_weights.py",
    "07_optimize_attachment3.py",
    "07_generate_figures.py",
    "08_generate_paper_draft.py",
    "11_optional_llm_review.py",
    # Corrected scoring chain. The old rule scores remain as baseline.
    "23_audit_scoring_failure.py",
    "24_build_validity_features.py",
    "25_corrected_score.py",
    "26_generate_corrected_figures.py",
    "27_generate_corrected_modeling_paper.py",
    # Final problem-1 scoring and Q1-Q2-Q3 linkage chain.
    "30_problem1_final_score.py",
    "31_audit_problem1_distribution.py",
    "32_generate_problem1_final_figures.py",
    "29_problem3_linkage_q1_q2.py",
    "35_problem1_semantic_grade_calibration.py",
    "36_audit_semantic_grade_calibration.py",
    "37_generate_semantic_grade_figures.py",
    "28_final_corrected_audit.py",
    "33_final_problem1_audit.py",
    "34_final_q1_q2_q3_linkage_audit.py",
    "10_build_word_report.py",
    "38_build_excel_tables_word.py",
    "14_rename_submission.py",
    # Keep packaging last so support materials include final audits and corrected outputs.
    "12_prepare_submission.py",
    "13_final_quality_audit.py",
    "12_prepare_submission.py",
]


def run_step(script: str) -> None:
    print(f"\n===== RUN {script} =====", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=str(ROOT), check=True)


def main() -> None:
    for step in STEPS:
        run_step(step)
    print("\nALL DONE", flush=True)


if __name__ == "__main__":
    main()
