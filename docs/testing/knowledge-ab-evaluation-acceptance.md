# 知识 A/B 收录评测实施验收

日期：2026-10-27
依据：[正式 Spec](../specs/knowledge-ab-evaluation.md)

## 实施结果

- `calc-rsi` 对每个项目知识候选包先核验来源、在隔离副本形成 A/B 案例并由独立 C 匿名评分；通过后才应用到正式知识。必要的文件隔离或工具权限不可用时暂缓，不绕过门槛。
- `knowledge_ab.py` 提供 `prepare`、`run`、`packet`、`decide`、`apply`：冻结并校验 A/B 快照及派生索引，隔离运行命令，生成去身份评审包，汇总评分与成本，并在应用时核对已提交的评测记录和项目基线。
- `local_revision.py` 新增独立 `evaluation` 范围。评测记录先提交；通过后重新取 `knowledge` 基线，应用并提交知识。原有暂存、重叠变更和中断恢复保护继续使用。
- `calc-setup` 项目结构加入 `.research/knowledge-evaluations/`。评测记录不进入知识索引、A/B 快照或插件初始资料包。`calc-rsi` 契约、项目知识设计、ADR-0023、根 `CONTEXT.md`、旧开发 Spec 及初始维护知识已同步新门槛。

## 验收证据

| 要求 | 已验证证据 |
|---|---|
| A/B 仅因候选包及派生索引不同 | 新建、删除、执行权限和索引发现性夹具；`prepare` 保存文件哈希与模式，并拒绝范围外候选和链接。 |
| A/B、C 文件隔离 | bubblewrap 假代理夹具证明 A 看不到 B 和项目评测记录，C 只读匿名包；匿名包支持单文件和多文件交付。缺少隔离工具时命令报错。 |
| 评分、诊断、复跑及不确定性 | 夹具覆盖直接改善、迁移或反例退化、低置信度、接近分数的二次复跑、未命中诊断单列、核心案例无法评分、运行条件偏差及模型条件不一致；缺少可见轨迹或交付物不能作收录决定。 |
| 收录和本地 Git | 端到端夹具验证评测记录提交先于知识提交，且用户暂存保留；暂缓只提交记录；项目文件在评测后被修改时 `apply` 拒绝覆盖。 |
| 发布包和边界 | Calc 插件包测试覆盖新脚本与参考文档，拒绝项目评测记录进入包；初始资料包合成后端和打包往返检查通过。受测流程没有提交材料计算或远程推送，候选路径不能修改 RQ/Spec/Run。 |

末次检查：

```text
pytest -q plugins/calc-project/skills/calc-rsi/tests plugins/calc-project/skills/calc-setup/tests plugins/calc-project/tests/test_package.py
python tools/check_project_knowledge_seed_package.py
git diff --check
python -m py_compile plugins/calc-project/skills/calc-rsi/scripts/knowledge_ab.py plugins/calc-project/skills/calc-rsi/scripts/local_revision.py plugins/calc-project/skills/calc-setup/scripts/research_library.py
```

上述检查在 2026-10-27 分别得到 63 passed、55 passed 且打包往返通过、无 diff 格式错误、Python 编译通过；新增和修改的 Markdown 链接也已核对。未使用真实材料计算、远程集群或用户研究项目，也未安装或发布插件。

## 验证边界

本次用固定假代理和受控文件夹具验证机制；没有启动真实 Codex A/B/C 会话，也不声称模型在真实科学任务上的改善。实际使用前，`calc-rsi` 须确认 agent 运行时的文件隔离、模型和工具条件一致，并关闭新材料计算与远程作业提交能力；任一条件不满足时保留候选并暂缓收录。既有项目知识库开发 Spec 的 D08 迁移验收仍独立进行。
