# ![Vibe-dft · 计算材料研究智能体技能集](docs/images/vibe-dft-cover.png)

[功能介绍](#功能介绍) · [核心设计原则](#核心设计原则) · [使用框架](#使用框架) · [技能目录](#技能目录)

## 功能介绍

Vibe-dft 是一套面向计算材料研究的智能体技能。你可以从一个科学问题出发，设计对照计算、在集群上执行任务，再把结果整理成可追溯的报告。已有计算结果或论文草稿时，也可以直接从证据核查、制图或写作开始。

**新项目从 [calc-setup](plugins/calc-project/skills/calc-setup/SKILL.md) 开始。** 这个用户级技能可以初始化计算项目，也可以单独搭建文献与写作项目。它会先列出要创建的项目文件、要引入的知识库资料和要安装的技能版本，等你确认后再执行。已有项目也可以用它补充资料、配置集群或切换版本。

| 我想做什么 | 从哪里开始 |
| --- | --- |
| 初始化项目、配置计算环境或切换技能版本 | [项目配置与安装](#初始化与选择入口) |
| 把物理假设转成可验证的计算方案，检查输入、跟踪作业、汇总结果 | [科研计算](#calc-project) |
| 检索文献、核验引用、修改论文或制作投稿图件 | [文献与写作](#paper-project) |
| 将当前会话中的研究进展整理成 Obsidian 日志 | [项目日志](#osm-project) |
| 设计、实现、测试和审查科研软件 | [软件工程](#dev-engineering) |
| 制作可编辑的演示文稿、评价学术工作 | [试验性技能](#skill-incubator) |

**3.0 发行版**随项目提供 [AO Lite](plugins/calc-project/skills/calc-ao/references/ao-lite.md) 和写作子代理[小安（Anderson）](plugins/paper-project/README.md#anderson小安)。AO Lite 在本机展示科研记录和本体关系。小安可以独立审稿，也可以由 `prl-writing`（简称 `pw`）委派。2.2.2 发行包仍使用在线 AO。

## 核心设计原则

- **本地科研文档是唯一事实来源。** `RQ.md` 记录科学问题和已接受的决策，Spec 文档记录计算设计、执行尝试和采信结果。`tracker.json` 和 AO Lite 图谱都可以从本地记录重建。发现差异时，先核对本地文档，再按需更新派生数据。
- **分别记录问题、设计和执行。** 一个问题可以用多套方案检验。同一任务重算时，保留每次尝试的输入、输出和日志。每次验证与评审固定当时的输入快照，符合条件的当前 Run 可原地纠正。作业结束后，还要根据预先约定的判据判断证据能否回答问题。
- **研究者决定科学取舍。** 讨论方案不会启动计算。研究者选定目标和资源范围后，智能体可在授权内推进任务。若需改变研究目标或验收标准，回到设计环节讨论。
- **结论可以追溯到证据。** 计算报告说明采用了哪些结果、哪些仍有疑问。论文写作据此组织论证，文献和写作范例各自标明用途。
- **项目独立保存工具与知识。** 每个项目保留自己的技能副本和研究资料。共用术语写在项目根目录的 `CONTEXT.md`，单个问题的专用术语写在 `RQ-CONTEXT.md`。切换工具版本时保留项目积累。

## 使用框架

### 初始化与选择入口

首次安装从 [Vibe-dft 3.0](https://github.com/donkeyEEE/vibe-dft/releases/tag/v3.0) 下载发行包，按 SHA256SUMS 校验。标准安装使用发行包中的 `calc-setup`，独立入口 ZIP 供另一种安装方式使用。安装用户级 `calc-setup` 后，在目标项目根目录启动 Codex，按需发送以下请求。

- `$calc-setup 初始化当前计算项目，和我确认研究目录、知识库和集群配置。`
- `$ask-lyz 我有一批已完成的计算，想整理成阶段报告，应该从哪个技能开始？`

标准安装将项目技能放在 `.agents/skills/vibe-dft/`。可查看其中的 `versions.json` 核对版本。升级用户级入口后，已有项目仍沿用自己的副本。

### 从科学问题到报告

以“应变是否改变材料的磁易轴”为例。下面每一行都可以单独发送给智能体。

| 阶段 | 示例请求 | 留下的记录 |
| --- | --- | --- |
| 提出问题 | `$calc-rq 研究双轴应变是否引起磁易轴翻转，先和我确定参考结构和判断依据。` | **RQ** 记录科学问题和判据。 |
| 设计方案 | `$calc-to-spec 用协作模式设计不同应变下的磁化方向对照计算，等我确认后再发布。` | **Spec** 约定应变点、控制条件和验收标准，**Task** 定义计算步骤及依赖。 |
| 执行计算 | `$calc-execute 在约定的资源范围内推进刚发布的 Spec，检查各应变点的收敛情况。` | 每次具体尝试形成一个 **Run**，保存输入、输出和日志。 |
| 查看进度 | `$show-cot 列出尚未完成的任务，标明最近一次尝试及其目录。` | 从已有记录生成只读总览。 |
| 回答问题 | `$calc-report 比较各应变点不同磁化方向的能量，说明哪些结果支持易轴翻转，哪些还不能下结论。` | **Report** 汇总一份或多份 Spec 的证据，回答原始 RQ。 |

例如，某个应变点的计算没有收敛，可以在同一 Task 下保留失败记录并发起新的 Run。若两种磁化方向的能量差小于数值误差，即使所有作业都已结束，报告中也应说明该点的易轴仍无法判定。

设计时每次选择自动或协作模式。自动模式允许智能体依据已有证据发布方案，协作模式需要先确认具体方案。执行计算需单独委托，修改或重开已结束的 Spec 需逐项授权。

### 浏览图谱

发送 `$calc-ao 启动 AO Lite，把本地链接发给我。` 打开返回的链接，在**实例视图**中从 RQ 逐层展开到每一次 Run。拖动节点可以调整布局，双击节点可以查看详情和来源。

![AO Lite 实例视图，磁易轴研究问题下的两份计算方案、三个应变点的任务与运行记录，以及阶段报告](docs/images/ao-lite-instances.png)

上图使用示例数据。沿实线可以看到，第一份方案下的三个应变点中，压缩和无应变计算已完成，拉伸计算刚提交。左侧的橙色虚线表示阶段报告引用了第一份方案。

<details>
<summary>查看本体视图，了解五类科研记录之间的关系</summary>

![AO Lite 本体视图，展示 RQ、Spec、Task、Run 的归属关系及 Report 对 RQ 和 Spec 的引用](docs/images/ao-lite-schema.png)

本体视图展示完整定义。每张卡片右下角的数字表示示例项目中该类记录的数量。

</details>

**集中管理多个来源**　在保存集中库的项目中发送 `$calc-ao 将 /path/to/project2 登记为项目二，并首次导入其科研记录。` 项目列表保存在当前项目的 `AGENTS.md`。仅登记不会导入数据，后续由智能体按要求同步指定文档，浏览时不会自动更新。

### 把结果写成论文

发送 `$paper-project:prl-writing 根据这份报告起草结果段，保留数值误差和证据出处，再请小安审读论证。`

<details>
<summary>Antigravity CLI 的 2.2.2 安装说明</summary>

从 2.2.2 发行包运行安装脚本，Codex 和 AGY 共用技能文件。标准安装将 54 个项目技能登记到项目 `.agents/skills.json`，另将用户级 `calc-setup` 登记到 `~/.gemini/config/skills.json`。独立入口 ZIP 将全部 55 个技能登记到项目清单。两个包需配套使用。安装后在项目根目录新开 AGY 会话，运行 `/skills` 核对。AO 等 MCP 服务需要另行配置。

</details>

## 技能目录

点击技能名称可查看具体用法。标有「显式」的技能需要用户点名调用。各技能的上游项目、方法参考和本地演变见[技能参考来源](docs/skill-sources.md)。

### calc-project

| Skill | 用途 |
| --- | --- |
| [ask-lyz](plugins/calc-project/skills/ask-lyz/SKILL.md) · 显式 | 介绍 Vibe-dft 插件组织、Calc Project 设计理念和技能选择。 |
| [calc-ao](plugins/calc-project/skills/calc-ao/SKILL.md) | 使用 AO Lite 浏览本地科研图谱，按路径同步和重建。原有科研 AO 支持跨项目查询计算证据，按结构 ID 导出 POSCAR，按授权维护 AO 术语库。 |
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
| [show-cot](plugins/calc-project/skills/show-cot/SKILL.md) · 显式 | 查看计算归属树（COT），按需生成 HTML 进展报告。 |

### paper-project

| Skill | 用途 |
| --- | --- |
| [h2ppt](plugins/paper-project/skills/h2ppt/SKILL.md) | 预览并确认 HTML 演示页面后生成可编辑的 PPTX。 |
| [get-zotero](plugins/paper-project/skills/get-zotero/SKILL.md) | 读取 Zotero 题录及全部文献附件，按用户授权维护元数据、分类、笔记和附件等。 |
| [nature-academic-search](plugins/paper-project/skills/nature-academic-search/SKILL.md) | 多源检索、引文核验、严格他引审计，并按需从 Web 或指定 Zotero 分类整理文献证据。 |
| [liteparse](plugins/paper-project/skills/liteparse/SKILL.md) | 提取 PDF、Office 文档和图片的文字与版面坐标，支持 OCR 和页面渲染。 |
| [citation-validator](plugins/paper-project/skills/citation-validator/SKILL.md) | 检查 Word 稿件中的引用是否支持对应论断，并结合 Zotero 文献评估支持程度。 |
| [prl-writing](plugins/paper-project/skills/prl-writing/SKILL.md) | 撰写或重构以证据为基础的 Physical Review 论文引言。支持物理论文逐段润色、翻译、调用小安和查询素材，简称 pw。 |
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
| [cangjie-skill](plugins/skill-incubator/skills/cangjie-skill/SKILL.md) · 显式 | Cangjie 资源蒸馏工作流正在重新设计期间的显式入口。 |
| [ppt-master](plugins/skill-incubator/skills/ppt-master/SKILL.md) | 创建、填充、重建或增强可编辑的 PPTX 演示文稿。 |
| [scholar-evaluation](plugins/skill-incubator/skills/scholar-evaluation/SKILL.md) | 用 ScholarEval 框架评价学术工作的问题、方法、分析和写作，并给出可执行的反馈。 |

### dev-engineering

[工程技能使用说明](plugins/dev-engineering/skills/README.md)列出了各技能的适用场景。显式调用时使用完整名称，例如 `$dev-engineering:wayfinder`。

| 工作场景 | 可自动匹配 | 仅限显式调用 |
| --- | --- | --- |
| 了解工具与配置仓库 | — | [ask-matt](plugins/dev-engineering/skills/ask-matt/SKILL.md)、[setup-matt-pocock-skills](plugins/dev-engineering/skills/setup-matt-pocock-skills/SKILL.md)、[wizard](plugins/dev-engineering/skills/wizard/SKILL.md) |
| 调研与澄清需求 | [research](plugins/dev-engineering/skills/research/SKILL.md)、[grilling](plugins/dev-engineering/skills/grilling/SKILL.md) | [grill-me](plugins/dev-engineering/skills/grill-me/SKILL.md)、[grill-with-docs](plugins/dev-engineering/skills/grill-with-docs/SKILL.md)、[to-questionnaire](plugins/dev-engineering/skills/to-questionnaire/SKILL.md) |
| 规划与拆分任务 | — | [wayfinder](plugins/dev-engineering/skills/wayfinder/SKILL.md)、[to-spec](plugins/dev-engineering/skills/to-spec/SKILL.md)、[to-tickets](plugins/dev-engineering/skills/to-tickets/SKILL.md)、[triage](plugins/dev-engineering/skills/triage/SKILL.md) |
| 原型与架构设计 | [prototype](plugins/dev-engineering/skills/prototype/SKILL.md)、[codebase-design](plugins/dev-engineering/skills/codebase-design/SKILL.md) | [domain-modeling](plugins/dev-engineering/skills/domain-modeling/SKILL.md)、[improve-codebase-architecture](plugins/dev-engineering/skills/improve-codebase-architecture/SKILL.md) |
| 实现与验证 | [tdd](plugins/dev-engineering/skills/tdd/SKILL.md)、[diagnosing-bugs](plugins/dev-engineering/skills/diagnosing-bugs/SKILL.md) | [implement](plugins/dev-engineering/skills/implement/SKILL.md)、[implement-spec](plugins/dev-engineering/skills/implement-spec/SKILL.md) |
| 审查与交付 | [code-review](plugins/dev-engineering/skills/code-review/SKILL.md)、[writing-for-agents](plugins/dev-engineering/skills/writing-for-agents/SKILL.md) | [pr](plugins/dev-engineering/skills/pr/SKILL.md)、[handoff](plugins/dev-engineering/skills/handoff/SKILL.md) |
| 学习与复盘 | — | [teach](plugins/dev-engineering/skills/teach/SKILL.md)、[wait-what](plugins/dev-engineering/skills/wait-what/SKILL.md)、[retro](plugins/dev-engineering/skills/retro/SKILL.md) |
