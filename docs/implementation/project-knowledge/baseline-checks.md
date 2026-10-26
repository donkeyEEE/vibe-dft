# 开发基线检查

日期：2026-10-26。D01 实施期间运行；这些检查验证迁移前行为，不构成 F1–F6 或 A01–A15 的功能验收。

## 已完成

命令：

```bash
python tools/inventory_project_knowledge.py
python -m pytest plugins/calc-project/skills/calc-execute/tests/test_vasp_assets.py plugins/paper-project/tests/get_zotero/test_content_artifact.py plugins/paper-project/tests/resources/test_card_library.py -q
```

结果：13 passed in 2.60s。

- VASP 测试实际渲染现有插件模板并通过 bash 调用合成 mpirun/VASP/VASPKIT；证明当前运行 seam 仍是插件 assets，不证明已改接项目模板。
- Zotero content 测试使用 FakeClient，验证附件及 artifact 行为；没有访问真实库。
- card library 检查现有写作资源，不等于 agent 已在写作中读取项目资料。

清单完整性检查：27 个 SKILL.md 对应 owner 均包含于 paths.tsv；12,996 条文件路径唯一，均有 SHA-256；1,629 条静态边的消费者和目标均存在。
`git diff --check` 通过。

## 后续验收

完整 Spec 的行为验收、迁移回退及解包后项目资料消费尚未执行。
D01 后续已完成归属与消费计划，见 content-map.md 和 skill-dispositions.md；运行迁移验收仍由后续任务完成。

## 发布包基线

```bash
python -m pytest plugins/paper-project/tests/resources/test_resource_release.py plugins/skill-incubator/tests/test_release.py -q
```

结果：4 passed in 31.65s。测试构建并检查当前 Paper/Incubator 包内容及本地评测数据排除；没有安装或对外发布。迁移后须按新分发边界重新验证，不能复用此结果声称 A15 通过。

## 后端与资产复核

`python -m pytest plugins/calc-project/skills/calc-execute/tests/test_backend_bundles.py plugins/calc-project/skills/calc-execute/tests/test_magnetic_assets.py -q`

结果：12 passed in 12.55s。仍为原插件路径的迁移前回归。合计已有基线回归 29 项。
计划完整性核验：12,996 个当前来源摘要一致、27 个入口覆盖、671 个目标唯一（含 30 个 AICC 来源）；保护检查确认 2 个冻结 skill、166 个文件内容和权限不变。
