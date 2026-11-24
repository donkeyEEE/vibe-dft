# 本地修订接口

维护开始前使用 owning skill 的 `scripts/local_revision.py`。所有命令显式传入项目 Git 根；
脚本位置按 calc-rsi 的安装目录解析，与当前工作目录及项目所在层级无关。
Python 3 与本地 Git 为运行依赖，不连接远程。项目尚无 Git 时先由 calc-setup 配置。

```text
python <calc-rsi>/scripts/local_revision.py begin --project-root <project>
python <calc-rsi>/scripts/local_revision.py begin --project-root <project> --scope evaluation
python <calc-rsi>/scripts/local_revision.py preview --project-root <project> --snapshot <returned-path>
python <calc-rsi>/scripts/local_revision.py commit --project-root <project> --snapshot <returned-path> --message <reason>
python <calc-rsi>/scripts/local_revision.py recover --project-root <project> --snapshot <returned-path>
```

`begin` 在 `.git/calc-rsi/` 保存本轮开始时的 HEAD、分支、暂存及资料内容快照，返回 JSON `snapshot` 路径。
它保存本地 Git 对象，保持 HEAD、真实索引和工作文件不变。不要在编辑后补造基线。
`preview` 构造候选提交树，返回 `tree`、`paths` 和 `staged_overlaps_preserved`，不移动 HEAD。
用 `git diff <HEAD-or-empty-tree> <tree>` 阅读候选内容，检查来源、引用及本轮范围。
`commit` 自动创建同一候选树的本地提交，返回 `commit`；无变化返回 `commit: null`。
命令正常退出 0，无法完成时输出 JSON `error` 并退出 2；参数语法错误由 argparse 写 stderr。

默认 `knowledge` 范围只允许根 AGENTS.md、CONTEXT.md、ARCHITECTURE.md、`.research/README.md`、
`.research/initial-library-sources.json`、knowledge 和 writing-materials 中的本轮变化进入提交。
`--scope evaluation` 仅在 `begin` 时选择，之后沿用快照中的范围；只允许
`.research/knowledge-evaluations/<候选包标识>/` 下的本轮评测记录进入该次提交。
选择 A/B 评测时，评测记录与通过后的知识修改分别 `begin`、`preview`、`commit`，评测提交后重新获取知识基线；不评测时只使用默认 `knowledge` 范围。
RQ、Issue、Run、临时笔记、研究成果及 skill 源码不在此工具的提交范围内。
项目已有 hook 或验证要求时，先按该项目要求检查候选内容；工具使用 Git plumbing，
不运行 commit hooks。尊重配置的提交签名；身份缺失时仅为此提交使用 calc-RSI 本地身份，
不修改 Git 配置。后台整理的编辑者和提交者使用同一快照。

## 用户已有修改

候选提交在原 HEAD 上组合本轮开始至当前的变化，将本轮前的用户修改排除在外。
真实暂存区随后组合新 HEAD 和用户原有暂存变化；工作文件始终保持原样。
同文件的独立修改可自动合并；重叠行或二进制变化要求提供单独审阅的精确内容：

```text
--commit-version <project-relative-file>=<temporary-file>
--commit-version <project-relative-file>=-
--index-version <project-relative-file>=<temporary-file>
```

`-` 表示本轮删除。显式版本只允许作用于本轮有变化的范围内文件，不得用来夹带旧工作。
候选内容与用户暂存的修改重叠时，默认保留该文件的原暂存版本，并返回
`staged_overlaps_preserved`；它可能表现为相对新 HEAD 的反向差异，应向用户说明。
可以提供已经审阅的 `--index-version` 组合用户暂存与本轮内容，保持用户原来的暂存意图。
HEAD、分支或暂存内容在整理期间改变则拒绝提交，协调实际变化后再继续。
索引锁由其他进程持有时拒绝写入，保留其锁。

两份资料 README 是派生索引；基线无法自动分离时，通过 calc-setup 的索引 CLI 从
**候选提交树中的资料**重建提交版导航。完整工作区导航仍留在工作文件中。
这使尚未首次提交的项目也能只提交本轮资料，而不捎带原有初始库和暂存文件。

## 中断恢复

准备提交后，工具在快照旁保存待发布索引与摘要，再以 compare-and-swap 更新本地 HEAD，
最后发布真实索引。中断时保留快照和恢复索引，不回退 HEAD，不覆盖工作文件。
使用 `recover`：HEAD 未发布则清理准备状态，允许重新 preview/commit；
HEAD 已发布则仅补齐索引。HEAD 或索引后来发生独立变化时停止并报告冲突，
由整理者依据保留的快照协调，不能重置整个工作区。
成功提交或恢复后快照标为已消费，重复 commit 拒绝；纠错从新 begin 开始，形成新的纠正提交。
