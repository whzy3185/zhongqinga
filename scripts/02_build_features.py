from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_eval.feature_extractor import extract_features
from paper_eval.report_writer import write_markdown, md_table
from paper_eval.utils import project_path, read_json, setup_logging


def main() -> None:
    logger = setup_logging("features", project_path("outputs/logs/02_build_features.log"))
    rows = []
    for path in sorted(project_path("data/extracted").glob("*.json")):
        data = read_json(path)
        if data.get("attachment") not in {"attachment1", "attachment2", "attachment3"}:
            continue
        rows.append(extract_features(data))
    df = pd.DataFrame(rows).sort_values(["attachment", "paper_id"])
    df.to_csv(project_path("outputs/tables/features.csv"), index=False, encoding="utf-8-sig")
    report = """# 特征设计报告

特征分为结构特征、文本篇幅特征、数学公式特征、图表结果特征、参考文献特征、逻辑连接特征、创新线索和 AI 痕迹线索。核心字段如下：

- `page_count`：PDF 页数。
- `char_count`：抽取后字符数。
- `section_coverage_score`：摘要、关键词、问题分析、假设、符号、模型、求解、结果、灵敏度、评价、参考文献和附录等章节覆盖比例。
- `formula_count_regex`：公式编号和等式线索数量。
- `table_count_regex` / `figure_count_regex`：表格和图形编号线索。
- `reference_count`：正文或参考文献中的 `[n]` 引用线索。
- `logic_connector_density`：逻辑连接词每千字密度。
- `model_keyword_count`：模型、优化、预测、评价等关键词数量。
- `sensitivity_keyword_count`：灵敏度、稳定性、鲁棒性等线索数量。
- `needs_ocr`：文本抽取失败或字符过低的 PDF 标记。

## 特征表预览

""" + md_table(df.head(12), 12)
    write_markdown(project_path("reports/FEATURE_DESIGN.md"), report)
    logger.info("features complete: %d rows", len(df))


if __name__ == "__main__":
    main()
