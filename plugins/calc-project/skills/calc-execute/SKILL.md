---
name: calc-execute
description: 查询集群资源和作业、诊断排队原因，或执行选定的 ready 或 active Calc Project Spec，自动选队并完成 Run 准备、评审、提交、跟踪、同步与验收。
---

# Calc Execute

将一个选定的 ready 或 active Calc Project Spec 推进完成整条执行生命周期，涵盖任务推进、
Run 执行、任务验收和 Spec 闭包。
涉及 Calc Project 稳定术语或对象边界时，读取[共享领域术语](../../resources/project-context.md)。
解释执行结果时读取项目根 `CONTEXT.md` 与所属 RQ 目录下已有的 `RQ-CONTEXT.md`，
加载 `$domain-research`，提供项目根与 RQ 目录，由它分析结果对研究判断和后续投入的影响，
并核对概念、维护 RQ 上下文。
已有 `RQ-CONTEXT.md` 直接沿用；术语的收录、确认和更新遵循 `$domain-research`。
重点区分研究手段产生的结果、用于判断的证据和回答研究问题的结论。
普通提交或状态查询无需重复检查。术语澄清若涉及科学决策或验收标准变更，按下述流程
交回 `$calc-rq` 或 `$calc-to-spec`，继续以当前生效的 Spec 为验收依据。

## 工作流

仅查资源或作业时，通过 `$calc-ssh` 连接，按 [PBS 调度](references/pbs.md)只读查询并汇报，无需 Spec。

1. 按[项目资料协议](../../resources/project-library.md)定位并阅读本次相关方法和来源。
   解析执行前沿。读取选定 Spec、每个已声明 Task 与已记录 Run，以及本次调用相关的调度器、
   远程、日志和输出证据。要求 `Status: ready | active`、同一 Spec 内唯一的 Task 引用、无环依赖图、
   合法的 Task 与 Run 状态、可解析路径，且每个 Task 至多有一个 current Run。权威资料格式错误、
   相互冲突或不足以调和时停止并报告，不得擅自修复或猜测。
   仅依据实际证据调和 Spec；`submitted` 同时涵盖排队和运行中的工作，没有关联完成证据时，作业从
   调度器消失不等于 `finished`。根据依赖与 `Condition` 推导所有可运行 Task：所有 blocker 均为
   completed，且条件为 `always` 或已确定为真时，pending Task 才可运行；确定为假的条件标记为
   `failed`；含糊条件交回 `$calc-to-spec`；依据当前证据将 `needs-review` Task 保留在执行前沿。
   对已有 Run 的 Task 按该 Run 的实际状态分类：`submitted` Run 进入观察或监控，`prepared` Run
   进入验证和按需评审，`finished` Run 进入验收，`failed` Run 进入排障，不得直接另行分配 Run。
   持久化每项确定的状态变更，但本步骤不创建 Run，也不提交作业。
2. 在选定 Spec 的执行目标和用户明确约束内选择一个彼此独立的可运行 Task。首个 Task 开始时，将 ready
   Spec 置为 `active`。按照分类状态继续选定 Task 的已记录 Run；只有不存在需要推进的已记录 Run
   时才创建新 Run。对于异常 Task，使用[计算故障排查](references/calculation-troubleshooting.md)定位问题；
   它把已直接确定的执行错误路由到[简单纠错](references/simple-correction.md)，随后选择合格的
   current Run 修复，或仅在方案选定后创建新 Run。无异常的 Task 则创建新 Run。
3. 阅读[项目资产物化](references/project-assets.md)，选择已读取的项目模板/脚本并记录源路径与摘要。
   PBS 作业按 [PBS 调度](references/pbs.md)自动选队。结合
   [Run 准备](references/run-preparation.md)和适用的 backend 参考资料准备选定 Run。若稳定项目配置必须变更，先加载 `$calc-setup` 并通过该工作流修改。
   未解决的软件用法视为异常 Task，并回到计算故障排查；该分支负责所有 `$dev-engineering:research` 调用。
4. 验证 prepared Run：核对输入与 Spec 的科学设置、上游来源、目标环境和资源，运行适用的验证命令，
   取得完整输入摘要。简单 Run，或有已完成的类似任务可供参考且当前差异已明确的 Run，验证通过后
   跳过独立评审；依据任务复杂程度和可用经验判断，并在执行汇报中简要说明。
   其他 Run 将完整 `$calc-review` 委派给一个子 agent，提供准确的 Spec、Task、Run、prepared 快照、
   上游 handoff、目标环境和资源证据。收到结论后核对评审范围、证据、未决事项及其有效性；
   完整且仍有效的结论直接沿用。解决发现；输入、上游来源或环境变更后重新验证，并按当前情况
   决定是否需要评审。验证通过、所需评审通过，且提交前复核输入和环境仍一致时自主提交；
   遵守用户明确给出的提交、并发或资源边界。
5. 提交后记录调度器响应，并将 Spec 的 Run 行更新为 `submitted`，回读作业状态。阅读[远程完成]
   (references/remote-completion.md)；需要等待异步作业并恢复本次执行时启动 Calculation Monitor。
   需要检查或传输远端文件时，交由 `$calc-ssh` 执行；同步结果用于本流程时，再按实际情况和下列定义选择 Run 状态。
6. 验收 Task、变更其 current Run、传播失效或关闭 Spec 时，阅读[任务推进]
   (references/task-advancement.md)。应用当前 Spec 中该 Task 的 Acceptance，再继续下一个可用任务。
   Spec 完成时核实闭包证据并自主结束它。若已委托推进 RQ 且结果支持其边界内的下一目标，
   调用 `$calc-to-spec` 选择本次设计模式并渐进发布下一份 Spec；协作模式仍须访谈和方案批准。
   达到 RQ 成功判据、无依据支持下一目标、关键科学缺口未解决或触及用户边界时停止；
   RQ 变更交 `$calc-rq`。
   交还控制前，以已解析的项目根和本执行步骤处理的 Task、Run 调用 `$show-cot`。展示完整项目总览，
   使答复明确执行结束所在的 Task。

发现有具体证据、有探究价值且超出当前 Task 正常分析与验收的问题时，按需向 `$calc-issue`
记录入口提供疑问、价值和来源，由其聚合或新建记录。结果返回或新证据影响已有 Issue 时补充关联；
记录后继续当前 Spec 并汇报 Issue 编号，不启动后续调研或新增计算。当前异常仍走计算故障排查。

## 原则

- 主 agent 按每次执行的情况决定是否委派各阶段的只读检查、证据收集和分析，以及是否并行。
  可委派执行前沿与依赖检查、准备前的输入和上游映射核对、同步计划检查、验收数据提取、
  闭包证据清点；需要完整评审时按工作流第 4 步交给一个子 agent。
  提供准确的问题、对象路径、科学边界、证据范围和允许的只读检查，要求返回简明发现、
  检查结果、证据路径或片段及未确认事项。阶段参考资料补充所需证据；临时调研遵循其专门委派约定。
- 子 agent 只在指定范围内检查；输入物化、项目文件与计算环境修改、同步、提交、取消、资源调整和
  权威状态写入由主 agent 执行。主 agent 审阅结果并负责根因、处置、Run 状态、Task 验收、
  current Run 选择和 Spec 闭包判断。证据冲突、过时或不足时补查，再作依赖该证据的决定；
  对持续变化的队列状态、上游归属和同步计划，在相关执行动作前核实最新情况。
- 状态或索引字段变更后，立即按项目 `AGENTS.md`、
  [字段契约](../../resources/progress-tracker.md)和[维护契约](../../resources/progress-tracker-maintenance.md)
  更新所属 RQ 的 `tracker.json` 并核对一致性，再继续执行或交接。
- 用户请求执行选定 Spec 后，按任务需要自主提交、同步、取消、调整资源或成本，以及处理执行产生的临时或失败产物；先核实目标、影响和可恢复性，记录实际动作。保留已接受的科学证据、其他 Run 和用户明确排除的对象。对用户明确限定的操作或预算遵守其边界。
- Run 正常结束且产生可供任务验收的结果时为 `finished`；未成功结束且没有完整可验收结果时为
  `failed`；执行已实际取消且不会继续运行或写入结果时为 `cancelled`。
- 科学定义或 provenance 的变更使用新 Run。若同时需要变更当前 Spec，调用
  `$calc-to-spec` 在本次设计模式下安全替换后继续；`concluded` Spec 的修改或重开
  仍需具体人工授权。
