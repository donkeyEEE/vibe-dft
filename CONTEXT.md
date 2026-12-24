# vibe-dft 开发上下文

**VD** 是本项目 **vibe-dft** 的简称。

本仓库集中维护五个 Codex 插件。插件发布单元位于 `plugins/`；资源优先与 owning skill 共置，只有多 skill 实际消费的资源进入插件级 `resources/`。

## 插件导航

定位任务所属插件时，读取 [AGENTS.md 的插件导航](AGENTS.md#插件导航)；了解常用 skill 的功能时，读取 [README.md](README.md)。

## Skill 收录与调用

**调用策略（Invocation Policy）**:
Skill 是否允许 Codex 隐式选择的运行时策略；默认允许隐式调用，仅限用户主动调用的入口在 `agents/openai.yaml` 声明 `allow_implicit_invocation: false`。

**项目初始化**：一次配置项目文件、初始知识库和项目技能。用户选定的整套版本同时决定本次使用的 setup、初始资料与技能，完成后用户级 setup 保留在该版本。已有项目默认沿用其整套版本。

## 参考项目术语

**AICC**：
本仓库中对 AI-Computational-Chemist 项目（本地参考目录 `reference/AI-Computational-Chemist/`）的代指。

## 项目本地知识与资产分类

以下术语用于项目知识和资源归属。科学/工具知识及项目可适配计算资产在项目维护；
写作 skill 的通用方法、模板和图件素材与所属 skill 共置。项目 writing-materials 保留
domain-research 的写作指南及项目自行积累的补充材料。

**科学知识**：
科学概念、公式、物理解释、理论与计算方法等帮助理解和开展研究的知识。
综合指南属于科学知识，与科学方法类似，可以结合知识解释、操作步骤和工作约定指导研究，
无须仅因包含多种内容而强行拆分。
_Avoid_: 科学知识与方法（作为分类名称）

**工具知识**：
软件与工具的使用指南、参数说明、操作步骤、排障方法及实践经验。
_Avoid_: 软件使用指南、排障与实践经验（作为独立分类名称）

**写作方法和素材**：
科学写作的论证与组织方法，以及供参考、改写或复用的范例和素材，包括论文、研究笔记、
审稿回复等写作场景。实际研究产出的笔记、论文和回复信仍作为各自的研究成果保存。
_Avoid_: 写作方法与范例（作为分类名称）

**模板和脚本**：
项目工作中使用、可由人和 AI 按需共同修改的模板与脚本，包括执行模板、PBS 作业模板、
软件启动模板及计算辅助脚本。后续任务使用适用的项目版本，已执行 Run 的输入保留原记录。
skill 自带工具及其调用契约仍由插件维护。
_Avoid_: 执行模板和脚本（作为分类名称）

**候选包（Candidate Change Package）**：
一次拟共同收录的项目知识修改；选择知识 A/B 测试时，它也是测试单元。候选包可包含多处编辑和一系列预期行为变化；
新建、纠错、合并、删除知识，以及修改项目知识库中的维护指南，都按此定义处理。
能够独立收录的修改分别形成候选包。正式 skill 文件的修改不属于这里的项目知识候选包。

**知识 A/B 测试（Knowledge A/B Test）**：
让 A、B 分别使用完整的项目知识快照完成同一批 AB测试案例，比较候选包带来的行为差异。
A 使用候选包应用前的快照，B 使用应用后的快照；两份快照只因该候选包而不同。
具体任务、隔离、评审和收录规则见本地知识 A/B 设计地图 `.scratch/knowledge-ab-simulation/map.md`。
及[实施 Spec](docs/specs/knowledge-ab-evaluation.md)。

**AB测试案例（A/B Test Case）**：
交给 A、B 在相同条件下完成的一项测试任务；案例的具体内容和交付物随候选包及任务类型确定。

知识候选包须有来源支持。形成候选后询问用户是否需要知识 A/B 测试；用户选择测试时，
通过无新材料计算的评测才可收录，评测记录保存在项目 `.research/knowledge-evaluations/`，
并与通过后的知识修改分别形成本地 Git 提交。用户选择不测试时，完成来源、内容和必要的行为检查后直接提交知识修改。
不要求项目自行复现或额外运行材料计算。
按实际情况保留来源及其支持的认识；项目实践和进一步推断与来源结论区分表达。
后续使用反馈用于持续改善知识，也可成为候选包来源。
该要求不改变 RQ、Spec 和 Run 各自的科学验收标准。

用户后续明确调整：写作素材已迁回所属 skill，唯独 domain-research 的 `research-writing.md` 仍由项目初始库分发；项目自行积累的补充材料继续保存在 `.research/writing-materials/`。计算 knowledge 的归属保持。PPT 专用素材仍留所属 skill，yuanzhuo-skill 与 Cangjie 均保持不变。

完整机制、全技能迁移批次、回退和验收要求见 [项目知识库设计](docs/design/project-knowledge.md)，
决策沿革见 [ADR-0023](docs/adr/0023-maintain-reusable-knowledge-in-projects.md)。
开发任务、测试与完成判据见 [开发测试 Spec](docs/specs/project-knowledge-development.md)；当前状态为 active，初始资料库已建立，calc-setup 的研究结构、资料补充与索引接口及 calc-rsi 的整理/本地修订已实现；四插件消费者已改接项目资料；D09 已按用户缩减范围完成集成检查与验收收口；D08 无脚本迁移流程尚待实际验证，整体仍 active。

## 计算项目文档组织（目标设计）

项目根保留 `AGENTS.md`、`CONTEXT.md` 和 `ARCHITECTURE.md`。
`ARCHITECTURE.md` 记录包括 `.research/` 各目录在内的目录职责、数据边界和配置入口。
研究文档集中到 `.research/`：

- `RQS/`：直接存放项目内统一编号的 `RQ-001-<slug>/` 等目录；每个 RQ 保留
  `RQ.md`、按需创建的 `RQ-CONTEXT.md`、Specs 和派生进度记录。
- `ISSUES/`：项目内统一编号的待探究问题记录。
- `knowledge/`：平铺科学知识、工具知识、案例、模板和脚本，以元数据表达分类与关联。
- `writing-materials/`：domain-research 写作指南及项目自行积累的补充材料；其他写作 skill 的通用方法、模板和图件素材留所属 skill。
- `notes/`：自由记录的临时计算笔记，不要求固定模板、编号或状态。
- `outputs/`：实际研究成果，包括文献笔记、结果分析、图表、阶段汇总、论文和回复信。

集群环境配置按需创建于 `.research/software-profiles.md`，由根 `ARCHITECTURE.md` 指向。
`.research/README.md` 是研究文档总导航及使用协议，通过链接引用 `ARCHITECTURE.md` 中的目录职责，
规定资料查找、阅读、引用和修订约定，
由根 `AGENTS.md` 指向；`knowledge/README.md` 只负责知识资料导航。
临时笔记中的可复用认识按需提炼到 `knowledge/`，正式分析或汇报整理到 `outputs/`，
值得独立探究的问题进入 `ISSUES/`，各记录通过链接关联。

数据根名称采用 `原始数据/`，其内部计算目录组织方式保持不变。
四插件已按上述组织改接；D09 集成检查已收口；旧项目显式迁移新流程尚待实际验证。

## 讨论与论述术语

**讨论失焦**：
回应没有把握当前讨论的目标和主次，引入虽有关联、却非当前重点的因素，并以看似严密、全面的论述赋予它们过高权重，导致核心问题被冲淡，结论变得含混。
这些补充可能正确，也可能影响当前判断；问题在于其篇幅或权重与当前讨论目标不相称。典型表现包括擅自扩大待判断命题、增加评价标准，以及用机制未明冲淡已获支持的效果。

例如，用户依据一组匹配计算判断“降低 K 点密度帮助了收敛”，回应却着重讨论“不能保证对所有材料有效”，将局部结果的判断转移到了普遍适用性。

**讨论过焦**：
回应过度拘泥于当前命题或显式要求，忽略对当前判断、决策或讨论推进有重要影响的关联因素，或压缩有价值的联想与探索空间，导致论述表面集中，实际遗漏关键问题，并削弱发散讨论的能力。

例如，用户说“2×2×1 已经收敛，正式计算就用它”，回应直接同意，却遗漏正式采用前需要确认目标物理量的 K 点精度。

讨论失焦与讨论过焦需要平衡：依据讨论目标和阶段分配关注与篇幅，既保留核心问题的主次，也容纳能改善判断、支持决策或打开有价值方向的扩展。

**无效前提**：
在知识提炼或修订时，将缺乏实际约束依据的条件写成知识成立或适用的必要前提，
使原本可能迁移到其他情境的认识受到不必要的限制。
来源案例的模型、参数或环境说明知识在哪里得到验证，不自动构成适用边界；
只有影响作用机制、结果含义或实际使用的条件，才应作为适用限制。
知识的概括程度依据机制、证据及反例判断，同时区分已验证范围与合理预期的可迁移范围。
例如，某项 VASP 排障做法在一次模型与参数配置下成功，不应仅凭该来源情境就限定其只在该配置下有效。

**逻辑洁癖**：
为使论述在所有潜在反驳下都站得住，过度补齐前提、排除例外和限定措辞，超出了当前讨论所需的严谨程度。它容易把“还存在可追问之处”当成“尚不能明确判断”，把“可能有影响”的次要因素赋予接近主要证据的权重。
逻辑洁癖是讨论失焦的一种来源：追求论证的无懈可击，超过了对问题主次和实际分量的判断。依据因素的实际影响分配关注；影响可忽略时略过，影响有限时简短交代，已说明的因素在出现新证据或讨论目标改变时再展开。

## Calc Project 计算插件术语

`plugins/calc-project` 是可安装计算工作流插件。项目可适配模板脚本由 `calc-setup` 单一初始库分发，初始化后由 Calc 消费者读取项目知识版本；确定性工具及其接口仍由 `calc-execute` 等 owning skill 维护。

**项目上下文（Project Context）**：
项目根目录 `CONTEXT.md` 中的项目级领域词汇与共用概念，由 `dev-engineering:domain-modeling` 维护。
_Avoid_: 项目独立术语文件，RQ 上下文

**RQ 上下文（RQ Context）**：
RQ 目录下 `RQ-CONTEXT.md` 中服务于该研究问题的术语、含义及适用范围，由 `calc-project:domain-research` 维护。`RQ.md` 不再维护上下文；问题、决策和验收要求仍属于原有科学记录。
RQ 上下文收录本研究已确认的关键术语；项目与插件已有定义按需读取，不复制到 RQ 术语清单。
_Avoid_: RQ.md 的 Context 章节，项目上下文

**RQ配置**:
每个 RQ 用于存放 `RQ.md` 与已发布 Spec 的配置化存储约定；RQ 属于一条计算研究主线，目标设计中本地 Markdown adapter 对应 `<project-root>/.research/RQS/<rq-id>-<slug>/`，RQ 在项目内统一编号；旧研究主线下的 `01-rqs/` 仅由显式迁移流程处理。RQ配置不是独立状态文档。
_Avoid_: Tracker 数据库，进度缓存，session registry

**Spec 设计模式（Spec Design Mode）**:
本次 Spec 新建或替换使用的 `automatic | collaborative` 交互选择，不写入项目记录。
自动模式按证据自主发布，协作模式先访谈并在具体方案获批后发布。
模式不改变既有 Spec、Run。
_Avoid_: RQ 属性，Spec 状态，执行授权

**低频假设**:
当前研究路径缺少触发迹象、通常无需处理，却被预先写入 RQ 或 Spec 的例外情境。
它可能改变后续判断，但尚不足以成为当前设计的条件或停止规则；已知的科学有效性条件和高代价风险不属于此类。

**计算剪枝思维**:
围绕研究问题，依据物理判断和必要的验证，削减不影响核心结论的模型细节、参数探索与精度投入，将计算资源集中于关键的不确定性。取舍原则与适用边界见[计算剪枝与物理因果链思维](docs/research-thinking.md#计算剪枝)。

**物理因果链思维**:
从相关自由度、相互作用与外部条件出发，追踪系统状态如何形成和转变，并解释这些状态如何产生可观测的物理性质。研究方式及与计算剪枝的关系见[计算剪枝与物理因果链思维](docs/research-thinking.md#物理因果链思维)。

**进度记录（Progress Record）**:
由智能体随状态变化直接维护的单个 RQ 及其 Spec、Task、Run 派生摘要；每个 RQ 一份，项目总览按需汇总。
记录可从权威记录重建；RQ.md 与 Spec 保持状态权威，RQ配置定义这些记录的存储位置。
_Avoid_: 进度索引，独立状态权威

**计算脚本（Calculation Script）**:
计算项目中可复用的可执行工具资产，用于辅助计算工作，但不作为生成任务输入的来源。
_Avoid_: 计算模板，任务专用脚本

**计算监控器（Calculation Monitor）**:
由一次已记录的调度器提交启动、在本地独立等待该 Run 的作业离开活动队列并请求恢复原 Codex 线程的临时协调进程。它不判断 Run 成功，也不保存 Spec、Run 或科学验收状态。
_Avoid_: watcher，完成判定器，Run 状态数据库

**待探究问题（Issue）**:
计算执行中产生的、值得后续独立探究的问题对象，以问题语义跨 RQ、Spec、Task 连接计算与证据。
Issue 是执行的附加产物，可通过调研产出新 RQ 或经验；生命周期为待探究、探究中、已完成。
_Avoid_: 执行故障工单，Task，RQ 子对象

**经验（Experience）**:
探究中形成的、对以后工作有帮助的认识或做法，包含来源、适用范围和验证情况。
_Avoid_: 未标明依据的通用结论

**临时调研（Temporary Research）**:
`calc-execute` 在任务执行中遇到软件用法、输入格式、命令、环境要求、产物或机械校验规则等不确定性时，调用 `$dev-engineering:research` 开展定向调研，补充临时证据。
_Avoid_: 通用 Run，任务级后端方案，搜索授权

**计算故障排查（Calculation Troubleshooting）**:
`calc-execute` 对异常计算任务定位问题、补充证据、提出方案并验证处置结果的执行流程；根因明确且满足原地纠正条件的异常进入简单纠错分支。
_Avoid_: 简单纠错，结果解释，Spec 修改

**Ask LYZ (`ask-lyz`)**:
Calc Project 面向用户的显式辅助入口，用于解释插件术语、核心流程与 Tracker 等用法、推荐工作接口或查询进度；原名
`ask-dnk`，自 2026-09-13 起使用现名。过去文档中的旧名称保留为历史记录。
_Avoid_: ask-dnk（当前名称）

关键索引词，完整定义以[插件共享领域术语](plugins/calc-project/resources/project-context.md)为准：计算项目、计算项目结构、数据根、计算线、RQ、Spec、计算任务、运行、计算归属树（COT）、进展报告、计算汇报、汇报源数据、Run-local inputs、计算模板、项目计算模板、插件计算模板。


## Dev Engineering

`plugins/dev-engineering` 提供工程与协作工作流，原 dev-productivity 的七个技能已整合其中。Calc 技能通过 `$dev-engineering:research` 委派定向调研。各工程技能的入口见[技能说明](plugins/dev-engineering/skills/README.md)。

## Paper Project

`plugins/paper-project` 面向学术研究与论文工作；写作方法、模板、图件素材、核心流程与自带工具均与 consuming skill 共置，不保留 Paper 插件级 `resources/`。阅读/OCR 等已迁入 knowledge 的工具知识继续使用项目版本。domain-research 的写作指南及用户积累的补充材料可从项目 `.research/writing-materials/` 读取。

**Zotero 变更授权（Zotero Change Authorization）**：
用户对具体库、对象、操作与修改内容的授权；明确指令本身可以构成授权，宽泛整理请求先批准具体方案。删除与文件覆盖须单独授权。
_Avoid_: 应用技术授权、Always Allow

**Zotero 应用授权（Zotero Application Authorization）**：
本机 Zotero 授予 Codex 使用写入接口的技术权限；Always Allow 后所有使用 get-zotero 的 Codex 工作流共用该权限。它不代替具体变更授权。
_Avoid_: 变更批准、任意文献修改授权

**文献综述来源模式（Literature Review Source Mode）**:
`nature-academic-search` 整理文献综述时采用的证据入口。Web 模式是未指定来源时的默认入口；Zotero 模式递归使用用户指定分类及全部子分类；只有用户明确要求时才同时采用两者组成混合模式。来源模式决定本次可纳入的文献边界，不代表正式系统综述的可复现检索协议。
_Avoid_: 数据库类型、检索策略、系统综述模式

**遮蔽续写测试（Masked Continuation Evaluation）**:
向受测 agent 只提供 Introduction 的可见前文与候选 skill，由其生成被遮蔽的后续论证；评估以修辞功能、科学内容兼容性、信息密度和无虚构为主，不要求逐字复现原文。
_Avoid_: 原文复现测试、字面续写测试

**开发集（Development Set）**:
在 skill 优化循环中可反复评估并用于定位规则缺陷的遮蔽续写样例集。
_Avoid_: 训练集

**验收集（Acceptance Set）**:
由 Introduction 数据快照固定，不向迭代循环暴露逐例反馈，只用于判定候选 skill 相对 baseline 是否真正改善的遮蔽续写样例集。只有显式重建数据快照才会重新抽取验收集。
_Avoid_: 测试集、开发集

**结构续写样例（Structural Continuation Case, SCC）**:
不提供未知研究结果，用于评估 skill 能否根据可见前文合理推进 Introduction 论证结构的遮蔽续写样例。
_Avoid_: 普通样本、无条件样本

**事实落地样例（Fact-Grounded Continuation Case, FGCC）**:
向受测 agent 额外提供去除原文措辞和修辞顺序的原子事实包，用于评估 skill 能否在不虚构的前提下将研究事实放入正确论证位置的遮蔽续写样例。
_Avoid_: 事实样本、有条件样本

**Introduction 数据快照（Introduction Dataset Snapshot）**:
由独立构建流程从用户指定的 Zotero 分类及子分类生成、供后续 skill 优化运行反复使用的本地 SCC 与 FGCC 集合。快照包含的论文原文与派生文本不进入 Git 或插件发布包，只有显式重建才更新。
_Avoid_: 训练数据集、临时样本集

## Plugin Resources

**skill 所属资源（skill-owned resource）**只服务一个 skill 并与其共置。agent 阅读的说明进入 `references/`；会复制到任务中的文件进入 `assets/`。其接口是 consuming skill 声明的精确相对路径。

**插件共享资源（plugin-shared resource）**由同一插件内至少两个活动 skill 实际消费，位于 `plugins/<plugin>/resources/`。共享目录 README 记录消费者，但不提供运行时发现索引。

Paper Project 不采用插件共享资源：即使另一插件中的 skill 使用相同内容，各插件也各自维护 skill-owned 副本，运行时不跨插件读取文件。Calc Project 的项目计算模板只在 `calc-setup` 初始库分发，运行时消费 `.research/knowledge/` 版本，不维护 `calc-execute` 模板副本。

**Skill 可执行接口（Skill Executable Interface）**：由 owning skill 提供、其他 skill 通过命令行调用的版本化行为 seam。实现及辅助资源仍归 owning skill；消费者只依赖命令、输入、输出与错误契约，不导入 sibling skill 的实现模块。Paper Project 的 `get-zotero content` 是此类接口，`citation-validator` 通过它消费只读 Zotero artifact，因此不构成插件共享资源。
_Avoid_: sibling 共享脚本、插件共享资源、跨 skill Python 导入

当前不引入 formal、candidate 或 incubating 资源状态。项目知识初始化与 calc-rsi 已实施，四插件消费协议已改接；D09 已完成缩减后的集成检查与证据收口，旧项目迁移新流程仍未完成实际验收。历史材料继续保留在历史文档或 Cangjie 明确标记为非执行的 `references/legacy/`。

## OSM Project

`plugins/osm-project` 维护 Obsidian Self-Management（OSM）的项目日志工作流。

## Skill Incubator

`plugins/skill-incubator` 是可安装的通用 skill 试验场，收纳尚未形成独立插件边界的工作流。`prl-polishing` 在此继续提供通用物理论文逐段润色；Physical Review Introduction 的专用写作与重构由 Paper Project 的 `pr-intro` 负责。
