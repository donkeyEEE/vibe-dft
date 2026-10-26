# 全 skill 归属与消费计划

复核日期：2026-10-26。启动时覆盖 27 个活动入口；D04 新增 calc-rsi 后覆盖 28 个。
这是迁移实施的职责划分，具体迁出文件见 content-map.md 和 asset-map.tsv。
索引/manifest 及自带工具不能只删除条目：各入口在 D05–D07 改接后才移除旧知识正文。

2026-10-26 最新调整：写作方法、模板与图件素材已迁回 9 个所属 skill；项目库仅保留 domain-research 的 `research-writing.md`，并允许用户项目补充材料。下表反映当前归属；逐项迁回映射见 [writing-materials-return.json](writing-materials-return.json)。

| Skill | 项目内容 | 插件保留及改接 seam |
|---|---|---|
| ask-lyz | 无独立知识文件迁出 | 使用说明、工作流路由与只读进度查询保留；更新项目目录说明 |
| calc-setup | 单一初始库 owning skill | 结构、选择、补充/冲突、来源记录、索引工具及按项目实施的迁移流程；所有资源解析相对安装包 |
| calc-rsi | 知识整理方法及使用反馈进入 knowledge | 来源判断、后台交接、索引 CLI、精确本地提交和主动更新协议；不修改 skill 本身 |
| calc-rq | 使用项目研究推理资料 | RQ 字段、接受决策和编号职责；项目内统一 RQ 位置，不复制方法正文 |
| calc-to-spec | backend 方法、参数含义、可比性及诊断知识 | Spec 模板、交互模式、发布/替换与科学承诺契约保留；backend 设计参考拆分方法与协议 |
| domain-research | research-reasoning、research-writing、research-context 中通用研究概念 | 项目/RQ 上下文归属及研究权威协议保留；科学知识和写作方法分别引用项目资料 |
| calc-execute | backend 操作知识、计算模板、绘图与轻量结果打包脚本 | Run 准备/状态、失败路由、远程提交、指纹、探测和 monitor 是工具契约；项目模板真实渲染与 staging 引用必须同步改接 |
| calc-review | 共用项目方法资料，不另设方法副本 | prepared 精确快照、只读评审、各 backend 输入/产物字段和门禁要求保留 |
| calc-ssh | 不迁走同步实现 | 配置 schema、validate/inspect/plan、输入状态与数据边界留插件；通用操作经验可进入项目，实际路径按新配置改接 |
| calc-issue | 从 Issue 提炼的可复用经验可交 calc-rsi | 问题记录格式、编号、关联和调查状态保留；改接 .research/ISSUES，不将调查历史当知识正文迁出 |
| calc-report | domain-research 写作指南及用户项目补充资料 | 报告生成/来源追溯及数据副本职责保留；实际报告进入 outputs |
| show-cot | 无独立资料迁出 | 从 RQ/Spec 派生的只读视图；路径更新，保持状态权威 |
| get-zotero | PDF/OCR 阅读方法与使用排障经验 | API、写入授权、stdout manifest、附件清单、路径映射和 artifact 契约保留；scripts 不迁出 |
| liteparse | 选择解析器、OCR 和格式处理/性能经验 | Python/CLI API、JSON 字段及 batch wrapper 的参数/返回接口保留；SKILL 内示例与工具知识拆分，不迁走自带 wrapper |
| get-notes | 可使用项目研究知识及用户补充资料 | 研究笔记模板恢复 skill references；artifact 验证、附件覆盖及交付契约保留；结果存 outputs |
| citation-validator | 可使用用户项目补充资料 | 判读方法、等级解释/案例与固定报告契约均留 skill；manifest 读取本地方法 |
| literature-review | 数据库检索策略仍在项目 knowledge | 引用格式和综述模板恢复 skill；来源模式、显式调用、Zotero 只读/artifact 与交付要求保留 |
| pr-intro | 可使用研究知识和项目写作补充资料 | 六步论证、事实组织与来源方法恢复 skill；交互、输出及不虚构要求保留 |
| big-paper-helper | 可使用用户项目补充资料 | references/atoms 论证卡片、场景素材及 INDEX 恢复 skill；证据和交付契约保留 |
| prl-figure | 可使用项目实际数据与补充资料 | 图证据、布局/配色、模板、15 张预览与 figures4papers 原生图稿恢复 skill；工具与数据完整性契约保留 |
| yuanzhuo-skill | 无迁出 | **用户明确要求全部保持不变**；包括索引、活动/归档人物、编排协议及依赖。索引指向 archive 的内容仍视为现有运行依赖 |
| log2ob | 当前无需独立资料迁出 | 日期、草稿确认、journal.py 传输及 Obsidian 写入契约保留；不修改真实 vault |
| prl-polishing | 用户补充材料与已确认风格习惯可留项目 | 论证方法、paper-writing 卡、四轴指南及 phrasebank 恢复 skill；outputs 写作工作区与工具保留 |
| nature-response | 可使用项目研究证据及用户补充资料 | 意见分类、回复方法、案例与 3 份 LaTeX 模板恢复 skill；来源、事实与输出契约保留 |
| scholar-evaluation | 可使用项目研究证据及用户补充资料 | 评价框架与 rubric 恢复 skill；calculate_scores 及输入/输出契约保留 |
| paper2ppt | 用户要求保留 PPT 专用方法与素材，不迁出 | 源文件/artifact 所有权、handoff builder、figure_assets、PPT Master 交接协议与工具保留 |
| ppt-master | 用户要求保留全部 PPT 专用方法、模板与视觉素材，不迁出 | 路由/交互、OOXML/SVG schema、compiler、预览/导出和脚本依赖保留；icons 为动态渲染工具依赖，schemas/scaffolds 为工具接口；不能整目录迁走 templates |
| cangjie-skill | 无迁出 | 用户明确要求全部保持不变，包括 legacy |

## 保留项及无边资源

插件顶层 resources 的领域术语和 tracker 字段/维护规则属于多入口共享协议，保留并调整新项目路径。
所有 owning-skill scripts 默认先按工具契约审阅；Calc 的项目绘图/打包脚本为明确例外，详见 asset-map.tsv。
测试、evals、maintenance、发布脚本、许可证和来源账本是开发或工具依赖，保留原职责，不初始化为研究知识。

静态消费边不足以覆盖动态使用。literature-review 仍有 assets/review_template.md 及搜索/格式化脚本，当前入口不要求调用它们：模板现已恢复所属 skill；脚本保持现有工具，后续不凭目录存在重新激活旧流程。
PPT icons 由 scripts/resource_paths.py 的 global_icons_dir 和 project-first lookup 消费；PPT templates 的四个 index 是流程 discovery 输入，图表由 chart_recall/config 读取。项目可适配 workspace 与工具 schema/图标库必须分开处理。
prl-figure assets 的图稿与预览已恢复原生目录和相对依赖，不再由项目初始库 ZIP 分发；预览非科学证据。

## 实施验证责任

D02 按本表及逐文件映射建立单一初始库并检查来源、依赖与内容；D03 处理选择依赖和恢复。
D05–D07 必须同时更新正文、manifest、渲染/读取脚本及发布包；D09 核对集成一致性并汇总已有实际消费证据；按用户缩减后的范围，不补跑全部运行场景，静态清单不证明运行改接完成。

用户后续调整优先于上文早期迁移建议：PPT 素材均由所属 skill 保存和消费；已生成的源端迁出副本已撤回。随后用户进一步要求非 domain-research 写作资料全部迁回，非 PPT 写作卡与科研图稿现在也由所属 skill 保存。
