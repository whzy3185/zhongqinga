from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.report_writer import write_markdown
from paper_eval.utils import project_path, setup_logging


FIGURE_PLACEMENTS = {
    "4 问题一": [
        ("problem1_raw_corrected_final_scores.png", "问题一 raw、corrected 与 S_p1_final 得分对比"),
        ("problem1_semantic_grade_distribution.png", "附件1语义校准最终等级分布"),
        ("problem1_grade_centers_comparison.png", "问题一等级中心对比"),
    ],
    "5 问题二": [
        ("feature_importance.png", "弱监督质量预测特征重要性"),
        ("problem2_key_feature_weights.png", "问题二关键特征权重"),
    ],
    "6 corrected": [
        ("raw_vs_corrected_scores.png", "原始规则分与修正分对比"),
        ("attachment3_raw_corrected_prior.png", "附件3原始分、修正分与题面先验对比"),
        ("quantity_vs_validity_scatter.png", "数量型特征与有效性门控关系"),
    ],
    "7 多智能体": [
        ("multi_agent_flow.png", "多智能体协同评分流程图"),
        ("agent_score_correlation_heatmap.png", "Agent评分相关性热力图"),
        ("weight_comparison.png", "不同优化算法的Agent权重"),
    ],
    "8 问题三": [
        ("attachment3_before_after_scores.png", "附件3优化前后预测得分对比"),
        ("sample_paper_radar.png", "样本论文维度雷达图"),
    ],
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


def markdown_table_blocks(text: str) -> list[list[list[str]]]:
    blocks: list[list[list[str]]] = []
    table_buf: list[str] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("|") and line.endswith("|"):
            table_buf.append(line)
            continue
        if table_buf:
            blocks.append(table_lines_to_rows(table_buf))
            table_buf = []
    if table_buf:
        blocks.append(table_lines_to_rows(table_buf))
    return blocks


def excel_col_name(index: int) -> str:
    name = ""
    while index:
        index, rem = divmod(index - 1, 26)
        name = chr(65 + rem) + name
    return name


def set_font(selection, size: int = 10, bold: bool = False, name: str = "宋体") -> None:
    selection.Font.Name = "Times New Roman"
    selection.Font.NameFarEast = name
    selection.Font.Size = size
    selection.Font.Bold = -1 if bold else 0


def apply_paragraph_format(selection, size: int, align: int = 0, first_line: bool = False) -> None:
    pf = selection.ParagraphFormat
    pf.Alignment = align
    pf.LineSpacingRule = 5
    pf.LineSpacing = size * 1.25
    pf.SpaceBefore = 0
    pf.SpaceAfter = 0
    pf.FirstLineIndent = 24 if first_line else 0


def add_paragraph(
    selection,
    text: str,
    size: int = 12,
    bold: bool = False,
    align: int = 0,
    name: str = "宋体",
    first_line: bool = False,
) -> None:
    set_font(selection, size=size, bold=bold, name=name)
    apply_paragraph_format(selection, size=size, align=align, first_line=first_line)
    selection.TypeText(text)
    selection.TypeParagraph()


def setup_competition_page(doc, word) -> None:
    def cm(value: float) -> float:
        return value * 28.3464567

    section = doc.Sections(1)
    ps = section.PageSetup
    ps.PaperSize = 7
    ps.TopMargin = cm(2.5)
    ps.BottomMargin = cm(2.5)
    ps.LeftMargin = cm(2.5)
    ps.RightMargin = cm(2.5)
    ps.HeaderDistance = cm(1.5)
    ps.FooterDistance = cm(1.5)
    section.Headers(1).Range.Text = ""
    section.Footers(1).Range.Text = ""
    section.Footers(1).PageNumbers.Add(PageNumberAlignment=1, FirstPage=True)


def add_submission_header(selection) -> None:
    add_paragraph(selection, "队伍编号：2026XXXXX", size=10.5, bold=False, align=1, name="宋体")
    add_paragraph(selection, "选题：A题", size=10.5, bold=False, align=1, name="宋体")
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


def prepare_excel_tables(excel, tables: list[list[list[str]]], workbook_path: Path):
    workbook_path.parent.mkdir(parents=True, exist_ok=True)
    if workbook_path.exists():
        workbook_path.unlink()

    workbook = excel.Workbooks.Add()
    while workbook.Worksheets.Count > 1:
        workbook.Worksheets(workbook.Worksheets.Count).Delete()

    ranges = []
    for table_index, rows in enumerate(tables, start=1):
        sheet = workbook.Worksheets(1) if table_index == 1 else workbook.Worksheets.Add(After=workbook.Worksheets(workbook.Worksheets.Count))
        sheet.Name = f"Table_{table_index:02d}"
        row_count = len(rows)
        col_count = max(len(r) for r in rows)

        for r_idx, row in enumerate(rows, start=1):
            for c_idx in range(1, col_count + 1):
                value = row[c_idx - 1] if c_idx <= len(row) else ""
                sheet.Cells(r_idx, c_idx).Value = value

        used = sheet.Range(sheet.Cells(1, 1), sheet.Cells(row_count, col_count))
        used.Font.Name = "等线"
        used.Font.Size = 9
        used.WrapText = True
        used.VerticalAlignment = -4108
        used.Borders.LineStyle = 1
        used.Borders.Weight = 2

        header = sheet.Range(sheet.Cells(1, 1), sheet.Cells(1, col_count))
        header.Font.Bold = True
        header.Font.Color = 16777215
        header.Interior.Color = 8274176
        header.HorizontalAlignment = -4108

        for r_idx in range(2, row_count + 1):
            row_range = sheet.Range(sheet.Cells(r_idx, 1), sheet.Cells(r_idx, col_count))
            row_range.Interior.Color = 15921906 if r_idx % 2 == 0 else 16777215

        sheet.Columns.AutoFit()
        sheet.Rows.AutoFit()
        for c_idx in range(1, col_count + 1):
            column = sheet.Columns(c_idx)
            if column.ColumnWidth > 28:
                column.ColumnWidth = 28
        used = sheet.Range(sheet.Cells(1, 1), sheet.Cells(row_count, col_count))
        used.Rows.AutoFit()
        ranges.append((sheet.Name, f"A1:{excel_col_name(col_count)}{row_count}", row_count, col_count))

    workbook.SaveAs(str(workbook_path.resolve()), FileFormat=51)
    return workbook, ranges


def paste_excel_table(excel, workbook, ranges, table_index: int, selection) -> None:
    sheet_name, address, row_count, col_count = ranges[table_index - 1]
    sheet = workbook.Worksheets(sheet_name)
    rng = sheet.Range(address)
    sheet.Activate()
    rng.Copy()
    selection.TypeParagraph()
    try:
        selection.PasteExcelTable(False, False, False)
    except Exception:
        selection.Paste()
    try:
        excel.CutCopyMode = False
    except Exception:
        pass
    try:
        table = selection.Tables(1)
        table.AutoFitBehavior(2)
        table.Range.Font.NameFarEast = "宋体"
        table.Range.Font.Name = "Times New Roman"
        table.Range.Font.Size = 7 if col_count >= 10 else 8
        table.Range.ParagraphFormat.LineSpacingRule = 0
        table.Range.ParagraphFormat.SpaceBefore = 0
        table.Range.ParagraphFormat.SpaceAfter = 0
    except Exception:
        pass
    selection.TypeParagraph()


def build_word_with_excel_tables() -> tuple[Path, Path | None, Path, int]:
    import win32com.client as win32

    md_path = project_path("paper", "main_corrected_model.md")
    docx_path = project_path("paper", "main_with_excel_tables.docx")
    pdf_path = project_path("paper", "main_with_excel_tables.pdf")
    workbook_path = project_path("paper", "tables", "main_corrected_model_tables.xlsx")

    text = md_path.read_text(encoding="utf-8")
    tables = markdown_table_blocks(text)

    excel = win32.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0

    doc = None
    workbook = None
    try:
        workbook, ranges = prepare_excel_tables(excel, tables, workbook_path)
        doc = word.Documents.Add()
        setup_competition_page(doc, word)
        selection = word.Selection
        figure_no = 1
        table_buf: list[str] = []
        table_index = 0
        add_submission_header(selection)

        for raw in text.splitlines():
            line = raw.rstrip()
            if line.startswith("|") and line.endswith("|"):
                table_buf.append(line)
                continue
            if table_buf:
                table_index += 1
                paste_excel_table(excel, workbook, ranges, table_index, selection)
                table_buf = []
            if not line.strip() or line.startswith("```"):
                continue
            if line.startswith("# "):
                add_paragraph(selection, line[2:].strip(), size=16, bold=False, align=1, name="黑体")
            elif line.startswith("## "):
                heading = line[3:].strip()
                if heading == "摘要":
                    add_paragraph(selection, "摘  要", size=12, bold=False, align=1, name="宋体")
                else:
                    add_paragraph(selection, heading, size=14, bold=False, align=1, name="黑体")
                for key, figs in FIGURE_PLACEMENTS.items():
                    if heading.startswith(key):
                        figure_no = add_figures(selection, figure_no, figs)
                        break
            elif line.startswith("### "):
                add_paragraph(selection, line[4:].strip(), size=12, bold=False, align=0, name="黑体")
            elif line.startswith("- "):
                add_paragraph(selection, "• " + line[2:].strip(), size=12, bold=False, align=0, name="宋体")
            else:
                cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
                cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
                if cleaned.startswith("关键词"):
                    add_paragraph(selection, cleaned, size=12, bold=False, align=0, name="宋体")
                else:
                    add_paragraph(selection, cleaned, size=12, bold=False, align=3, name="宋体", first_line=True)

        if table_buf:
            table_index += 1
            paste_excel_table(excel, workbook, ranges, table_index, selection)

        doc.Range().NoProofing = True
        doc.SaveAs2(str(docx_path.resolve()), FileFormat=16)
        exported_pdf = None
        try:
            doc.ExportAsFixedFormat(str(pdf_path.resolve()), ExportFormat=17)
            exported_pdf = pdf_path
        except Exception:
            exported_pdf = None
        return docx_path, exported_pdf, workbook_path, len(tables)
    finally:
        try:
            if doc is not None:
                doc.Close(False)
        except Exception:
            pass
        try:
            if workbook is not None:
                workbook.Close(False)
        except Exception:
            pass
        try:
            word.NormalTemplate.Saved = True
            word.Quit()
        except Exception:
            pass
        try:
            excel.CutCopyMode = False
            excel.Quit()
        except Exception:
            pass


def main() -> None:
    logger = setup_logging("excel_tables_word", project_path("outputs/logs/38_build_excel_tables_word.log"))
    docx_path, pdf_path, workbook_path, table_count = build_word_with_excel_tables()
    report = [
        "# Excel 表格重制与 Word 插入报告",
        "",
        f"- 表格数量：{table_count}",
        f"- Excel 工作簿：`{workbook_path.relative_to(project_path())}`",
        f"- Word 输出：`{docx_path.relative_to(project_path())}`",
        f"- PDF 输出：`{pdf_path.relative_to(project_path()) if pdf_path else '未生成，Word COM 导出失败'}`",
        "- 格式依据：论文模板要求题目黑体三号居中，摘要居中，一级标题四号黑体居中，二级/三级标题小四黑体左对齐，正文小四宋体，1.25 倍行距；摘要页作为第一页，不生成目录；参考文献后保留 AI 工具使用说明。",
        "",
        "## 说明",
        "",
        "本文档从 `paper/main_corrected_model.md` 抽取所有 Markdown 表格，逐表写入 Excel 工作簿并统一设置表头底色、边框、自动列宽和自动换行；Word 装配时从 Excel 表格区域复制并通过 `PasteExcelTable` 插入，保证表格版式比直接 Markdown 转 Word 更稳定。",
        "",
        "如需二次微调表格内容，请优先编辑 Excel 工作簿后重新运行本脚本。",
    ]
    write_markdown(project_path("reports", "EXCEL_TABLE_ASSEMBLY.md"), "\n".join(report))
    logger.info("excel tables workbook generated: %s", workbook_path)
    logger.info("excel-table word report generated: %s", docx_path)
    if pdf_path:
        logger.info("excel-table pdf generated: %s", pdf_path)


if __name__ == "__main__":
    main()
