from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown
from paper_eval.utils import project_path, setup_logging


def normalize_team_code(code: str) -> str:
    code = code.strip().upper()
    if not re.fullmatch(r"A\d{6,12}", code):
        raise ValueError("队伍编号格式应类似 A202600001，请传入以 A 开头的题号+队伍编号。")
    return code


def rename_submission(team_code: str) -> list[Path]:
    team_code = normalize_team_code(team_code)
    src_pdf = project_path("submission", "A题论文_数学建模论文智能评估系统.pdf")
    src_docx = project_path("submission", "A题论文_数学建模论文智能评估系统.docx")
    src_zip = project_path("submission", "A题支撑材料_zhongqingA.zip")
    src_ai = project_path("submission", "AI工具使用详情说明.md")
    dst_dir = project_path("submission", "final_named")
    dst_dir.mkdir(parents=True, exist_ok=True)
    mapping = [
        (src_pdf, dst_dir / f"{team_code}.pdf"),
        (src_docx, dst_dir / f"{team_code}.docx"),
        (src_zip, dst_dir / f"{team_code}材料.zip"),
        (src_ai, dst_dir / f"{team_code}AI工具使用详情说明.md"),
    ]
    written = []
    for src, dst in mapping:
        if not src.exists():
            raise FileNotFoundError(src)
        shutil.copy2(src, dst)
        written.append(dst)
    manifest = "# 队伍编号命名提交文件\n\n" + "\n".join([f"- `{p.name}`：{p.stat().st_size} bytes" for p in written])
    write_markdown(dst_dir / "FINAL_NAMED_MANIFEST.md", manifest)
    return written


def write_guide() -> None:
    guide = """# 队伍编号重命名指南

竞赛细则要求论文命名格式为：题号+队伍编号，例如 `A202600001.pdf`。支撑材料通常命名为 `A202600001材料.zip`。

## 使用方法

```powershell
cd D:\\zhongqingA\\A_paper_eval_system
python scripts\\14_rename_submission.py A202600001
```

运行后会在 `submission/final_named/` 生成：

- `A202600001.pdf`
- `A202600001.docx`
- `A202600001材料.zip`
- `A202600001AI工具使用详情说明.md`

请把 `A202600001` 替换为真实队伍编号。脚本只复制文件，不会删除原始提交包。
"""
    write_markdown(project_path("reports", "TEAM_RENAME_GUIDE.md"), guide)


def main() -> None:
    logger = setup_logging("rename_submission", project_path("outputs/logs/14_rename_submission.log"))
    write_guide()
    if len(sys.argv) <= 1:
        logger.info("guide generated; no team code provided")
        return
    written = rename_submission(sys.argv[1])
    logger.info("renamed files: %s", [str(p) for p in written])


if __name__ == "__main__":
    main()
