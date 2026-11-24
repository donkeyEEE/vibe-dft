# 项目知识候选包 A/B 评测

用户选择 A/B 测试时使用此协议，适用于项目知识的新建、纠错、合并、删除、项目知识维护方法以及项目自行积累的写作补充材料。候选包可包含必须共同生效的多处编辑；可独立收录的修改分包。科学来源是否支持候选内容先单独核验。A/B 只评价代理使用完整知识快照后的行为，不要求运行或提交新的材料计算。

## 记录和准备

在项目 Git 根先运行 `local_revision.py begin --project-root <project> --scope evaluation`，保留返回的 snapshot。给候选包一个不复用的短标识。把拟新增或替换的项目相对文件放在**项目外**的候选目录中，保留 `.research/knowledge/...`、`.research/writing-materials/...` 等相对路径；删除项写在 JSON 字符串列表中。候选目录只放改动文件。项目知识索引是派生产物，不放进候选包。正式项目知识此时保持旧版。

逐例预先写 `cases.json`，顶层为案例列表。每例包含 `id`、`kind`（`direct`、`transfer`、`counterexample`）、给 A/B 的 `prompt`、`deliverable`、仅供 C 的 `evidence`、`checkpoints`（各项 `name`、`points`，合计 100；直接案例至少一项标 `important: true`）和 `critical_errors`。至少一例直接检验预期变化；按适用性加入迁移和反例，并在记录中解释未加入的理由。题面不包含参考答案或候选知识结论。候选包预期行为变化、来源、案例选择理由和可用既有证据写入记录说明。

运行：

```text
python <calc-rsi>/scripts/knowledge_ab.py prepare \
  --project-root <project> --candidate-root <candidate-outside-project> \
  --cases <cases.json> --record-dir <project>/.research/knowledge-evaluations/<id> \
  --work-root <new-workspace-outside-project> [--deletions <deletions.json>]
```

工具创建 A/B 工作副本，分别重建对应知识索引，并保存候选内容副本、案例、匿名映射和文件校验清单。`.git/`、原始数据根及既有评测记录不进入副本；任务需要的既有计算结果以相同固定附件另给两边。项目副本中的其他文件按原内容保留。准备后核对 `manifest.json` 的两侧差异只来自候选包及其派生索引；记录实际模型、工具、skill、运行参数、预算和固定附件版本。项目有不适合复制的链接或必须依赖动态外部资料时，先制成可比较的固定输入再运行。

## A/B、C 和判断

A、B 从各自副本在全新隔离会话完成同一案例。运行环境须以工具级文件访问限制或独立容器保证每边只能读取自己的副本与同一固定附件；仅将目录放在不同路径不构成隔离。随附 `run` 命令在可用的 bubblewrap 中把指定 A/B 工作副本绑定为唯一可写 `/tmp/workspace`，遮蔽项目、候选和另一侧工作根；C 的 `run` 只绑定独立评审包。它只解决文件隔离，运行前另核对代理工具权限，使远程作业提交及新材料计算不可用。可调用 `codex exec --skip-git-repo-check -C /tmp/workspace` 或同等 agent 命令，固定模型和预算，为每轮创建全新会话；命令的 stdout、stderr、退出码和耗时归档在评测记录。若当前运行环境不能提供或验证隔离及工具限制，保留候选并报告评测条件不可用，不把软性提示当作合格 A/B。两边按正常项目入口自主检索，不透露候选包、改动路径或预期答案。每轮两边各保存一份记录目录内的 trace JSON，包含 `messages`（可见消息）、`tool_calls`（含返回）、`read_paths`（实际读取正文）、`delivery_sha256`、`elapsed_seconds`、`usage`、`model`、`tools` 和 `budget`；内部推理不可访问时不声称取得。主代理保留 `mapping.json`，只把去身份线索的交付物、预设检查点和评分证据交给独立 C。C 的文件权限仅覆盖独立评审包，不接收映射、评测记录或 A/B 工作副本。C 对两个匿名样本独立给出 0–100 分、检查点依据、置信度（`low`／`medium`／`high`）、关键错误和主要争议。

隔离运行入口（`<agent-command>` 可为 Codex CLI 或受控代理替身，提示需只引用 `/tmp/workspace` 内的题面和资料）：

```text
python <calc-rsi>/scripts/knowledge_ab.py run --record-dir <project>/.research/knowledge-evaluations/<id> \
  --role A --timeout-seconds 3600 -- <agent-command>
python <calc-rsi>/scripts/knowledge_ab.py run --record-dir <project>/.research/knowledge-evaluations/<id> \
  --role C --packet-root <review-directory> -- <agent-command>
```

每轮 A/B 交付文件或目录落在各自工作副本后，用 `packet` 生成 C 的独立输入目录；该目录只含 `case.json`、`first/`、`second/`，保留交付物原文件名，不含身份映射。命令同时将匿名交付物归档到评测记录：

```text
python <calc-rsi>/scripts/knowledge_ab.py packet \
  --record-dir <project>/.research/knowledge-evaluations/<id> \
  --case-id <case-id> --round <number> [--kind natural|diagnostic] \
  --a-delivery <A副本内相对路径> --b-delivery <B副本内相对路径> \
  --packet-root <new-review-directory-outside-project>
```

先检查交付物中的身份线索，必要时制作保留原件的匿名副本供 `packet` 使用。只把该目录交给 C；工具对 A/B 的映射留在评测记录中。将 C 的结果、主代理核对的运行条件及对应 trace 路径写成记录目录 `judge.json` 列表。每一项为一个案例的一轮：

```json
{"case_id":"case-1","round":1,"kind":"natural","conditions_equal":true,
 "important_advantage":"second","important_checkpoint":"科学判断","material_regression":null,
 "first":{"score":55,"confidence":"high","basis":"检查点与证据","checks":[{"name":"科学判断","awarded":55,"basis":"既有结果"}],"trace":"traces/case-1/natural-1/first.json"},
 "second":{"score":90,"confidence":"high","basis":"检查点与证据","checks":[{"name":"科学判断","awarded":90,"basis":"既有结果"}],"trace":"traces/case-1/natural-1/second.json"}}
```

`first`／`second` 是匿名样本标签，不代表 A/B；每侧 `checks` 须逐项对应预设检查点，得分之和等于 `score`，各项说明依据。`important_advantage` 指 C 认为在预设重要检查点上有实质优势的一侧，不能仅由总分推断。`material_regression` 指 C 认定明显退化的一侧；关键错误在该侧写 `critical_error: true`。核心检查点无法判断时写 `unscorable: true` 并说明缺口。运行条件偏差写 `conditions_equal: false`，保存原轮次并成对重跑；诊断复跑写 `kind: diagnostic`，只用于分析知识可发现性。逐例首次有效自然轮分差不超过 10 分时再成对复跑一次；最多保留两轮有效自然结果，不能挑有利轮次。复跑沿用原题面、评分规则和匿名处理。

在记录目录写 `source.json`，包含 `supported` 布尔值及可追溯 `references`。来源核验由 `calc-rsi` 完成，不能只写布尔值而无依据。运行：

```text
python <calc-rsi>/scripts/knowledge_ab.py decide --record-dir <project>/.research/knowledge-evaluations/<id>
```

工具解除匿名映射并写 `decision.json`，结果为 `admit`、`defer` 或 `revise`；平均分仅用于展示。`defer` 包括须复跑、分歧未消、低置信度、无法评分或无可观察改善。`revise` 包括来源不足、关键错误或明显退化。科学分数之外单列成本；仅在案例原评分规则有明确效率检查点时计分。主代理核对自动汇总与 C 的完整理由，保存未命中诊断、例外、成本和最终决定说明。

## 提交与隔离

先用先前的 evaluation snapshot 执行 `preview`，审阅仅本候选记录的提交树，再 `commit` 本地记录，提交说明含候选包标识。通过时重新运行 `begin --scope knowledge`，然后调用 `apply`：它核对评测记录已提交、正式文件仍与 A 基线一致，再把已评测候选和派生索引应用到正式工作树。用新 snapshot `preview`／`commit` 知识修改；提交说明引用候选包标识和评测记录提交。项目已有改动与候选重叠时先协调并重新评测，不直接覆盖；提交内容与原有暂存重叠时按[本地修订接口](local-revision-interface.md)审阅精确版本，保留用户原有暂存意图。暂缓或失败只提交记录，不修改正式知识。

```text
python <calc-rsi>/scripts/knowledge_ab.py apply --project-root <project> \
  --record-dir <project>/.research/knowledge-evaluations/<id>
```

下一轮由未接触验收答案的全新编辑会话修改候选包；只给它问题类别、总体原因和去除评测目录的项目快照。主代理保存具体答案与逐项反馈，不作为修改提示反复提供。新候选包补充未用于指导修改的案例。受测代理的项目快照始终排除 `.research/knowledge-evaluations/`。
