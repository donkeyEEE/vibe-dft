# vibe-dft-auto

vibe-dft 是一套面向计算材料研究的智能体技能。你可以用它把研究问题拆成计算任务，跟踪集群作业，再根据原始结果撰写报告。也可以单独使用其中的技能核查论文引用、制作图件、整理项目日志或审查代码。

## 按任务选择技能

| 工作方向 | 常见任务 |
| --- | --- |
| [科研计算](#calc-project) | 设计计算方案、评审输入、跟踪作业、分析结果 |
| [文献与写作](#paper-project) | 检索文献、核查引用、撰写论文、制作科学图件 |
| [项目日志](#osm-project) | 将会话中的项目进展整理为 Obsidian 日志 |
| [润色与演示](#skill-incubator) | 润色论文、制作演示文稿、评价学术工作 |
| [软件工程](plugins/dev-engineering/skills/README.md) | 调研技术方案、设计与实现功能、调试、测试、审查代码 |

## 计算项目示例

以研究应变对材料带隙的影响为例，可以分步提出以下请求。

1. **明确问题**　用 `calc-rq` 梳理要研究的应变范围、参考结构和判断带隙变化的标准。
2. **设计计算**　用 `calc-to-spec` 以协作模式设计对照计算，列出需要保持一致的参数，等我确认方案后再发布。
3. **执行任务**　用 `calc-execute` 在约定的资源范围内执行已发布的方案，跟踪作业并检查收敛情况。
4. **汇报结果**　用 `calc-report` 汇总各应变点的带隙，标明数据来源，并列出尚未收敛的计算。

### 计算记录与授权

每个研究问题（RQ）可以对应多份计算规范（Spec）。每份 Spec 定义计算任务（Task）、依赖关系和验收标准。每次执行尝试（Run）都有独立目录，保存输入、输出和日志。每次验证与评审固定当时的输入快照，符合条件的当前 Run 可原地纠正。用 `show-cot` 可以查看各层进度，从结论追溯到具体计算。

设计方案时可选自动或协作模式。自动模式允许智能体依据现有证据发布方案，协作模式下须先由用户确认具体方案。执行计算需要单独委托。修改或重开已结束的 Spec 需要逐项授权。

## 科研数据的核心设计原则

**本地科研项目是唯一事实来源（SSOT）。** Auto Ontology（AO）业务数据库中的科研项目记录是本地数据的结构化物化视图（Materialized View），AO 本体是建立在该视图之上的语义层（Semantic Layer）。

科研记录的变更先写入本地项目，再单向同步到 AO。两者不一致时，以本地权威记录为准，据此刷新或重建 AO 中的项目记录。

## 技能目录

点击技能名称可查看具体用法。各技能的上游项目、方法参考和本地演变见[技能参考来源](docs/skill-sources.md)。

### calc-project

| Skill | 用途 |
| --- | --- |
| [ask-lyz](plugins/calc-project/skills/ask-lyz/SKILL.md) | 显式辅助入口，解释插件术语、核心流程和 Tracker 等用法，推荐工作接口或查询进度。 |
| [calc-ao](plugins/calc-project/skills/calc-ao/SKILL.md) | 核对、同步或重建科研 AO 项目记录，跨项目查询计算证据，按结构 ID 导出 POSCAR，按授权维护 AO 术语库。 |
| [calc-rsi](plugins/calc-project/skills/calc-rsi/SKILL.md) | 依据来源整理项目知识与写作素材，刷新索引并保存本地修订。 |
| [calc-setup](plugins/calc-project/skills/calc-setup/SKILL.md) | 初始化或维护项目结构、RQ 配置、数据边界和集群配置。 |
| [calc-rq](plugins/calc-project/skills/calc-rq/SKILL.md) | 建立和推进研究问题（RQ），记录已接受决策。 |
| [domain-research](plugins/calc-project/skills/domain-research/SKILL.md) | 在研究讨论、设计、结果解释和汇报中分析物理因果链与计算取舍，对齐术语、维护 `RQ-CONTEXT.md` 并改善表达。 |
| [calc-to-spec](plugins/calc-project/skills/calc-to-spec/SKILL.md) | 在本次自动或协作模式下渐进发布完整的单份 Spec，或安全替换当前设计。 |
| [calc-execute](plugins/calc-project/skills/calc-execute/SKILL.md) | 推进已就绪或活动中的 Spec，处理 Run 的准备、评审、提交、跟踪与验收。 |
| [calc-ssh](plugins/calc-project/skills/calc-ssh/SKILL.md) | 检查计算集群上的文件，并预览、上传、下载和恢复文件同步。 |
| [calc-issue](plugins/calc-project/skills/calc-issue/SKILL.md) | 记录执行中值得独立探究的问题，跨 RQ、Spec、Task 关联证据，按编号推进调研。 |
| [calc-report](plugins/calc-project/skills/calc-report/SKILL.md) | 根据 RQ、Spec、Run 与已有结果生成可追溯的阶段或结果汇报。 |
| [calc-review](plugins/calc-project/skills/calc-review/SKILL.md) | 在提交前只读检查已准备好的 Run。 |
| [show-cot](plugins/calc-project/skills/show-cot/SKILL.md) | 查看计算归属树（COT），按需生成 HTML 进展报告。 |

### paper-project

| Skill | 用途 |
| --- | --- |
| [h2ppt](plugins/paper-project/skills/h2ppt/SKILL.md) | 预览并确认 HTML 演示页面后生成可编辑的 PPTX。 |
| [get-zotero](plugins/paper-project/skills/get-zotero/SKILL.md) | 读取 Zotero 题录及全部文献附件，按用户授权维护元数据、分类、笔记和附件等。 |
| [nature-academic-search](plugins/paper-project/skills/nature-academic-search/SKILL.md) | 多源检索、引文核验、严格他引审计，并按需从 Web 或指定 Zotero 分类整理文献证据。 |
| [liteparse](plugins/paper-project/skills/liteparse/SKILL.md) | 提取 PDF、Office 文档和图片的文字与版面坐标，支持 OCR 和页面渲染。 |
| [citation-validator](plugins/paper-project/skills/citation-validator/SKILL.md) | 检查 Word 稿件中的引用是否支持对应论断，并结合 Zotero 文献评估支持程度。 |
| [pr-intro](plugins/paper-project/skills/pr-intro/SKILL.md) | 撰写或重构以证据为基础的 Physical Review 论文引言。 |
| [big-paper-helper](plugins/paper-project/skills/big-paper-helper/SKILL.md) | 规划、撰写、整合或审查计算材料领域的中文学位论文。 |
| [prl-figure](plugins/paper-project/skills/prl-figure/SKILL.md) | 制作、审查和导出面向投稿的科学图件，组织多面板证据与验证结果。 |
| [yuanzhuo-skill](plugins/paper-project/skills/yuanzhuo-skill/SKILL.md) | 组织人物视角的独立分析、交叉提问与主持式圆桌讨论。 |

### osm-project

| Skill | 用途 |
| --- | --- |
| [log2ob](plugins/osm-project/skills/log2ob/SKILL.md) | 用户明确要求记录当前会话时，将项目进展整理为 Obsidian 日志。 |

### skill-incubator

| Skill | 用途 |
| --- | --- |
| [cangjie-skill](plugins/skill-incubator/skills/cangjie-skill/SKILL.md) | Cangjie 资源蒸馏工作流正在重新设计期间的显式入口。 |
| [paper2ppt](plugins/skill-incubator/skills/paper2ppt/SKILL.md) | 将论文、预印本、文章或阅读笔记整理为以证据为主线的中文演示文稿。 |
| [ppt-master](plugins/skill-incubator/skills/ppt-master/SKILL.md) | 创建、填充、重建或增强可编辑的 PPTX 演示文稿。 |
| [prl-polishing](plugins/skill-incubator/skills/prl-polishing/SKILL.md) | 按 PRL 风格润色、重构或翻译科学文本，保留证据边界，不补充未经给出的内容。 |
| [scholar-evaluation](plugins/skill-incubator/skills/scholar-evaluation/SKILL.md) | 用 ScholarEval 框架评价学术工作的问题、方法、分析和写作，并给出可执行的反馈。 |
