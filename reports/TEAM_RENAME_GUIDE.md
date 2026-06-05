# 队伍编号重命名指南

竞赛细则要求论文命名格式为：题号+队伍编号，例如 `A202600001.pdf`。支撑材料通常命名为 `A202600001材料.zip`。

## 使用方法

```powershell
cd D:\zhongqingA\A_paper_eval_system
python scripts\14_rename_submission.py A202600001
```

运行后会在 `submission/final_named/` 生成：

- `A202600001.pdf`
- `A202600001.docx`
- `A202600001材料.zip`
- `A202600001AI工具使用详情说明.md`

请把 `A202600001` 替换为真实队伍编号。脚本只复制文件，不会删除原始提交包。
