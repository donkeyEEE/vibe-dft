# VD 技能参考来源

覆盖当前五个插件的技能。上游链接指向可辨认的技能或项目；仅能确认本地沿革的条目列出仓库记录。工具依赖和方法参考单独说明。

## calc-project

| 技能 | 参考来源与沿革 |
| --- | --- |
| [ask-lyz](../plugins/calc-project/skills/ask-lyz/SKILL.md) | Calc Project 使用导航，前身为 ask-dnk。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [calc-execute](../plugins/calc-project/skills/calc-execute/SKILL.md) | VD 的 Spec、Task、Run 执行模型。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [calc-issue](../plugins/calc-project/skills/calc-issue/SKILL.md) | VD 的执行衍生 Issue 与调研流程。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/5aeeec155adceb03e3f96d0ba6081c1a089e6ef2) |
| [calc-report](../plugins/calc-project/skills/calc-report/SKILL.md) | VD 的计算汇报流程。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/0362bc66f4f8795e3a886f1618bed887cef28c35) |
| [calc-review](../plugins/calc-project/skills/calc-review/SKILL.md) | VD 的 prepared Run 只读评审。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [calc-rq](../plugins/calc-project/skills/calc-rq/SKILL.md) | VD 的 RQ 接口和项目级研究问题记录。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [calc-rsi](../plugins/calc-project/skills/calc-rsi/SKILL.md) | VD 的项目知识整理与本地修订流程。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/d5a75f920717461d296f0286d86eda0245d33db5) |
| [calc-setup](../plugins/calc-project/skills/calc-setup/SKILL.md) | VD 的项目初始化与技能安装流程。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [calc-ssh](../plugins/calc-project/skills/calc-ssh/SKILL.md) | 从 VD 的计算执行流程抽出的 SSH 传输接口。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/8c2982c6584951df0834e689484064e675ca9758) |
| [calc-to-spec](../plugins/calc-project/skills/calc-to-spec/SKILL.md) | VD 的 RQ → Spec 设计流程。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/c21f0b40ec3e9eb32e0ec076b2aa7a34673ef7bb) |
| [domain-research](../plugins/calc-project/skills/domain-research/SKILL.md) | VD 的[物理因果链与计算剪枝](research-thinking.md)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/d98eb2eefce933a91352907e60afce62046297a2) |
| [show-cot](../plugins/calc-project/skills/show-cot/SKILL.md) | VD 根据 RQ、Spec、Run 记录派生的计算归属树。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/db73bcb07ee89695ae7dee22d0674fc8290a3df3) |

## paper-project

| 技能 | 参考来源与沿革 |
| --- | --- |
| [big-paper-helper](../plugins/paper-project/skills/big-paper-helper/SKILL.md) | Paper Project 的材料计算博士论文工作流，参考项目整理的学位论文写作材料。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [citation-validator](../plugins/paper-project/skills/citation-validator/SKILL.md) | 技能署名 Paper Project。引用支撑程度由段落和文献正文共同判断。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [get-zotero](../plugins/paper-project/skills/get-zotero/SKILL.md) | 从 Paper Project 的 zo2notes 拆出；后续扩充见 [Zotero 授权设计](adr/0022-extend-get-zotero-with-authorized-writes.md)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/0d55d0f39114f00797d39ca53d519221baee1a3d) |
| [liteparse](../plugins/paper-project/skills/liteparse/SKILL.md) | 技能署名 K-Dense Inc.；所封装的解析工具来自 [run-llama/liteparse](https://github.com/run-llama/liteparse)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [nature-academic-search](../plugins/paper-project/skills/nature-academic-search/SKILL.md) | [nature-skills / nature-academic-search](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-academic-search)，以本项目已有副本为导入基线，VD 增补 Calc 交接和 Zotero 综述取证。 |
| [pr-intro](../plugins/paper-project/skills/pr-intro/SKILL.md) | VD 的 Physical Review 引言工作流，参考项目整理的引言样本与[遮蔽续写评估设计](adr/0008-keep-pr-intro-optimization-with-its-owning-skill.md)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/b6ec8526d64fe4132a354623d9e188d16f43e2f1) |
| [prl-figure](../plugins/paper-project/skills/prl-figure/SKILL.md) | [nature-skills / nature-figure](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-figure) 的图件工作流，经 Paper Project 改编。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [yuanzhuo-skill](../plugins/paper-project/skills/yuanzhuo-skill/SKILL.md) | Paper Project 的圆桌编排，人物资源采用 [Nuwa](https://github.com/alchaincyf/nuwa-skill) 蒸馏方法。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |

## osm-project

| 技能 | 参考来源与沿革 |
| --- | --- |
| [log2ob](../plugins/osm-project/skills/log2ob/SKILL.md) | 来自 OSM Project 的 Obsidian 项目日志工作流。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |

## skill-incubator

| 技能 | 参考来源与沿革 |
| --- | --- |
| [cangjie-skill](../plugins/skill-incubator/skills/cangjie-skill/SKILL.md) | 源自 [Cangjie Skill](https://cangjie-skill.pages.dev/)；VD 保留重设计期间的显式入口和历史材料。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [paper2ppt](../plugins/skill-incubator/skills/paper2ppt/SKILL.md) | Paper Project 的论文演示适配器，迁入 Incubator；交付关系见[拆分决定](adr/0006-separate-presentation-skills-into-incubator.md)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [ppt-master](../plugins/skill-incubator/skills/ppt-master/SKILL.md) | [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master)，仓库保留了[上游快照清单](../plugins/skill-incubator/scripts/ppt_master_provenance.json)。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [prl-polishing](../plugins/skill-incubator/skills/prl-polishing/SKILL.md) | [nature-skills / nature-polishing](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-polishing)，由 Paper Project 改编为物理论文润色流程后迁入 Incubator。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |
| [scholar-evaluation](../plugins/skill-incubator/skills/scholar-evaluation/SKILL.md) | 技能署名 K-Dense Inc.，评价方法为 ScholarEval。 [仓库沿革](https://github.com/donkeyEEE/vibe-dft/commit/78f304d115ded8be5b50aba29d8dcc21ed669888) |

## dev-engineering

来源为 Matt Pocock 的 engineering 技能，经 Dev Project 适配 Codex；VD 以本机插件版本 `0.1.0+codex.20261013130705` 为基线，对齐下表所链上游提交。

| 技能 | 参考来源与沿革 |
| --- | --- |
| [ask-matt](../plugins/dev-engineering/skills/ask-matt/SKILL.md) | [Matt Pocock / ask-matt](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/ask-matt)。 |
| [code-review](../plugins/dev-engineering/skills/code-review/SKILL.md) | [Matt Pocock / code-review](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/code-review)。 |
| [codebase-design](../plugins/dev-engineering/skills/codebase-design/SKILL.md) | [Matt Pocock / codebase-design](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/codebase-design)。 |
| [diagnosing-bugs](../plugins/dev-engineering/skills/diagnosing-bugs/SKILL.md) | [Matt Pocock / diagnosing-bugs](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/diagnosing-bugs)。 |
| [domain-modeling](../plugins/dev-engineering/skills/domain-modeling/SKILL.md) | [Matt Pocock / domain-modeling](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/domain-modeling)。 |
| [grill-with-docs](../plugins/dev-engineering/skills/grill-with-docs/SKILL.md) | [Matt Pocock / grill-with-docs](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/grill-with-docs)。 |
| [implement](../plugins/dev-engineering/skills/implement/SKILL.md) | [Matt Pocock / implement](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/implement)。 |
| [implement-spec](../plugins/dev-engineering/skills/implement-spec/SKILL.md) | [Matt Pocock / implement-spec](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/implement-spec)。 |
| [improve-codebase-architecture](../plugins/dev-engineering/skills/improve-codebase-architecture/SKILL.md) | [Matt Pocock / improve-codebase-architecture](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/improve-codebase-architecture)。 |
| [pr](../plugins/dev-engineering/skills/pr/SKILL.md) | [Matt Pocock / pr](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/pr)。 PR 摘要图示另参考 [Dex Horthy 的 show-me](../plugins/dev-engineering/skills/pr/CREDITS.md)。 |
| [prototype](../plugins/dev-engineering/skills/prototype/SKILL.md) | [Matt Pocock / prototype](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/prototype)。 |
| [research](../plugins/dev-engineering/skills/research/SKILL.md) | [Matt Pocock / research](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/research)。 |
| [retro](../plugins/dev-engineering/skills/retro/SKILL.md) | [Matt Pocock / retro](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/retro)。 |
| [setup-matt-pocock-skills](../plugins/dev-engineering/skills/setup-matt-pocock-skills/SKILL.md) | [Matt Pocock / setup-matt-pocock-skills](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/setup-matt-pocock-skills)。 |
| [tdd](../plugins/dev-engineering/skills/tdd/SKILL.md) | [Matt Pocock / tdd](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/tdd)。 |
| [to-spec](../plugins/dev-engineering/skills/to-spec/SKILL.md) | [Matt Pocock / to-spec](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/to-spec)。 |
| [to-tickets](../plugins/dev-engineering/skills/to-tickets/SKILL.md) | [Matt Pocock / to-tickets](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/to-tickets)。 |
| [triage](../plugins/dev-engineering/skills/triage/SKILL.md) | [Matt Pocock / triage](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/triage)。 |
| [wayfinder](../plugins/dev-engineering/skills/wayfinder/SKILL.md) | [Matt Pocock / wayfinder](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/wayfinder)。 |
| [wizard](../plugins/dev-engineering/skills/wizard/SKILL.md) | [Matt Pocock / wizard](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18/skills/engineering/wizard)。 |
| [grill-me](../plugins/dev-engineering/skills/grill-me/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [grilling](../plugins/dev-engineering/skills/grilling/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [handoff](../plugins/dev-engineering/skills/handoff/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [teach](../plugins/dev-engineering/skills/teach/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [to-questionnaire](../plugins/dev-engineering/skills/to-questionnaire/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [wait-what](../plugins/dev-engineering/skills/wait-what/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
| [writing-for-agents](../plugins/dev-engineering/skills/writing-for-agents/SKILL.md) | 本地 dev-productivity `0.1.0+codex.20261013130705` 中的 Matt Pocock 技能，整合至 dev-engineering。 |
