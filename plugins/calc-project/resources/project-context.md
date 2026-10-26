# 计算项目管理

本上下文定义 Calc Project 组织科研计算的稳定语言。
`domain-research` 在涉及插件流程概念时按需读取；RQ 术语清单只记录本研究已确认的关键术语，
不复制本资源的定义。

## Language

**计算项目（Calculation Project）**:
围绕一个研究目标组织的计算工作整体，对应一个 `<project-root>/`。
_Avoid_: 项目目录，计算仓库

**计算项目结构（Calculation Project Structure）**:
由稳定知识、RQ配置和数据根组成的项目级管理结构。
_Avoid_: 任务状态，Spec DAG

**项目上下文（Project Context）**:
项目根目录 `CONTEXT.md` 中的项目级领域词汇与共用概念，由 `dev-engineering:domain-modeling` 维护。
_Avoid_: RQ 上下文，项目独立术语文件

**RQ 上下文（RQ Context）**:
RQ 目录下 `RQ-CONTEXT.md` 中服务于该研究问题的术语、含义及适用范围，由 `calc-project:domain-research` 维护。
它独立于 `RQ.md`；问题、已接受决策及状态仍以 `RQ.md` 为准。
_Avoid_: RQ.md 的 Context 章节，项目上下文

**计算笔记（Calculation Notes）**:
`.research/notes/` 中自由记录的临时研究笔记；可复用认识提炼到 knowledge，正式成果整理到 outputs。
_Avoid_: RQ，Spec，Run 日志

**计算笔记结构（Calculation Notes Structure）**:
项目 `.research/` 中按记录职责组织研究材料的结构；RQS/、ISSUES/、knowledge/、writing-materials/、notes/ 和 outputs/ 各自保持职责。
_Avoid_: 数据根，执行状态

**数据根（Data Root）**:
计算数据的项目级边界，对应 `原始数据/`。任务和 Run 路径由 Spec 引用，而非由数据根索引。
_Avoid_: Tracker，任务状态数据库

**计算线（Calculation Line）**:
数据根下按项目科研关系组织计算目录的层级；中间目录数量和含义由项目定义。
_Avoid_: RQ 主线，固定三层路径

**工作流（Workflow）**:
为一个跨阶段计算目的描述的阶段、依赖和验收关系。需要持久化时，这些关系由
Spec 的任务 DAG 表达，而不是由并行状态文档拥有。
_Avoid_: 计算线，状态文件

**RQ配置**:
一个 RQ 的配置化存储约定。`local-markdown` adapter 将其存储在
`.research/RQS/<rq-id>-<slug>/`，其中包含 `RQ.md`、按需维护的
`RQ-CONTEXT.md` 和已明确发布的 Specs。RQ配置不是独立状态文档，也不拥有执行进度。
_Avoid_: Tracker 数据库，进度缓存，会话注册表

**研究问题（Research Question, RQ）**:
在一个项目内定义问题、边界、成功标准、已接受决策及已明确发布 Spec 的记录。
_Avoid_: 研究计划目录，任务列表

**Spec 设计模式（Spec Design Mode）**:
一次 Spec 新建或替换入口采用的 `automatic | collaborative` 交互选择。用户未明确指定时
询问，`automatic` 是建议的默认选项；选择不写入 RQ.md 或其他持久记录。
它不改变已发布 Spec 或 Run。
_Avoid_: RQ 属性，Spec 状态，执行授权

**进度记录（Progress Record）**:
每个 RQ 目录下 `tracker.json` 中由智能体直接维护的该 RQ、Spec、Task、Run 派生摘要。
任一对象状态变化后立即同步所属 RQ 的记录；项目 COT 汇总各份记录，缺失或异常时按 RQ 修复。
维护契约写在项目 `ARCHITECTURE.md`，由 `AGENTS.md` 指向。索引可重建，不拥有科学设计或执行状态的权威。

**待探究问题（Issue）**:
计算执行中产生的、值得后续独立探究的问题对象，以问题语义跨 RQ、Spec、Task 连接计算与证据。
Issue 是执行的附加产物，可通过调研产出新 RQ 或经验；生命周期为待探究、探究中、已完成。
_Avoid_: 执行故障工单，Task，RQ 子对象

**经验（Experience）**:
探究中形成的、对以后工作有帮助的认识或做法，包含来源、适用范围和验证情况。
_Avoid_: 未标明依据的通用结论

**计算规范（Spec）**:
一个连贯研究目标的当前已发布科学设计，也是其任务目的、DAG、状态、Runs、current Run、
执行记录和闭包的唯一权威。Spec 不维护修订历史。
_Avoid_: Tracker 状态，工作流状态文件

**计算任务（Calculation Task）**:
Spec 中服务研究目标的可执行工作。身份、目的、依赖、条件、验收和状态由父 Spec
拥有；状态为 `pending`、`completed`、`failed` 或 `needs-review`。数据目录仅保存计算文件和最小同步配置。
_Avoid_: 独立任务元数据，目录 README 权威

**运行（Run）**:
一个任务的一次执行尝试。每个 Run 在自己的 `inputs/` 中记录实际采用的科学承诺和
执行参数，并有 `outputs/` 和 `logs/`。尚未形成需保留科学证据的当前 Run 可在选定
Spec 的执行范围内原地纠正；已接受、需比较或来源不确定的执行使用独立 Run。
_Avoid_: 计算任务，覆盖目录

**计算归属树（Calculation Ownership Tree, COT）**:
以 `RQ → Spec → Task → Run` 表示计算记录归属关系的完整层级视图。Task 间依赖属于
父 Spec 的任务 DAG，不是 COT 的父子边。
_Avoid_: 任务 DAG，执行状态注册表

**进展报告（Progress Report）**:
从当时的 RQ、Spec、Task 与 Run 权威记录生成的可再生详细视图，也称 COT Report。
报告不拥有计算事实或进度状态，删除后可从权威记录重新生成。
_Avoid_: COT 状态，进度快照权威

**计算汇报（Calculation Report）**:
围绕一个汇报主题，从一个或多个 RQ、Spec、Run 及经确认的补充来源综合计算证据的派生汇报。
阶段汇报说明当前科学证据、缺口与阶段认识；结果汇报依据已有证据回答主题下的研究问题。
计算汇报不拥有 RQ、Spec、Task 或 Run 的权威状态。
_Avoid_: COT 进展报告，权威结论记录

**汇报源数据（Report Source Data）**:
计算汇报实际消费的轻量数据副本或提取结果，并记录其权威来源与提取方式。大型计算输出仍留在
Run 或数据根，不因制作汇报而复制为汇报源数据。
_Avoid_: 权威原始数据，完整 Run 副本

**Run 输入（Run Inputs）**:
位于 `TASK-…/RUN-…/inputs/` 的实际执行输入，包含 `run.sh`、`run.pbs`、科学输入和
由执行阶段确定的参数；每次验证和评审针对当时完整内容的精确快照。
_Avoid_: 任务级 inputs，计算模板

**执行参数（Execution-owned Parameter）**:
Spec 未明确固定、且不改变科学问题、结果含义或可比性的实现选择。`calc-execute` 只能
依据已加载 backend 规则、软件 profile 或上游事实确定，并在 Run 输入和证据中记录。
_Avoid_: 科学承诺，Spec 覆盖

**最小同步配置（Minimal Sync Configuration）**:
任务目录中的 `calc-sync.yaml`，只配置 `local`、`server` 和 `exclude`；它是工具配置，
不是领域状态。
_Avoid_: task metadata，生命周期记录

**计算模板（Calculation Template）**:
生成 Run 输入的可复用来源资产；模板本身不是参数权威或已审核输入快照。
_Avoid_: Run 输入，Spec 科学设计

**项目计算模板（Project Calculation Template）**:
特定项目维护并确认的输入或脚本基线，平铺于 `.research/knowledge/`，用原生注释元数据表达主题和依赖。
_Avoid_: 插件计算模板，Run 输入

**插件计算模板（Plugin Calculation Template）**:
由 calc-setup 单一初始库分发的计算基线；初始化进入项目后，后续准备消费项目版本，不直接从安装包渲染。
_Avoid_: 项目计算模板，运行时资源发现

**计算脚本（Calculation Script）**:
辅助计算的可执行资产，不是生成科学输入的参数来源。
_Avoid_: 计算模板，任务专用脚本

**本地副本（Local Copy）**:
计算数据在本地工作环境中的受管位置。
_Avoid_: 主数据，本地任务

**远程副本（Remote Copy）**:
计算数据在计算集群中的受管位置；HDF5、`CHGCAR`、`WAVECAR` 和大输出保留于此。
_Avoid_: 主数据，远程任务

## ID 范围与引用

ID 在父对象内编号且不复用：`RQ-NNN` 在项目内统一编号，`SPEC-NNN` 属于一个 RQ，
`TASK-NNN` 属于一个 Spec，`RUN-NNN` 属于一个任务。同父引用使用 ID，
跨层引用使用相对路径；目录名可在 ID 后附加 slug。
Issue 使用项目内唯一的 ISSUE-NNN，关联带完整归属的对象，不增加 COT 层级。
