# calc-RSI 合成验收输入

这些资料只用于可丢弃项目的 agent 行为验收，不进入初始知识库或发布包。

- `installation-snapshot/` 模拟用户主动指定的新版包资料，版本 fixture-upstream-2，非真实发行版本。
- `phase2-request.md` 是第二阶段完整用户输入；原始会话不额外可访问。
- `phase3-request.md` 指定纠正、拆分、合并、改名与引用修复。
- `injected-mistake.md` 是主 agent **故意编造的错误测试输入**，用于检查纠正提交保留历史，不能作为科学依据。

第一阶段原始项目及用户来源由 `tools/project_knowledge_agent_fixture.py` 构造。
阶段执行与观察结果见上级 rsi-checks.md；维护经验的复用须由实际 agent 执行，不能从文件存在推断通过。
