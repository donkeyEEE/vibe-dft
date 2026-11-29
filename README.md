# vibe-dft-auto

这个仓库维护科研计算、学术写作、项目日志和软件工程相关的 Codex 插件。各插件可独立安装，各自的 skill、脚本、模板和参考资料放在 `plugins/<plugin-name>/` 下。插件市场名称仍是 `vibe-dft`。

## 插件

| 插件 | 用途 | 常见工作 |
| --- | --- | --- |
| [calc-project](plugins/calc-project/) | 科研计算的 RQ、术语、Spec、执行和作业监控 | 配置项目、维护 RQ 上下文、设计 Spec、推进 Run、监控 PBS 作业、提交前评审 |
| [paper-project](plugins/paper-project/) | 文献证据和学术写作 | 整理文献、核查引用、写作与制作科学图件 |
| [osm-project](plugins/osm-project/) | Obsidian 项目日志 | 将当前会话的进展整理为项目日志 |
| [skill-incubator](plugins/skill-incubator/) | 尚未形成独立插件边界的通用 skill | 论文润色、演示文稿与学术评价 |
| [dev-engineering](plugins/dev-engineering/skills/README.md) | 软件工程与一手来源调研 | 设计 Spec、实施、调试、测试与代码审查 |

## 按项目固定技能版本

2.1.1 发行包包含五个插件，使用 nature-academic-search 替换 literature-review，新增 dev-engineering（含原 dev-productivity 的七个协作技能）。2.1.1 为公开发行版本。

首次安装使用 [2.1.1 整套发行包](releases/vibe-dft-2.1.1.tar.gz) 和 Python 3.11.4 或更新版本。将包下载到当前目录，提取其中的安装器即可安装用户级入口。

```bash
archive="$PWD/vibe-dft-2.1.1.tar.gz"
installer="plugins/calc-project/skills/calc-setup/scripts/install_skills.py"
tar -xOzf "$archive" "$installer" | python3 - --source "$archive" --user-setup
```

如果已安装较旧的用户级 `calc-setup`，先将 `~/.agents/skills/vibe-dft-setup/` 移出技能扫描目录作备份，再运行上述安装命令；旧版安装器不会覆盖已有入口。

新开对话后可直接说“用 calc-setup 按 2.1.1 初始化这个项目”。如需离线安装，提供本地发行包路径。也可用以下命令预览，确认后加 `--apply` 执行。

```bash
python3 ~/.agents/skills/vibe-dft-setup/calc-project/skills/calc-setup/scripts/initialize_project.py --project /path/to/project --version 2.1.1 --source "$archive"
```

省略 `--source` 即从对应的 `v<版本号>` 标签下载公开发行包；也可以通过 `--source` 使用本地发行包。用户级 setup 随选定版本切换。再次初始化默认沿用项目版本。已经安装早期 2.1.1 包的项目需按下方的备份与重装方式刷新，以使用合并后的工程技能及最新安装导航。

在项目中新开对话，使用 `$calc-project:calc-execute`、`$paper-project:nature-academic-search` 等名称调用。
项目副本位于 `.agents/skills/vibe-dft/`，其中 `versions.json` 记录整套发行号和包内各插件的版本。
可以移动整个项目或移除安装来源。重复初始化沿用项目现有文件。升级时将该目录
移到技能扫描目录之外作备份，再从指定发行版安装；回退时放回原副本。
安装、版本管理和插件冲突的使用说明可咨询 `$calc-project:ask-lyz`。
从全局插件安装迁移时，calc-setup 会检查仍启用的同名用户级插件（包括原 dev-productivity），并提醒停用后新开对话，以免选择到全局版本；不会自动修改配置或删除缓存。

日常开发修改 `plugins/` 下的源码。定版时运行 `python3 tools/build_skill_release.py <版本号>`，将当前工作树中的配套插件保存到 `releases/`。每个版本号对应一份固定安装包。

## Skills

各技能的上游、方法参考和本地演变见[技能参考来源](docs/skill-sources.md)。

每个插件的 `skills/*/SKILL.md` 构成其 skill 列表。下表链接到各 skill 的说明文件。仅限显式调用的 skill 会在 `agents/openai.yaml` 中关闭自动选择。

### calc-project

| Skill | 用途 |
| --- | --- |
| [ask-lyz](plugins/calc-project/skills/ask-lyz/SKILL.md) | 显式辅助入口，解释插件术语、核心流程和 Tracker 等用法，推荐工作接口或查询进度。 |
| [calc-rsi](plugins/calc-project/skills/calc-rsi/SKILL.md) | 依据来源整理项目知识与写作素材，刷新索引并保存本地修订。 |
| [calc-setup](plugins/calc-project/skills/calc-setup/SKILL.md) | 初始化或维护项目结构、RQ配置、数据边界和集群配置。 |
| [calc-rq](plugins/calc-project/skills/calc-rq/SKILL.md) | 建立和推进研究问题（RQ），记录已接受决策。 |
| [domain-research](plugins/calc-project/skills/domain-research/SKILL.md) | 在研究讨论、设计、结果解释和汇报中分析物理因果链与计算取舍，对齐术语、维护 `RQ-CONTEXT.md` 并改善表达。 |
| [calc-to-spec](plugins/calc-project/skills/calc-to-spec/SKILL.md) | 在本次自动或协作模式下渐进发布完整的单份 Spec，或安全替换当前设计。 |
| [calc-execute](plugins/calc-project/skills/calc-execute/SKILL.md) | 推进已就绪或活动中的 Spec，处理 Run 的准备、评审、提交、跟踪与验收。 |
| [calc-ssh](plugins/calc-project/skills/calc-ssh/SKILL.md) | 检查计算集群上的文件，并预览、上传、下载和恢复文件同步。 |
| [calc-issue](plugins/calc-project/skills/calc-issue/SKILL.md) | 记录执行中值得独立探究的问题，跨 RQ、Spec、Task 关联证据，按编号推进调研。 |
| [calc-report](plugins/calc-project/skills/calc-report/SKILL.md) | 根据 RQ、Spec、Run 与已有结果生成可追溯的阶段或结果汇报。 |
| [calc-review](plugins/calc-project/skills/calc-review/SKILL.md) | 对指定 prepared Run 做瞬时、只读的提交前评审。 |
| [show-cot](plugins/calc-project/skills/show-cot/SKILL.md) | 显式、只读地展示计算归属树（COT）；直接调用时可在确认后生成 HTML 进展报告，执行交接时可自主生成。 |

Calc Project 按 `RQ → Spec → Task → Run` 组织计算工作：

```text
RQ ─────────────▶ Spec ─────────────▶ Task ─────────────▶ Run
研究问题           已发布科学设计       可执行工作单元       一次具体执行尝试
  │                  │                   │                   │
calc-rq          calc-to-spec        calc-execute        calc-execute
```

- **RQ（研究问题）**：记录一条研究主线中的问题、边界、成功标准和已接受决策。一个 RQ 可以有多份 Spec，各自服务连贯的研究目标。
- **Spec（计算规范）**：围绕一个连贯研究目标组织科学设计，定义任务依赖，并记录任务目的、条件、验收规则、状态、Run 和闭合结论。
- **Task（计算任务）**：Spec 中服务研究目标的可执行工作单元。父 Spec 管理它的身份、目的、依赖、条件和验收标准。
- **Run（运行）**：一个 Task 的一次具体执行尝试。Run 在独立目录中保存实际输入、输出和日志。每次验证与评审固定当时的输入快照；新的尝试使用新的 Run 编号，符合条件的当前 Run 可原地纠正。
- **Progress Record（进度记录）**：每个 RQ 目录下的 `tracker.json`，随该 RQ 及其 Spec、Task、Run 状态变化直接维护。项目 COT 按需汇总各份记录；RQ.md 和 Spec 仍是权威记录。

通常先用 `calc-setup` 建立项目根目录、数据根、RQ配置和集群配置，然后推进 RQ、Spec 和 Run：

1. 用 `calc-rq` 建立或推进 RQ，并把用户在访谈中确认的答案写入 RQ 的 `## Decisions`。
2. 每次进入 Spec 新建或替换时，`calc-to-spec` 采用用户本次指定的自动或协作模式；未指定则先询问。它由 `domain-research` 指导物理因果链、证据设计与计算剪枝，围绕连贯研究目标组织并发布可执行的 Spec。后续目标可根据结果逐份发布。
3. 用 `calc-execute` 推进已发布的 Spec：选择可执行的 Task，创建或继续 Run，准备并验证输入，按需评审后自主提交作业，接收结果并处理后续 Task。需要改变科学设计时，交由 `calc-to-spec`。
4. 全部 Task 都已处理且闭合证据充分时，`calc-execute` 自主结束 Spec。需要调整 RQ 时，交由后续 `calc-rq` 流程。

### Calc Project 的自主执行与人工参与

进入已接受 RQ 的 Spec 新建或替换时，用户可选择自动或协作设计，自动是建议的默认选项。选择只用于本次设计，不写入 RQ 或其他持久记录；下一份 Spec 会再次选择，除非用户明确将模式指定给整个连续委托。自动模式下，`calc-to-spec` 可依据证据自主发布或安全替换未结束的 Spec，只在关键科学缺口仍未解决时访谈。协作模式下，先讨论科学设计，再展示当前 Spec 的研究目标、任务、验收、适用的停止规则和替换影响；具体方案获批后才写入。没有答复或批准时不发布。两种模式都逐份发布，无需事先列齐，也都可自行调研设计证据。验证投入按研究目标、物理依据和用户具体要求决定；探索任务可以以取得观察、诊断或比较为完成条件。

用户委托执行选定 Spec 后，`calc-execute` 可以准备和评审 Run，提交、监控和排查作业问题，并通过 `calc-ssh` 同步结果，调整资源或成本，取消过时作业，处理执行产物，并在证据充分时结束 Spec。若委托范围是推进整个 RQ，有依据的下一项判断可继续进入新 Spec。需要修改执行中的科学设计时，`calc-to-spec` 会安全替换当前设计，并保留旧 Run 证据。

若已接受 RQ、项目证据和可靠文献仍不足以解决关键科学问题，agent 会请用户参与判断。修改或重开已结束（`concluded`）的 Spec 需要针对具体变更取得授权。改变 RQ 的已接受决策、超出用户明确边界的行动也需另行处理。设计模式选择本身不授权计算执行。执行过程继续保留安全检查、提交前快照评审和证据记录。

Issue 是执行时达到较高门槛才记录的附加产物，存放于研究主线的 `04-问题排查/`，
使用项目内唯一的 `ISSUE-NNN`；可直接说“推进 ISSUE-001”。状态只有待探究、探究中、
已完成。记录后继续当前 Spec，后续按委托以调研为主；必要验证先形成补充 Spec/Task 的需求，
有设计授权时才交接。问题回答充分且可复用经验已沉淀时完成。经验独立保存和插件知识更新留待后续设计。

想了解插件术语、核心流程或 Tracker 的位置，或不确定该用哪个 skill 时，可以使用 `ask-lyz`；它也能查询进度。`calc-execute` 对简单 Run 或已有类似任务经验的 Run 验证后可跳过独立评审，其他 Run 调用 `calc-review` 只读评审。输入、资源或执行环境改变后重新验证，并按情况决定是否评审。直接调用 `calc-review` 不会启动执行，也不会改变 Task、Run 或 Spec 的状态。

```text
$calc-project:calc-setup 为当前目录建立计算项目配置。
$calc-project:calc-rq 为这条研究主线建立 RQ-001。
$calc-project:calc-to-spec 为 RQ-001 当前有依据的下一研究目标设计并发布一份完整 Spec。
$calc-project:calc-execute 推进 SPEC-001 中当前可执行的 Task 和 Run。
```

### paper-project

| Skill | 用途 |
| --- | --- |
| [get-zotero](plugins/paper-project/skills/get-zotero/SKILL.md) | 读取 Zotero 题录及全部文献附件，按用户授权维护元数据、分类、笔记和附件等。 |
| [nature-academic-search](plugins/paper-project/skills/nature-academic-search/SKILL.md) | 多源检索、引文核验、严格他引审计，并按需从 Web 或指定 Zotero 分类整理文献证据。 |
| [liteparse](plugins/paper-project/skills/liteparse/SKILL.md) | 提取 PDF、Office 文档和图片的文字与版面坐标，支持 OCR 和页面渲染。 |
| [citation-validator](plugins/paper-project/skills/citation-validator/SKILL.md) | 检查 Word 稿件中的引用是否支持对应论断，并结合 Zotero 文献评估支持程度。 |
| [pr-intro](plugins/paper-project/skills/pr-intro/SKILL.md) | 撰写或重构以证据为基础的 Physical Review 论文引言。 |
| [big-paper-helper](plugins/paper-project/skills/big-paper-helper/SKILL.md) | 规划、撰写、整合或审查计算材料领域的中文学位论文。 |
| [prl-figure](plugins/paper-project/skills/prl-figure/SKILL.md) | 制作、审查和导出面向投稿的科学图件，组织多面板证据与验证结果。 |
| [yuanzhuo-skill](plugins/paper-project/skills/yuanzhuo-skill/SKILL.md) | 组织人物视角的独立分析、交叉提问与主持式圆桌讨论。 |

### osm-project

| Skill | 用途 |
| --- | --- |
| [log2ob](plugins/osm-project/skills/log2ob/SKILL.md) | 用户显式调用 `$log2ob`，或明确要求记录当前会话时，将项目进展整理为 Obsidian 日志。 |

### skill-incubator

| Skill | 用途 |
| --- | --- |
| [cangjie-skill](plugins/skill-incubator/skills/cangjie-skill/SKILL.md) | Cangjie 资源蒸馏工作流正在重新设计期间的显式入口。 |
| [paper2ppt](plugins/skill-incubator/skills/paper2ppt/SKILL.md) | 将论文、预印本、文章或阅读笔记整理为以证据为主线的中文演示文稿。 |
| [ppt-master](plugins/skill-incubator/skills/ppt-master/SKILL.md) | 创建、填充、重建或增强可编辑的 PPTX 演示文稿。 |
| [prl-polishing](plugins/skill-incubator/skills/prl-polishing/SKILL.md) | 按 PRL 风格润色、重构或翻译科学文本，保留证据边界，不补充未经给出的内容。 |
| [scholar-evaluation](plugins/skill-incubator/skills/scholar-evaluation/SKILL.md) | 用 ScholarEval 框架评价学术工作的问题、方法、分析和写作，并给出可执行的反馈。 |
