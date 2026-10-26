# D04：知识整理与本地修订

2026-10-26。D04 已实现并完成本阶段验收；D05–D09 仍待整体完成。

## 实现

- 正式入口：`plugins/calc-project/skills/calc-rsi/SKILL.md`，显示 calc-RSI，默认隐式调用。
- 来源支撑、案例条件与必要边界、分歧处理、项目路径、资料索引和原文阅读要求在入口定义。
  RQ/Spec/Issue/Run 继续拥有研究权威，PPT 素材留所属 skill，冻结技能未修改。
- `scripts/local_revision.py` 提供 begin/preview/commit/recover。用独立 Git 索引构造本轮变化，
  分离用户既有工作，保留原暂存意图与工作文件；重叠时审阅精确版本，不盲目提交整文件。
  提交中断保存恢复索引，HEAD 未发布可重试，已发布仅补齐索引；后来出现独立变化则报告冲突。
  使用 Git plumbing，遵从签名设置；项目 hooks/验证由 agent 按项目要求在提交前执行，工具不代跑 hooks。
- 共享索引通过 calc-setup CLI 调用，无 sibling Python 实现导入。包清单、roster 和根导航已加入 calc-rsi。
- 单一初始库新增知识维护方法，215 份逻辑资料、240 个可追溯分发文件；新增来源标为工作区确认设计版本。
- 回归发现初始化文档缺少旧有进度记录契约，已补回生成的 ARCHITECTURE/AGENTS 精确指针和规则，保留派生记录的权威边界。

## 程序验证

```bash
python -m pytest plugins/calc-project/skills/calc-rsi/tests -q
```

13 passed in 5.77s：真实隔离 Git 仓库中验证同文件已有暂存/未暂存、无关暂存/未跟踪、
空仓库首次维护、无变化、纠正历史、文件删除/新增/权限、保守冲突与精确版本、HEAD/分支/index 竞争、
他人索引锁、发布中断恢复及后续用户暂存保护、CRLF 属性、符号链接、索引标志、detached linked worktree。

setup、calc-rsi 和插件级联合回归为 43 passed、1 failed；失败是新增项目根指针在插件文档中未置于代码示例，
被路径检查正确识别为不存在的包内链接。已改成代码示例，随后
`python -m pytest plugins/calc-project/tests/test_paths.py plugins/calc-project/tests/test_show_cot.py -q`：2 passed。
进度契约补回后 setup 行为与 show-cot 契约定向检查为 15 passed。

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python tools/check_project_knowledge_seed_package.py
```

36 passed, 3 warnings in 22.17s；打包解包后的初始资料运行通过。
该入口仍以旧 fixture 名称给临时后端样本提供别名，不能代替 D05 的项目资产实际消费。
3 个警告来自原科研图稿字符串转义；外部 TeX 排版和 LaTeX 模板编译未验证。

## 实际 agent 验收

依据 calc-rsi 明确的后台流程，以三次独立子 agent 执行同一可丢弃项目的整理。
每次交接明确项目、完整可访问来源、目标、约束，以及独占编辑/提交责任。
这是实际文件读取与本地 Git 操作，输入科学说明和安装包快照是显式合成样本，不冒充真实文献或发布包。

| 场景 | 实际观察 |
|---|---|
| A07/A08 | agent 读取用户完整推导，纠正“常数能量平移改变力”；不要求新增计算，不将 A 模型/300 eV 机械写为前提。 |
| A09/A10 | 第一次后台即时整理、第二次阶段检查及无改进结束；用户同文件暂存/未暂存和无关工作均保留。 |
| A11 | 合并漏索引的重复资料、修复引用；第三次拆分时间依赖主题、改名导航、合并错误短文并刷新索引。 |
| A11 纠正历史 | 主 agent 主动注入测试错误提交，后台 agent 依据完整来源创建新的纠正提交，原错误仍为直接父提交。 |
| A12 | 主动指定安装包快照后，catalog 和原文实际读取，supplement 预览报告同名冲突；依据来源整合、保留本地推导和旧来源并记录新包版本/摘要。 |
| A14 | 第一次读取既有维护方法并记录实际检索反馈；第二、三次独立 agent 再次检索和读取该经验，并明确说明如何用于本轮整理。 |

三次 agent 的读取/判断/命令/限制：[phase1](rsi-agent-evidence/agent-phase1.json)、
[phase2](rsi-agent-evidence/agent-phase2.json)、[phase3](rsi-agent-evidence/agent-phase3.json)。
主 agent 独立检查和提交链：[independent-checks.json](rsi-agent-evidence/independent-checks.json)；
实际变化保留为 [首次整理](rsi-agent-evidence/commit-1.patch)、[更新整合](rsi-agent-evidence/commit-2.patch)、
[故意注入的合成错误](rsi-agent-evidence/commit-3.patch)、[纠正与重组](rsi-agent-evidence/commit-4.patch)。

独立检查逐一对比原暂存补丁语义（忽略因新 HEAD 改变的 blob ID）、未暂存用户笔记、
无关暂存与未跟踪内容、RQ/Spec SHA-256、提交路径白名单及纠正提交的父链。
资料中的力推导和边界由主 agent 对照实际原文审阅；不是以关键词存在性代替判断。
第二次明确未访问完整原始会话，未将可用摘要当作读过原文的证明。

输入构造：`python tools/project_knowledge_agent_fixture.py`；第一阶段结束后使用
`--prepare-update <project>`，第二阶段结束后使用 `--inject-corrective-case <project>`。
更新和错误注入样本见 [rsi-fixtures](rsi-fixtures/README.md)。
阶段操作由实际 agent 完成，脚本不会把期望输出自动写成验收结果。
归档及独立检查：`python tools/capture_project_knowledge_rsi_acceptance.py --project-root <project>`。

合成用户请求的 notes 特意保持原来未跟踪状态。单独导出知识提交不能携带这些未跟踪来源，
应同时带上版本库中的 fixture 输入。没有连接集群、操作真实 Zotero、检查远程上游或发布插件。
以上只关闭 D04，不宣称完整 A01–A15 或四插件改接已完成。
