# AI 智能体插件的论文可行性：一手来源速查

调研日期：2026-10-26。这里的“插件”按 Codex／ChatGPT 当前定义，包含可复用的 skill、可选的 MCP 工具服务器及其打包和发布机制；skill 是指令与资源构成的工作流层，MCP 提供实时数据和受控动作。[OpenAI 插件架构](https://developers.openai.com/plugins/concepts/plugins)、[OpenAI Skills 说明](https://developers.openai.com/plugins/concepts/skills)。下文判断是基于所列文献的研究设计建议，尚无本仓库的受控实验结果。

## 结论

**能写论文，但“做了 Codex 插件”本身不足以构成研究贡献。** 现有论文已覆盖技能增益、真实技能检索、软件工程任务、MCP 工具编排、安全漏洞和计算材料智能体评测。新的稿件必须提出更窄、可反驳的问题，公开任务和评价协议，并与无技能、普通文档／提示词、现有技能或工具流程作配对比较。该判断依据下列近邻工作；它不是对任何具体期刊录用的预测。

## 最接近的工作

| 方向 | 一手研究与发现 | 对选题的约束 |
|---|---|---|
| 技能是否有用 | [SkillsBench](https://arxiv.org/abs/2602.12670)，2026-02 首发、2026-06 更新的 v4 摘要报告 87 个任务、8 个领域、18 种模型与运行配置；精心编写的技能平均提升 16.6 个百分点。 | 只报告“用了 skill 后更好”已缺乏新意；要报告任务与模型异质性、负效果。 |
| 软件工程技能 | [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401)，2026-03，以仓库固定提交和验收要求构造实例；49 个技能中 39 个未提高通过率，平均增益约 1.2%。 | 不能把技能有效性视为前提；需要强基线、执行式判定及 token 成本。 |
| 实际技能选择 | [How Well Do Agentic Skills Work in the Wild](https://arxiv.org/abs/2604.04323)，2026-04，从约 3.4 万真实技能中检索时，技能增益随环境更真实而衰减；研究也测试了针对请求的技能改写。 | “多插件自动路由”已有研究；新工作需识别特定机制及其因果效果。 |
| 技能遵循与评测 | [A Framework for Evaluating Agentic Skills at Scale](https://arxiv.org/abs/2606.17819)，2026-06，比较 500 个技能、1000 个任务、19 种 agent/model 配置；[SkillCoach](https://arxiv.org/abs/2607.01874)，2026-07，指出仅看最终成功率会掩盖错误技能选择和跳步。 | 应测中间步骤和规则遵循，而非仅看最终答案。 |
| MCP 工具编排 | [MCP-Bench](https://arxiv.org/abs/2508.20453)，2025-08，跨 28 个服务器约 250 个工具；[MCP-Atlas](https://arxiv.org/abs/2602.00933)，2026-01，36 个服务器、220 个工具和 1000 个多步任务；[MCP-GRANITE](https://arxiv.org/abs/2609.24161)，2026-09，控制工具接口粒度。 | 单纯提出 MCP 测试集或“工具多步调用”也已拥挤。 |
| 安全性 | [Agent Skills in the Wild](https://arxiv.org/abs/2601.10338)，2026-01，实证研究技能包漏洞；[Skill-Inject](https://arxiv.org/abs/2602.20156)，2026-02，测试技能文件注入；[SkillSecurer](https://arxiv.org/abs/2609.14079)，2026-09，检测与修补注入。 | 若主张安全创新，应覆盖攻击者模型和真实执行后果，不能只列规范。 |
| 科学场景 | [ChemCrow](https://www.nature.com/articles/s42256-024-00832-8)，*Nature Machine Intelligence*，2024-05，用 18 个化学工具并做专家评估；[CompMat-Bench](https://arxiv.org/abs/2610.00636)，2026-09-30 提交、2026-10-15 更新 v2，94 个计算材料任务，既有单任务也有相关任务组合，用预先重现实验结果和固定规则免去评测时昂贵计算；[材料智能体记忆研究](https://arxiv.org/abs/2608.11224)，2026-07，评价跨计算任务复用经验。 | “AI 做计算材料研究”已有直接近邻；本项目须测其特有的跨会话研究控制与证据追溯机制。 |

这些结果来自论文作者自己的报告，横向数值不能直接比较；部分文献仍是预印本。

## 本仓库已有资产与缺口

本仓库已实现相互衔接的 [RQ](../../plugins/calc-project/skills/calc-rq/SKILL.md)、[Spec 设计](../../plugins/calc-project/skills/calc-to-spec/SKILL.md)、[整份 Spec 执行及 Run 验收](../../plugins/calc-project/skills/calc-execute/SKILL.md)，还有 [prepared Run 的提交前瞬时评审](../../plugins/calc-project/skills/calc-review/SKILL.md)。它们为构造跨会话、长周期且有科学验收边界的研究任务提供了真实对象。另有 [pr-intro 的私有数据集构建与评测协议](../../plugins/paper-project/skills/pr-intro/evals/README.md)，其中区分开发与验收样例，展示了可复用的评测工程能力。现有技能、单元测试、集成场景及评测协议只能证明某些接口或数据流程可用；它们尚非在固定模型、任务和预算下对“插件是否提高 agent 表现”的配对因果实验，也不能直接当成论文结果。

## 本仓库较有希望的论文问题（推断）

**首选：长期科学工作流中，可审计的状态与授权边界是否提高可靠性？** 将计算研究任务拆为研究问题、设计、准备、评审、提交、跟踪、验收与知识更新等阶段。比较同一模型在（A）无插件，（B）普通长提示词／文档，（C）完整插件，（D）插件消融状态记录、评审门禁或授权边界下的表现。关键指标是科学任务成功率、不可授权动作率、状态误判率、证据可追溯率、恢复后连续性、人工干预次数、token／运行成本。此方案与既有“有没有 skill”研究的差别是**跨会话、带状态与授权的科学执行**；但该差别必须通过文献全文核验和实验验证，不能先当作既定新颖性。OpenAI 官方也区分 skill 工作流与 MCP 受控动作及账户授权，说明这个问题具有现实接口基础。[OpenAI Skills](https://developers.openai.com/plugins/concepts/skills)、[插件与应用授权说明](https://help.openai.com/en/articles/20001256)。

**次选：多技能之间的调用与资源边界如何影响误选、遗忘及更新成本？** 可把技能数量、描述相似度、资源版本冲突和显式／隐式调用作为控制变量；与现有技能检索、技能遵循研究相比，只有在“插件边界如何改变行为”产生可重复的机制性发现时才足够独立。[真实技能检索研究](https://arxiv.org/abs/2604.04323)、[技能评测框架](https://arxiv.org/abs/2606.17819)。

## 最小可发表证据设计

1. **冻结研究对象**：固定插件提交、模型版本、工具版本和测试环境；预先定义用户任务、允许动作、成功条件与终止条件，区分开发集和最终验收集。
2. **构造真实任务与负样本**：从已有计算记录或公开研究步骤提炼多阶段任务；覆盖正常执行、信息缺失、错误工具输出、版本冲突、权限边界和跨会话恢复。对昂贵计算可复用 [CompMat-Bench](https://arxiv.org/abs/2610.00636) 的“预计算结果＋固定规则”思路，但不要将它的任务直接当作本插件的独立新数据。
3. **配对与消融**：每个任务用相同输入、模型和预算比较上述 A–D 条件；多次重复，报告置信区间、各类任务的效应分布、失败轨迹和成本。避免只展示成功案例。
4. **双层判定**：机器可验证结果优先；科学判断、授权合规、追溯质量由盲评专家按公开 rubric 判定，并报告评审一致性。ChemCrow 提供了专家判断与模型判断可能分歧的例子；[SkillCoach](https://arxiv.org/abs/2607.01874) 说明过程评分的重要性。
5. **可复现产物**：开放可分享的任务、模拟工具／固定输出、评测脚本、完整配置、匿名化轨迹和失败分类。涉及私有研究数据、账户或集群时以脱敏替代任务复现。

## 投稿路线（定位建议，非录用保证）

- 若主要贡献是**可泛化的智能体行为机制或评测方法**，优先考虑 AI／NLP 研究会议及其 evaluation 方向；[NeurIPS 2026 Evaluations & Datasets FAQ](https://neurips.cc/Conferences/2026/EvaluationsDatasetsFAQ) 明确提及新的评价方法和有信息量的负结果。具体下一届政策须投稿时重查。
- 若主要贡献是**插件架构、工程实证和工具链**，可考虑 ICSE／FSE 的研究、工具或数据展示轨道；须按对应轨道的实证与开放科学要求组织。[ICSE 2027 研究轨道](https://conf.researchr.org/track/icse-2027/icse-2027-research-track)、[ICSE 2027 轨道总览](https://conf.researchr.org/home/icse-2027)、[FSE 2027 Research Papers](https://conf.researchr.org/track/fse-2027/fse-2027-papers)。
- 若最后只有**可复用科研软件**，没有充分因果实验，可考虑 JOSS，但其要求软件已有研究用途、文档和审查所需的工程质量；单纯宣传未来可能用途不够。[JOSS 投稿要求](https://joss.readthedocs.io/en/latest/submitting.html)。

**当前判断：具备论文素材和可研究的问题；尚未具备可声称的论文结果。** 最先值得做的是小规模配对预实验，以确认完整插件对长程任务是否产生稳定且非平凡的效应，并检查与最新技能／材料智能体基准的差异。
