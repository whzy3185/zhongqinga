# OCR 候选 PDF 处理结果

使用 `rapidocr_onnxruntime` 对图片型 PDF 进行本地 OCR，OCR 文本已回填到 `data/extracted/`，后续特征、评分、论文和提交包均使用 OCR 后文本。

| paper_id   | file_name   |   page_count |   ocr_chars |   ocr_avg_confidence | ocr_text_path                           | json_path                  |
|:-----------|:------------|-------------:|------------:|---------------------:|:----------------------------------------|:---------------------------|
| a2_2-8     | 2-8.pdf     |           43 |       36177 |             0.840704 | outputs\ocr_candidates\texts\a2_2-8.txt | data\extracted\a2_2-8.json |
| a1_25      | 25.pdf      |           36 |       31753 |             0.861798 | outputs\ocr_candidates\texts\a1_25.txt  | data\extracted\a1_25.json  |