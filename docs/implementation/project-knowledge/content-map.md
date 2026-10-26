# 内容迁移映射

目标以选定项目根为基准；分发源统一归 calc-setup 的 assets/initial-library/。
完整逐文件计划见 [transfer-plan.tsv](transfer-plan.tsv)，覆盖 paths.tsv 中全部文件；27 个入口的职责判断见 [skill-dispositions.md](skill-dispositions.md)。本表说明代表性的混合内容拆分。计划不是迁移完成证据；D02–D07 负责实施及实际消费验证。
插件来源路径以 plugins/ 为基准。

| 来源文件/内容 | 目标 | 处理与保留内容 | 关键消费者/依赖 |
|---|---|---|---|
| calc-project/skills/domain-research/references/research-reasoning.md：剪枝与物理因果链 | .research/knowledge/research-reasoning.md | 提炼科学方法；研究决策/方案变更权威留插件 | domain-research、calc-rq、calc-to-spec |
| calc-project/skills/domain-research/references/research-writing.md：组织与论述方法 | .research/writing-materials/research-writing.md | 拆分写作方法；验收/停止规则的修改流程留插件 | domain-research、设计与汇报 |
| calc-project/skills/calc-execute/references/backends/vasp/common.md：参数、准备经验 | .research/knowledge/vasp-preparation.md | 拆分方法；输入身份、Spec 承诺、元素/位点一致性及失败交接留插件 | calc-execute、calc-review、calc-to-spec；VASPKIT |
| calc-project/skills/calc-execute/assets/templates/vasp/scf/run.pbs.template | .research/knowledge/vasp-scf-run.pbs.template | 原生项目模板；补注释元数据，保留替换变量 | test_vasp_assets.py 的渲染及 bash 合成执行；mpirun、VASP、VASPKIT |
| calc-project/skills/calc-execute/assets/templates/ 的其余 backend/模板 | 见 asset-map.tsv 的逐文件目标 | 项目模板迁出；跨文件 source、权限及参数需联动改接 | calc-execute backend bundle、输入准备及包测试；待运行验证 |
| calc-project/resources/project-context.md、progress-tracker*.md | 原位 | 对象术语、字段、状态及权威协议保留；后续改接项目路径 | Calc 活动技能及 tracker 消费方 |
| paper-project/skills/get-zotero/references/pdf-evidence-strategy.md | .research/knowledge/pdf-evidence-strategy.md | 拆分证据读取方法；附件覆盖、原件只读、source_coverage/输出位置留插件 | get-zotero content；get-notes、citation-validator 经 CLI 消费 artifact |
| paper-project/skills/get-zotero/references/local-api-routes.md、write-operations.md | 原位 | 自带工具的 API/授权契约；独立操作经验另审阅 | get-zotero/scripts/zotero.py 及读写接口回归 |
| paper-project/skills/get-notes/references/研究笔记模板.md | .research/writing-materials/literature-note-template.md | 可适配写作模板；稳定字段和证据/交付接口留插件 | get-notes，实际笔记进入 outputs |
| paper-project/skills/pr-intro/references/writing/pr-introduction-logic.md | .research/writing-materials/pr-introduction-logic.md | 六步论证与写作方法迁出；argument map 确认及交付顺序留插件 | pr-intro；维护/评测实现留插件 |
| paper-project/skills/citation-validator/static/core/support-grading.md | .research/writing-materials/citation-support-method.md | 分级解释与案例迁出；等级名称、结果字段等固定输出接口保留 | manifest.yaml 的 always_load；citation_validator.py |
| osm-project/skills/log2ob/SKILL.md、scripts/journal.py | 原位 | 日期、确认、写入接口保留；暂未发现必须迁出的独立资源 | log2ob；Obsidian 写入契约 |
| skill-incubator/skills/cangjie-skill/** | 原位且不修改 | 用户明确要求保持现状，包括 legacy | 现有 Cangjie 入口 |

## 逐文件计划及实施责任

当前 roster 的精确文件清单见 directory-summary.md 及 paths.tsv。
运行 `python tools/map_project_knowledge_assets.py` 和 `python tools/plan_project_knowledge_transfer.py` 可重建计划。

- 迁出原生 Calc 资产的精确目标、权限、源码摘要及依赖见 asset-map.tsv；fingerprint、monitor、environment probe 和 compare_incar_parameters 为固定工具契约，留插件。
- transfer-plan.tsv 的 move-adapt 表示原生素材搬迁适配；split 表示仅提取方法/知识，原文内的授权、状态、固定字段、工具语法及交付约束保留在插件。D02 保留科学含义和来源，D05–D07 完成协议拆分及消费者改接后才能移除旧正文。
- retain 为工具/协议/开发与许可职责；unchanged 是用户明确冻结的 yuanzhuo-skill 和 Cangjie。不凭资源的目录名恢复旧流程，也不从 archive 路径推断运行闲置。
- 同主题副本目前逐来源保留在计划中，D02 对正文/引文比较后整合并更新源到最终目标映射；禁止仅凭同名去重。
- 混合 SKILL 正文的提取范围与对应保留职责见 skill-dispositions.md；不把科学门槛、Spec 参数或工具接口默认搬为可自由修改的知识。
- 图片/原生 workspace 等非文本依赖必须与其方法/模板一起选取。D02 记录实际依赖及许可，D03 按依赖闭包初始化；不能仅复制主文档后忽略图稿或 source 文件。
