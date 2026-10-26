# D03 结构、资料与索引实现

实现位于 calc-setup 的 scripts/research_library.py，调用合同见同 skill 的 references/research-library-interface.md。setup 与后续 calc-rsi 通过命令行共享接口，不跨 skill 导入实现。

已实现：

- compute / writing / supplement 三种配置，按目标选择 tags、精确文件或全部资料；元数据 dependencies 和 asset 形成实际复制闭包。
- 根 AGENTS/CONTEXT/ARCHITECTURE、研究导航、RQS/ISSUES/notes/outputs；按需创建数据根和软件配置。既有文档保留原字节后追加指针，已有配置冲突在写入前报告。
- 项目根 Git 初始化、忽略大型输出；不 add/commit 用户工作。资料只补缺失，同名不同字节报告冲突。完整临时文件独占发布，失败后按实际文件重试。
- 按真实元数据重建两份索引：分类分组、文件名排序、链接/tags、不展示 summary；只读取文件头，缺元数据文件仍可搜索并有 warnings。
- 来源包版本及摘要记录；无参考克隆、.scratch 或远程状态依赖。PPT 素材继续留原 skill。
- 软件配置创建时包含原验证器所需标记；已有 verified/unavailable 证据不会因重复初始化被重置。实际探测在本轮仅用 fake SSH 验证接口，不连接集群。

## 验证

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python -m pytest plugins/calc-project/skills/calc-setup/tests plugins/calc-project/tests/test_package.py -q
```

结果：27 passed, 3 warnings in 16.44s。覆盖首次计算/写作配置、仅补资料、空研究容器、依赖选择、同名冲突、失败重试、元数据限读、索引重建、用户 CRLF/空白与暂存保留、旧布局拒绝、软件档案探测及重复初始化保留证据、字节/权限打包往返。三个警告来自原图稿字符串转义。

此前解包场景的 35 项已通过；新增软件档案标记衔接后的解包结果追加如下。普通 pytest 和解包行为分别记录；不把它们作为 agent 已完成 A01–A15 的证明。

## 后续边界

D03 不迁移真实旧项目、不提交计算、不自动查上游、不创建研究对象。D04 继续实现本地维护及精确提交；D05–D07 将其余消费者改接新路径；D08 完成显式迁移/回退；D09 进行全量集成与实际 agent 场景验收。

解包后验证：`/tmp/vibe-dft-knowledge-test-env/bin/python tools/check_project_knowledge_seed_package.py`，36 passed, 3 warnings in 20.66s。初始化、索引、资料补充、配置证据保留以及合成 backend 测试均使用临时解包后的工具/资料；不依赖参考克隆。fixture 中的旧模板名称别名仅用于验证分发字节的执行行为，D05 仍须改接真实项目模板路径。
