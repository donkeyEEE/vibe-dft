---
name: prl-writing
description: 物理论文写作（简称 pw）。撰写或重构 Physical Review 引言，分节讨论、压缩、润色或翻译中英文论文和综述，查找写作素材，或按用户要求委派 Anderson（小安）起草和改稿。支持 PRL 论证审读与 LaTeX 版面诊断。
---

# PRL Writing · pw

先判断用户要解决的具体问题，沿用已选稿件、章节、语言和交付范围。已有上下文时直接续上当前改动。pw 是写作语境中的自然语言简称。

## 如何开始

- 只查素材或询问依据时按下文查询，给出可回查的位置和适用条件，停在查询结果。
- “一起改”“给方案”或多段改稿，按 [交互流程](references/writing/interaction-protocol.md) 讨论。用户可以随时指定直接给草稿、批量改或只讨论一句。
- 明确要求小安或子代理时，主智能体先确定本轮范围，再使用可用的 `anderson` 角色。交给小安原文、读者、目标、已核实素材与出处、锁定文本和待解决的问题。默认只返回候选稿及证据缺口。主智能体核对数字、单位、引用、改动范围和原句保留要求，负责对话与写回。受托的写作者只执行本轮任务，不再次委派。环境缺少该角色时说明限制，用户允许代写时由主智能体接手。
- “直接写”按一次性交付处理，明确要写入时执行指定文件操作。是否委派和是否交互分开判断。只解决浮动体、版面或排版时直接用 [LaTeX 排版](references/latex-layout.md)，对照编译前后的渲染页和日志。

## 素材与事实

以原稿、用户更正及可追溯的研究记录建立事实清单（available-facts）。按 [来源边界](references/writing/source-boundaries.md) 区分文献报道、本工作结果和推断。Do not invent results, sources or citations.

从所选项目 AGENTS.md、写作说明和用户指定的素材库定位资料。优先查具体物理量、研究对象、条件及同义词，按标签、题名、摘要和正文核对原文。若有托管工作稿，按 [工作稿协议](static/core/writing-workspace-protocol.md) 使用 `scripts/writing_workspace.py` 的 `search_materials` 和 `load_active_habits`。无托管目录也可直接检索项目指定目录或 `.research/writing-materials/`。未命中时说明缺口，普通改写照常进行。只在得到许可后检索补充文献，指定 Zotero 条目交给 get-zotero，引用支撑核对交给 citation-validator。

## 写作方法

- Physical Review 引言按 [引言论证](references/writing/pr-introduction-logic.md) 组织。完整引言先做段落论证图（argument map），一次性交付时在内部完成。中文综述围绕科学问题组织进展、局限与下一个问题，尊重所在项目体例。
- 润色和翻译读取 [manifest.yaml](manifest.yaml) 的 always_load，以及匹配文体、章节、语言和期刊的片段。按需选读 references.on_demand。无章节的片段跳过章节轴。中文改中文保留中文，不套用中译英规则。先核对中心主张、证据、条件及物理后果，再调整句子。
- 按 [交付约定](static/core/output-format.md) 返回本轮所需内容。文件沿用项目约定或用户指定位置，新建项目成果默认放入 `.research/outputs/`。不依赖项目初始化。
