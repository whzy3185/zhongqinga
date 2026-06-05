from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_final_reports, write_markdown
from paper_eval.utils import ensure_dir, project_path, setup_logging


def main() -> None:
    logger = setup_logging("paper", project_path("outputs/logs/08_generate_paper_draft.log"))
    ensure_dir(project_path("paper/tables"))
    for table in project_path("outputs/tables").glob("*.csv"):
        shutil.copy2(table, project_path("paper/tables", table.name))
    write_final_reports()
    logger.info("paper draft complete")


if __name__ == "__main__":
    main()
