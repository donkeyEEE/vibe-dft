# Calc Project 共享资源

`progress-tracker.md` 定义字段、位置和查询权威，`calc-ao` 据此提取查询候选键。`progress-tracker-maintenance.md` 定义更新与重建。
两者由 `calc-setup`、`calc-rq`、`calc-to-spec`、`calc-execute` 和 `show-cot` 消费；
`ask-lyz` 解释对应规则时读取。旧项目迁移属于 `calc-setup` 的 `references/progress-tracker-migration.md`。

`project-context.md` 定义 Calc Project 的共享领域术语。
`calc-rq`、`calc-to-spec`、`calc-execute` 在涉及稳定术语时读取它；
`calc-setup` 将它作为 `domain-modeling` 维护项目上下文的参考，`ask-lyz` 用它解释插件用法。
`domain-research` 涉及插件流程概念时按需读取本资源，不将其定义复制到 RQ 术语清单。
其余活动 skill 在涉及稳定术语或对象边界时按需读取。

各消费者直接声明资源的精确相对路径；本文件仅记录资源归属。

`project-library.md` 是 Calc 各工作流共用的项目资料读取、路径解析与知识/研究权威协议，消费者由各 SKILL.md 精确引用。
