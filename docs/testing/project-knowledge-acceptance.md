# 项目知识库集成检查与验收收口

日期：2026-10-26。按用户最新要求，D09 仅执行集成检查、汇总已有证据，不新增打包解包实测、全量回归或全部行为补测。

## D09 后续归属调整

用户随后要求写作素材除 domain-research 外全部迁回所属 skill。当前初始库为 68 份资料，writing-materials 仅保留 `research-writing.md`；9 个写作 skill 的方法、模板和图件恢复本地读取。项目自行积累的补充材料和 outputs 成果位置保留，计算 knowledge 保持。迁回范围与映射见[迁回说明](../implementation/project-knowledge/writing-materials-return.md)。

下文 D09 检查命令、241 个分发文件和旧消费链结论是迁回前的历史证据，不宣称已覆盖本次迁回实现；本次针对性检查见[迁回检查结果](../implementation/project-knowledge/writing-materials-return-checks.json)，不重复套用旧消费链结论。不改变 D08 或整个开发 Spec 的状态。

## 结论

D09 范围内检查完成，未发现本轮检查范围内未处理的集成阻断问题。D01–D07 已交付，D08 的无专用脚本迁移流程已接入 setup，但调整后的实际迁移、续做和回退未验收。整个开发 Spec 保持 active；本报告不宣称全部功能和行为场景通过。

## 本轮集成检查

- 四插件 manifest 的 skills 入口可解析，共 28 个技能，各自 agents/openai.yaml 存在：Calc 12、Paper 9、Incubator 6、OSM 1。
- `python tools/check_project_knowledge_seed_inventory.py`：250 个原始本仓库来源映射、30 个 AICC 来源，241 个分发文件、216 份逻辑资料，来源、文件集合及声明依赖一致。新增 SSH 诊断方法单独记录来源。
- `python tools/verify_protected_skills.py`：Cangjie、yuanzhuo-skill 共 166 个文件不变。
- `python tools/verify_skill_owned_ppt_materials.py`：PPT 两技能共 12,365 个文件的字节、模式和集合不变。
- `python -m pytest plugins/calc-project/tests/test_paths.py plugins/calc-project/tests/test_roster.py plugins/skill-incubator/tests/test_plugin_boundary.py -q --basetemp /var/tmp/vibe-dft-d09-integration`：3 passed，0.18s。
- `python -m pytest plugins/paper-project/tests/get_notes/test_get_notes_skill_contract.py plugins/paper-project/tests/pr_intro/test_skill_contract.py plugins/paper-project/tests/resources/test_zotero_skill_routing.py -q --basetemp /var/tmp/vibe-dft-d09-contracts`：23 passed，0.09s。
- `python tools/inventory_project_knowledge.py`：当前 13,042 个插件文件、1,803 条静态消费边；输出到独立的 [current/](../implementation/project-knowledge/current/directory-summary.md)，不覆盖原始来源及冻结检查基线。静态边不代表实际执行或穷尽动态依赖。
- `git diff --check`：通过。

本轮修正：清单工具默认写入 current/ 并拒绝覆盖原始基线目录；补齐已有物化工具 `--member` 接口文档；更新归属表中迁移流程及 D09 职责。同步入口保留 calc-ssh，通用诊断方法由项目知识库分发，原同步测试在该调整时为 3 passed。

## 功能与证据

| 功能 | 交付与证据 | 验收边界 |
|---|---|---|
| F1 归属清单与初始资料 | [清单与来源](../implementation/project-knowledge/README.md)、来源检查、冻结检查 | 覆盖 28 个入口；动态行为不能仅由静态扫描推定。 |
| F2 资料格式与索引 | [初始库记录](../implementation/project-knowledge/initial-library-progress.md)、[setup 检查](../implementation/project-knowledge/setup-and-index-checks.md) | 元数据、依赖、原生格式与索引已有程序证据。 |
| F3 setup 与项目入口 | [setup 检查](../implementation/project-knowledge/setup-and-index-checks.md) | 首次、重复、选择、依赖、冲突及恢复已验证；不等于旧项目迁移已验证。 |
| F4 读取与真实消费者改接 | [Calc](../implementation/project-knowledge/calc-consumer-checks.md)、[文献链](../implementation/project-knowledge/literature-chain-checks.md)、[其余消费者](../implementation/project-knowledge/remaining-consumer-checks.md)、[归属表](../implementation/project-knowledge/skill-dispositions.md) | 已有本地实际消费、合成样本和接口检查；部分完整专业工作流未运行。 |
| F5 calc-RSI 与本地修订 | [RSI 检查及实际 agent 证据](../implementation/project-knowledge/rsi-checks.md) | 本地隔离 Git 和三次后台 agent 场景；未进行用户项目提交或远程操作。 |
| F6 旧项目迁移与回退 | [setup 迁移流程](../../plugins/calc-project/skills/calc-setup/references/project-migration.md) | 部分验证：说明和入口完成，调整后的实际流程尚未验收。原脚本实验已撤回，不能作为当前 A13 通过证据。 |

## 行为场景收口

| 场景 | 当前证据与状态 |
|---|---|
| A01–A02 | setup 程序检查已验证初始化、重复、冲突与恢复；见 setup 报告。 |
| A03–A04 | 实际 RSI agent 及主 agent 项目资料检索，覆盖正文/来源读取和遗漏索引后的检索；见 RSI、Calc、文献报告。 |
| A05 | 部分验证：项目方法读取、模板修订、实际物化及本地准备测试已有证据；完整 VASP 设计—准备—排障 agent 链未运行。 |
| A06 | 合成文献链已验证：实际获取主文/补充 artifact、笔记、引用报告及单段引言；未覆盖真实 Zotero、完整 DOCX 和多段交互。 |
| A07–A12、A14 | RSI 报告记录真实隔离 Git 操作、三次后台 agent 的来源纠正、合并/改名、用户改动保留、主动更新和经验复用；输入及安装快照为合成样本。 |
| A13 | 未验证当前实现：迁移脚本已撤下，无脚本 setup 流程的实际迁移、续做与回退仍待 D08。历史实验仅保留开发记录。 |
| A15 | 用户已移出本次必做范围。此前 Calc 解包后实际消费、Paper/Incubator 本地包检查可引用；不宣称已完成四插件统一解包运行。 |

以上逐项保留程序证据、实际 agent 行为和未验证内容的差异，不把存在性检查当成运行通过。

## 已有回归及限制

前序报告保存 Calc 75 passed / 2 skipped、Paper 242 passed，以及 Paper/Incubator/写作工作区联合 250 passed；这些运行范围相互重叠，不累加成总测试数，且不是当前末次修改后的全量重跑。两个 live Codex 评测未开启。此前 Calc 解包运行 56 passed；D09 未重复执行。

未验证真实集群、真实 Zotero 写入、远程迁移、外部 TeX 编译和全部专业工具运行。没有安装、发布或修改真实研究项目。本轮范围内无已知未处理集成失败；D08 与以上行为覆盖缺口仍如实保留，整个 Spec 未置 completed。
