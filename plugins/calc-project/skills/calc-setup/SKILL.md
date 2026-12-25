---
name: calc-setup
description: 初始化、补充或维护研究项目的文档结构、项目知识/写作资料、RQ配置、Git 与可选计算环境；支持独立文献和写作项目。
---

# 研究项目配置

## 项目技能安装

完整初始化使用 `python3 <本技能目录>/scripts/initialize_project.py --project <项目根目录>`。用户选定版本时加 `--version <整套版本>`。默认先沿用项目版本，再取用户级 setup 版本。首次安装从对应 Git 标签下载发行包，离线时用 `--source <本地发行包>`。
先预览，阅读输出中的目标版本 setup 说明。检查 `global_plugin_conflicts`：列出仍启用的同名用户级插件（包括已整合的 dev-productivity），建议用户停用后新开对话，以免混用版本；仅存在未启用的缓存不算冲突。若旧版安装器未返回该字段或检查不可用，读取用户级 Codex 配置中的插件启用状态（默认 `~/.codex/config.toml`，或 `CODEX_HOME` 下的配置），按选定发行包的插件名称核对。检查只读，不自动停用、卸载或删除缓存，不影响初始化。按同一方案确认项目文件、知识库选材和技能版本。传入相同参数及 `--apply` 完成初始化。用户级 setup 随所选版本切换并保留；已固定版本的项目使用项目内资料。核对项目文件、资料索引及两份 versions.json 后报告完成。

初始化会将项目技能目录和用户级 setup 目录分别合并到项目 `.agents/skills.json` 和用户的 `~/.gemini/config/skills.json`。预览时说明这两处变化，保留已有目录和过滤规则。使用 Antigravity CLI 时，在项目根目录新开会话，用 `/skills` 核对。

## 项目子代理

用所选发行包内的新版初始化脚本部署。预览时说明 anderson 的路径与动作。计算和写作项目都随包部署小安，独立于 pw。install 表示首次安装，reuse 表示复用，update 表示更新未被修改的旧副本。conflict 时保留本地配置并告知用户具体路径。仅安装用户级 setup 不部署小安。安装后在受信任的项目中新开 Codex 会话使用。

## 流程

1. 解析唯一项目路径，并在存在时读取其 `AGENTS.md`、`CONTEXT.md` 、`ARCHITECTURE.md` 和 `.research/README.md`。
   若目标有歧义，询问用户。
2. 初始化、重组或维护时，读取[项目结构](references/project-structure.md)和
   [项目上下文](../../resources/project-context.md)。需要初始化资料、补充或重建索引时读取
   [研究结构与资料工具接口](references/research-library-interface.md)，按研究目标推荐主题、模板和脚本，
   允许调整或全选。PPT 素材继续由所属 skill 提供。先预览准确路径和新增/冲突项，包括
   `ARCHITECTURE.md` 的 `## Calculation Configuration` 字段。
   发现旧布局或用户要求迁移时，读取[旧项目迁移与恢复](references/project-migration.md)，
   按项目实际内容提出并执行具体方案。
   将项目根 `CONTEXT.md` 纳入文档提案，负责创建基础结构。仅在用户显式指定时使用 `$dev-engineering:domain-modeling` 维护概念。
3. 独立初始化或维护项目时，写入前取得该具体提案的批准。由 `$calc-execute` 为选定 Spec 的
   执行所需配置调用时，在用户明确约束内自主完成变更；保留计算数据，并在变更前比较既有
   项目文档。科学设计变更交由 `$calc-to-spec` 按本次设计模式处理；已闭合 Spec 的修改仍需具体授权。
4. 在本次授权范围内完整初始化调用上述统一入口，仅补充资料调用 `supplement`，或者对已审查的具体文档变更直接维护。
   初始化保留本地修订、补齐依赖及缺失项，记录来源版本并刷新索引；不把重复初始化当作上游更新。
   根 Git 没有配置时建立，排除大型计算输出；不提交用户其他工作。根 `.gitignore` 包含 `/.calc-project/`。
   读取[字段契约](../../resources/progress-tracker.md)和
   [维护契约](../../resources/progress-tracker-maintenance.md)，按项目结构参考维护项目约定，
   为每个已有 RQ 创建或修复其 `tracker.json`；无 RQ 时不创建记录。
   存在旧 `.calc-project/tracker.json` 时读取[迁移步骤](references/progress-tracker-migration.md)。
   报告既有 RQ 与 Spec，保留其权威记录。
   含 AO Lite 的计算项目在完整初始化时通过 项目已安装的 `calc-project/skills/calc-ao/scripts/launch.py` 准备依赖并启动或复用服务。预览中说明首次安装可能联网下载 Python 依赖，已有兼容环境可传 `--ao-python` 指定解释器。初始化不注册项目，不导入历史文档。成功后将 ao_lite.url 原样作为可点击的 Markdown 链接返回当前用户。不要调用系统浏览器。
5. 请求集群配置时，读取[集群软件配置](references/cluster-software-profiles.md)。将已审查的
   项目特定值记录在 `.research/software-profiles.md`；用随附验证器探测每个值，并保留如实的 `verified`
   或 `unavailable` 证据。
6. 对计算项目核对 Data root、Tracker adapter、RQ location；仅已配置集群时核对 Software profile。
   独立写作项目不要求数据根。检查实际资料、依赖、索引与入口，报告新增、保留、冲突、失败和未完成项，
   以及 `git status --short`。中断后按实际文件重试；发现旧布局时先走具体迁移方案，不并行维护两套写入协议。

## 权威范围

此 skill 拥有研究结构、单一初始资料分发、索引接口、根 Git 配置、数据边界、RQ配置、生成的 Agent 指针和维护的
集群/软件配置。它不创建 RQ、Spec、Task 或 Run，不进行数据同步、作业提交或可变
Run 环境验证。

已配置项目可进入 `$calc-rq`。项目配置问题路由回此处；开放式工作流选择路由至 `$ask-lyz`。
