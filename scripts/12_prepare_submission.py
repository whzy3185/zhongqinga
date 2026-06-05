from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown
from paper_eval.utils import project_path, setup_logging


AI_DISCLOSURE = """# AI 工具使用详情说明

## 使用声明

本项目在建模工程搭建、代码生成、结果整理、论文初稿撰写和图表装配过程中使用了 AI 编程与写作辅助工具。核心建模思路、指标体系、代码运行、结果复核和最终取舍仍需由参赛队人工确认。

## AI 工具信息

| 工具名称 | 版本/型号 | 开发机构/公司 | 使用日期 |
|---|---|---|---|
| OpenAI Codex | GPT-5-based coding agent | OpenAI | 2026-06-04 |

## 具体使用目的和环节

1. 读取题面后辅助规划工程任务链。
2. 生成 Python 工程代码、配置文件、脚本和单元测试。
3. 根据程序输出整理表格、报告、图表说明和论文初稿。
4. 自动化生成 Word 装配稿和 PDF 预览。
5. 形成后续任务链分析和复现说明。

## 关键交互记录摘要

- 用户要求先解压附件、审题、评估任务链，再开展比赛工作。
- 用户要求每一轮结束后生成后续任务链分析。
- 用户要求继续参照任务链完善所有内容，并注意使用新颖学术文章。

## 采纳内容与人工修改情况

AI 输出被用于生成可复现工程、弱监督评分模型、多智能体优化模型、论文初稿和图表装配稿。最终 Word 模板格式、图表位置、摘要页、页眉页脚、页码和最终 PDF 提交版本仍建议人工复核和微调。

## 风险说明

AI 工具不作为专家评分来源。论文中涉及 AI 生成痕迹检测的 AIRisk 仅作为风险提示，不作为违规判定。
"""


SUPPORT_README = """# 支撑材料说明

## 一键复现

```powershell
cd A_paper_eval_system
python scripts\\09_run_all.py
python -m unittest discover -s tests
```

## 主要目录

- `configs/`：评分规则、Agent 配置和优化参数。
- `src/paper_eval/`：核心模块。
- `scripts/`：阶段化运行脚本。
- `outputs/tables/`：特征、评分、优化和预测结果表。
- `outputs/figures/`：论文图表。
- `reports/`：审题、假设、方法、实验、验证、任务链和装配报告。
- `paper/`：论文初稿、带图 Word/PDF、Excel 表格版 Word/PDF 和表格工作簿。

## 注意

赛题原始 PDF 未重复打包到支撑材料压缩包中。原始题面与附件位于 `D:\\zhongqingA\\source_unpack`。`附件1\\25.pdf` 和 `附件2\\2-8.pdf` 当前为 OCR 候选。
"""


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def should_skip_support_file(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}


def copy_tree_filtered(src: Path, dst: Path, patterns: tuple[str, ...] | None = None) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    if patterns is None:
        for item in src.rglob("*"):
            if item.is_file() and not should_skip_support_file(item):
                rel = item.relative_to(src)
                copy_file(item, dst / rel)
    else:
        for pattern in patterns:
            for item in src.rglob(pattern):
                if item.is_file() and not should_skip_support_file(item):
                    rel = item.relative_to(src)
                    copy_file(item, dst / rel)


def zip_dir(src: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for item in src.rglob("*"):
            if item.is_file() and not should_skip_support_file(item):
                z.write(item, item.relative_to(src.parent))


def prepare_submission() -> None:
    submission = project_path("submission")
    staging = submission / "A_paper_eval_system_materials"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)

    write_markdown(project_path("reports", "AI_USAGE_DISCLOSURE.md"), AI_DISCLOSURE)
    write_markdown(project_path("paper", "AI工具使用详情说明.md"), AI_DISCLOSURE)
    write_markdown(project_path("reports", "SUPPORT_MATERIALS_README.md"), SUPPORT_README)

    preferred_docx = project_path("paper", "main_with_excel_tables.docx")
    preferred_pdf = project_path("paper", "main_with_excel_tables.pdf")
    if not preferred_docx.exists():
        preferred_docx = project_path("paper", "main_with_figures.docx")
    if not preferred_pdf.exists():
        preferred_pdf = project_path("paper", "main_with_figures.pdf")
    copy_file(preferred_pdf, submission / "A题论文_数学建模论文智能评估系统.pdf")
    copy_file(preferred_docx, submission / "A题论文_数学建模论文智能评估系统.docx")
    copy_file(project_path("paper", "AI工具使用详情说明.md"), submission / "AI工具使用详情说明.md")

    for folder in ["configs", "src", "scripts", "tests"]:
        copy_tree_filtered(project_path(folder), staging / folder)
    copy_tree_filtered(project_path("outputs", "tables"), staging / "outputs" / "tables", ("*.csv",))
    copy_tree_filtered(project_path("outputs", "figures"), staging / "outputs" / "figures", ("*.png",))
    copy_tree_filtered(project_path("reports"), staging / "reports", ("*.md",))
    copy_tree_filtered(project_path("paper"), staging / "paper", ("*.md", "*.tex", "*.docx", "*.pdf", "*.xlsx"))
    copy_file(project_path("README.md"), staging / "README.md")
    copy_file(project_path("requirements.txt"), staging / "requirements.txt")
    copy_file(project_path("WORK_CONTINUATION.md"), staging / "WORK_CONTINUATION.md")

    write_markdown(staging / "SUPPORT_MATERIALS_README.md", SUPPORT_README)
    zip_path = submission / "A题支撑材料_zhongqingA.zip"

    def build_manifest() -> str:
        return f"""# 提交材料清单

## 推荐提交文件

| 文件 | 说明 |
|---|---|
| `A题论文_数学建模论文智能评估系统.pdf` | 最终论文 PDF 预览稿，优先使用 Excel 表格版 |
| `A题论文_数学建模论文智能评估系统.docx` | 可编辑 Word 稿，优先使用 Excel 表格版 |
| `A题支撑材料_zhongqingA.zip` | 代码、配置、结果表、图表、报告和论文源文件 |
| `AI工具使用详情说明.md` | AI 工具使用披露 |

## 文件状态

- PDF 是否存在：{(submission / 'A题论文_数学建模论文智能评估系统.pdf').exists()}
- DOCX 是否存在：{(submission / 'A题论文_数学建模论文智能评估系统.docx').exists()}
- 支撑材料 ZIP 是否存在：{zip_path.exists()}
- ZIP 大小：{zip_path.stat().st_size if zip_path.exists() else 0} 字节

## 复现命令

```powershell
cd A_paper_eval_system_materials
python scripts\\09_run_all.py
python -m unittest discover -s tests
```
"""

    manifest = build_manifest()
    write_markdown(submission / "SUBMISSION_MANIFEST.md", manifest)
    write_markdown(project_path("reports", "SUBMISSION_MANIFEST.md"), manifest)
    write_markdown(staging / "reports" / "SUBMISSION_MANIFEST.md", manifest)
    zip_dir(staging, zip_path)
    manifest = build_manifest()
    write_markdown(submission / "SUBMISSION_MANIFEST.md", manifest)
    write_markdown(project_path("reports", "SUBMISSION_MANIFEST.md"), manifest)
    write_markdown(staging / "reports" / "SUBMISSION_MANIFEST.md", manifest)
    zip_dir(staging, zip_path)


def main() -> None:
    logger = setup_logging("prepare_submission", project_path("outputs/logs/12_prepare_submission.log"))
    prepare_submission()
    logger.info("submission prepared at %s", project_path("submission"))


if __name__ == "__main__":
    main()
