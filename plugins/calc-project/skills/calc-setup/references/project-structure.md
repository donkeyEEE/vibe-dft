# 研究项目结构

初始化、重组或维护时读取；写入范围遵循[入口授权](../SKILL.md)。项目路径从本次目标解析，不从插件安装位置推断。

```text
<project-root>/
├── AGENTS.md
├── CONTEXT.md
├── ARCHITECTURE.md
├── .gitignore
├── .research/
│   ├── README.md
│   ├── RQS/
│   ├── ISSUES/
│   ├── knowledge/README.md
│   ├── knowledge-evaluations/       # calc-rsi 可选的候选包 A/B 记录
│   ├── writing-materials/README.md
│   ├── notes/
│   ├── outputs/
│   └── software-profiles.md        # 请求集群配置时
└── 原始数据/                       # 需要计算时
```

ARCHITECTURE.md 定义目录职责、RQ 位置、数据边界及软件配置入口。.research/README.md 只提供导航与使用协议并引用职责，不维护第二份完整定义。AGENTS.md 保留短指针。CONTEXT.md 保存项目共用概念；RQ-CONTEXT.md 按需在对应 RQ 目录建立。初始空项目不创建 RQ、Issue、Spec、Task、Run、tracker 或实际成果。

RQ 在项目内统一编号，存放 `.research/RQS/RQ-NNN-<slug>/`。Issue 在 `.research/ISSUES/` 内统一编号。临时笔记进入 notes，实际研究笔记、分析、图表、报告和稿件进入 outputs。知识/工具经验/项目计算资产和写作方法分别放 knowledge 与 writing-materials，目录平铺、正文自由；科研图稿的多文件示例保留原生资料包。PPT 专用素材由原 skill 保存。`knowledge-evaluations/` 只保存 calc-rsi 的候选包评测记录，不进入知识索引、初始资料库或受测代理快照。

## 配置字段

计算项目的 ARCHITECTURE.md 使用精确章节和字段，不从目录名猜测配置：

```markdown
## Calculation Configuration

Data root: 原始数据/
Tracker adapter: local-markdown
RQ location: .research/RQS/<rq-id>-<slug>/
Software profile: .research/software-profiles.md
```

Software profile 只在实际配置入口建立后出现；未提供具体值时如实记录 unavailable，不声称验证完成。独立文献/写作项目可不配置 Data root，后续需要计算再由本 skill 提出具体配置变更。

## 初始化与维护

[工具接口](research-library-interface.md)提供预览、初次初始化、按主题/精确文件/全部选择、仅补资料和索引重建。重复初始化不覆盖同名不同内容的资料，也不自动检查上游；用户主动要求更新初始资料时提供当前包内容，由 calc-rsi 比较整合。

已有用户文档保留，增加精确指针；已有管理段落不同或已有配置含义不清时报告冲突，先确认具体修改，不把初始化当作目录迁移。已有 RQ/Spec 和历史输入保持身份。旧主线/数据目录的迁移需要明确方案和授权；普通技能发现旧布局时回到本入口，不同时维护旧、新两套写入协议。

项目根 Git 管理根文档和 .research 修订；不以初始化为由提交其他工作。大型 HDF5、WAVECAR、CHGCAR 等计算输出保持服务端/数据边界，不进入 Git。根 `.gitignore` 包含 `/.calc-project/`；派生 .calc-project/ 视图按需生成并忽略，不属于计算项目结构或进度权威。

每个 RQ 的 tracker.json 与 RQ.md 同级，是可重建派生记录。按[字段契约](../../../resources/progress-tracker.md)和[维护契约](../../../resources/progress-tracker-maintenance.md)维护；权威状态变化后及时更新，不能反向用 tracker 改写 RQ/Spec/Run 决策。

## Progress Record Contract

初始化将适用于项目的进度字段和维护规则写入 ARCHITECTURE.md 的同名章节。
AGENTS.md 保留权威记录变化后即时更新所属 RQ 的要求和项目根指针。计算项目另保留由智能体按任务选择文档并通过 calc-ao 显式更新集中库的短指令。只在用户要求添加项目时由 calc-ao 维护 AO Projects 表格。项目的 `.research/ao/research.db` 是可重建的本地派生库，`.research/ao/ontology.local.yaml` 是用户定义的本体扩展，升级时保留。

```markdown
[进度记录契约](ARCHITECTURE.md#progress-record-contract)
```

字段、更新和重建规则不复制到 AGENTS.md。
