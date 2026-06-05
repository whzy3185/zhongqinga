# 文献综述与新近研究依据

## LLM-as-a-Judge 与自动评价

G-Eval 使用 GPT-4 和链式思维评估自然语言生成结果，说明大模型可作为评审辅助，但需要评分准则和一致性约束。本文借鉴其分维度评分思想，但默认不依赖外部 API。 参考：[1][2]

## 自动作文评分 AES

近年 AES 综述显示，深度学习和大语言模型能提升文本评分能力，但可解释性、跨题迁移和评分公平性仍是核心风险。本文采用规则特征和弱监督模型，避免黑箱评分单独决定结果。 参考：[3][4][7]

## AI 生成文本检测

AI 文本检测研究普遍指出检测器存在误报、跨模型泛化不足和对改写敏感等问题。因此本文 AIRisk 只作为风险提示，不作为违规判定。 参考：[5][6]

## 数学建模论文评审规范

中青杯参赛细则对摘要、页数、参考文献、AI 工具声明和支撑材料提出明确要求。本文将这些要求编码进表达规范与诚信风险指标。 参考：[8]

## 参考文献
[1] Liu Y, Iter D, Xu Y, et al. G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment. EMNLP, 2023. https://arxiv.org/abs/2303.16634
[2] Gu J, Jiang X, Shi Z, et al. A Survey on LLM-as-a-Judge. arXiv, 2024. https://arxiv.org/abs/2411.15594
[3] Ke Z, Ng V. A survey on deep learning-based automated essay scoring and feedback generation. Artificial Intelligence Review, 2024. https://link.springer.com/article/10.1007/s10462-024-11017-5
[4] Zhang H, et al. A survey of automated essay scoring: Challenges, advances, and future. Neurocomputing, 2025. https://www.sciencedirect.com/science/article/pii/S0925231225015887
[5] Crothers E, Japkowicz N, Viktor H. Machine-generated text: A comprehensive survey of threat models and detection methods. IEEE Access, 2023. https://doi.org/10.1109/ACCESS.2023.3294090
[6] Weber-Wulff D, Anohina-Naumeca A, Bjelobaba S, et al. Testing of detection tools for AI-generated text. International Journal for Educational Integrity, 2023. https://edintegrity.biomedcentral.com/articles/10.1007/s40979-023-00146-z
[7] Mizumoto A, Eguchi M. Large language models and automated essay scoring of English language learner writing: Insights into validity and reliability. Computers and Education: Artificial Intelligence, 2024. https://www.sciencedirect.com/science/article/pii/S2666920X24000353
[8] 中青杯全国大学生数学建模竞赛组委会. 2026年第八届中青杯全国大学生数学建模竞赛参赛细则, 2026.
[9] OpenAI. Codex, GPT-5-based coding agent, OpenAI, used on 2026-06-04 to 2026-06-05.