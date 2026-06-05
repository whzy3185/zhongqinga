from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown
from paper_eval.utils import project_path, setup_logging


FIGURE_PLACEMENTS = {
    "6 数据预处理": [
        ("system_architecture.png", "系统总体架构图"),
        ("page_count_distribution.png", "附件论文页数分布"),
        ("char_count_distribution.png", "附件论文字数分布"),
        ("section_coverage_distribution.png", "章节覆盖率分布"),
    ],
    "8 问题一": [
        ("attachment1_total_scores.png", "附件1论文总分柱状图"),
        ("attachment1_grade_distribution.png", "附件1五级质量分布"),
        ("dimension_score_boxplot.png", "各维度得分箱线图"),
    ],
    "9 问题二": [
        ("feature_importance.png", "弱监督质量预测特征重要性"),
    ],
    "10 多智能体": [
        ("multi_agent_flow.png", "多智能体协同评分流程图"),
        ("agent_score_correlation_heatmap.png", "Agent评分相关性热力图"),
        ("agent_disagreement_heatmap.png", "Agent分歧热力图"),
    ],
    "11 权重优化": [
        ("weight_comparison.png", "不同优化算法的Agent权重"),
        ("optimization_curve.png", "权重优化收敛曲线"),
        ("weight_optimization_flow.png", "权重优化流程图"),
    ],
    "12 问题三": [
        ("attachment3_before_after_scores.png", "附件3优化前后预测得分对比"),
        ("sample_paper_radar.png", "样本论文维度雷达图"),
    ],
}


def table_lines_to_rows(lines: list[str]) -> list[list[str]]:
    rows = []
    for line in lines:
        if re.fullmatch(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def set_font(selection, size: int = 10, bold: bool = False, name: str = "宋体") -> None:
    selection.Font.Name = "Times New Roman"
    selection.Font.NameFarEast = name
    selection.Font.Size = size
    selection.Font.Bold = -1 if bold else 0


def add_paragraph(selection, text: str, size: int = 10, bold: bool = False, align: int = 0, name: str = "宋体") -> None:
    set_font(selection, size=size, bold=bold, name=name)
    selection.ParagraphFormat.Alignment = align
    selection.TypeText(text)
    selection.TypeParagraph()
    selection.ParagraphFormat.Alignment = 0


def add_table(doc, selection, rows: list[list[str]]) -> None:
    if not rows:
        return
    col_count = max(len(r) for r in rows)
    table = doc.Tables.Add(selection.Range, len(rows), col_count)
    table.Borders.Enable = True
    table.Range.Font.NameFarEast = "宋体"
    table.Range.Font.Size = 8
    for i, row in enumerate(rows, start=1):
        for j in range(1, col_count + 1):
            value = row[j - 1] if j <= len(row) else ""
            table.Cell(i, j).Range.Text = value
            if i == 1:
                table.Cell(i, j).Range.Font.Bold = True
    selection.SetRange(table.Range.End, table.Range.End)
    selection.TypeParagraph()


def add_figures(selection, figure_no: int, placements: list[tuple[str, str]]) -> int:
    fig_dir = project_path("outputs", "figures")
    for file_name, caption in placements:
        fig_path = fig_dir / file_name
        if not fig_path.exists():
            continue
        selection.TypeParagraph()
        inline = selection.InlineShapes.AddPicture(str(fig_path.resolve()), False, True)
        try:
            if inline.Width > 430:
                inline.Width = 430
        except Exception:
            pass
        selection.TypeParagraph()
        add_paragraph(selection, f"图 {figure_no}  {caption}", size=9, bold=False, align=1, name="宋体")
        figure_no += 1
    return figure_no


def build_word_report() -> tuple[Path, Path | None]:
    import win32com.client as win32

    md_path = project_path("paper", "main_corrected_model.md")
    if not md_path.exists():
        md_path = project_path("paper", "main.md")
    docx_path = project_path("paper", "main_with_figures.docx")
    pdf_path = project_path("paper", "main_with_figures.pdf")
    text = md_path.read_text(encoding="utf-8")
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    figure_no = 1
    table_buf: list[str] = []
    try:
        doc = word.Documents.Add()
        selection = word.Selection
        for raw in text.splitlines():
            line = raw.rstrip()
            if line.startswith("|") and line.endswith("|"):
                table_buf.append(line)
                continue
            if table_buf:
                add_table(doc, selection, table_lines_to_rows(table_buf))
                table_buf = []
            if not line.strip() or line.startswith("```"):
                continue
            if line.startswith("# "):
                add_paragraph(selection, line[2:].strip(), size=18, bold=True, align=1, name="黑体")
            elif line.startswith("## "):
                heading = line[3:].strip()
                add_paragraph(selection, heading, size=14, bold=True, align=0, name="黑体")
                for key, figs in FIGURE_PLACEMENTS.items():
                    if heading.startswith(key):
                        figure_no = add_figures(selection, figure_no, figs)
                        break
            elif line.startswith("### "):
                add_paragraph(selection, line[4:].strip(), size=12, bold=True, align=0, name="黑体")
            elif line.startswith("- "):
                add_paragraph(selection, "• " + line[2:].strip(), size=10, bold=False, align=0, name="宋体")
            else:
                cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
                cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
                add_paragraph(selection, cleaned, size=10, bold=False, align=0, name="宋体")
        if table_buf:
            add_table(doc, selection, table_lines_to_rows(table_buf))
        doc.SaveAs2(str(docx_path.resolve()), FileFormat=16)
        exported_pdf = None
        try:
            doc.ExportAsFixedFormat(str(pdf_path.resolve()), ExportFormat=17)
            exported_pdf = pdf_path
        except Exception:
            exported_pdf = None
        return docx_path, exported_pdf
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


def main() -> None:
    logger = setup_logging("word_report", project_path("outputs/logs/10_build_word_report.log"))
    docx_path, pdf_path = build_word_report()
    guide = [
        "# Word 装配稿生成报告",
        "",
        f"- 带图 Word：`{docx_path.relative_to(project_path())}`",
        f"- PDF 导出：`{pdf_path.relative_to(project_path()) if pdf_path else '未生成，Word COM 导出失败'}`",
        "",
        "## 自动插入图表",
        "",
    ]
    fig_no = 1
    for section, figs in FIGURE_PLACEMENTS.items():
        guide.append(f"### {section}")
        for file_name, caption in figs:
            if project_path("outputs", "figures", file_name).exists():
                guide.append(f"- 图 {fig_no}：{caption}（`{file_name}`）")
                fig_no += 1
        guide.append("")
    guide.append("## 人工微调建议")
    guide.append("")
    guide.append("1. 打开 `paper/main_with_figures.docx`，检查分页与图表位置。")
    guide.append("2. 按竞赛模板调整页眉页脚、页码、字体和行距。")
    guide.append("3. 若自动导出的 PDF 存在分页问题，直接在 Word 中另存 PDF。")
    write_markdown(project_path("reports", "WORD_ASSEMBLY_GUIDE.md"), "\n".join(guide))
    logger.info("word report generated: %s", docx_path)
    if pdf_path:
        logger.info("pdf generated: %s", pdf_path)


if __name__ == "__main__":
    main()
