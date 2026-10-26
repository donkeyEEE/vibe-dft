# D05：Calc 项目资料消费

2026-10-26。Calc 各入口已按项目资料与新布局改接；完整跨插件与 agent 场景仍由 D09 汇总验收。

## 实际改接

- 多消费者共享 `resources/project-library.md` 定义选定项目根、索引筛选、原文/来源读取、直接文件检索、缺资料继续工作和 Spec 冲突处理。
  各入口精确引用，不依赖项目与安装目录的层级关系。
- RQ 改为项目 `.research/RQS/` 统一编号；Issue 在 `.research/ISSUES/` 统一维护；
  文献/计算实际成果与报告进入 `.research/outputs/`，数据根为 `原始数据/`。
  集群配置读取 ARCHITECTURE 指定的 `.research/software-profiles.md`，同步 schema 和工具保持不变。
- domain-research 的三份通用知识/写作方法只保留 setup 初始库来源，运行时读取项目版本；
  RQ 术语、科学决策归属、确认与表达流程仍由 skill 定义。
- 七份 backend 设计参考拆分为方法入口和 Spec 字段/承诺合同；VASP 参数解释、NAMD 表象/命名方法改读项目资料。
  backend 执行/评审的具名输入、服务端 HDF5、大型数据、不可变交接和冲突路由继续保留。
- 移除 calc-execute 的 19 个迁出模板/脚本旧副本，唯一分发源在 calc-setup 初始库。
  fingerprint、probe、monitor、INCAR 比较器和同步等工具仍与 owning skill 共置。
- `materialize_project_input.py` 接收显式项目根、实际知识文件名、目标 Run 输入和 JSON 替换值，
  返回源/输入 SHA-256；原子新建、相同内容重试、不同旧输入拒绝覆盖，没有安装包模板兜底。
  项目修订影响后续准备，不回写已有 Run。

## 回归

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python -m pytest plugins/calc-project -q --tb=short
```

75 passed, 2 skipped, 3 warnings in 47.32s。
两个跳过是原有需额外开启 live Codex 的研究写作评测，本次未运行，不声称它们通过。
三个警告来自原科研图稿字符串转义；未改写原数据/绘图源以静默它们。

覆盖 setup、RSI、包/roster/路径、monitor、指纹、不可变输入、完整验证、提交摘要拒绝、
VASP/MAE/band/Wannier pre-run、Wannier 窗口及诊断、TB2J/VAMPIRE 模型与结果包、DMFT/NAMD 合同。
测试中的可迁出资产现在由 setup CLI 在独立项目实际初始化，再从 `.research/knowledge/` 消费。
保留原生来源正文哈希、数据边界和科学冲突断言；方法说明的断言读取项目版本，固定工具合同仍断言插件版本。

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python tools/check_project_knowledge_seed_package.py
```

56 passed, 3 warnings in 40.22s。解包后通过真实 setup 建立项目，运行原后端、输入准备、物化与 RSI 测试；
已移除旧 fixture 路径别名，不再通过旧内置路径提供模板。测试运行不需要 reference 或 .scratch。

## 项目源本地样本

主 agent 在独立临时项目读取根协议、研究总入口、分类/tags 索引、VASP 设计/参数正文，
并仅对 vasp-errors 做有范围的关键词检索（没有把搜索命中称作读完原始来源）。
随后修改项目 SCF 模板的作业标签，用物化 CLI 从该项目版本生成新 Run 的 run.pbs，bash -n 通过。
实际路径与摘要见 [calc-project-source-example.json](calc-project-source-example.json)。
该样本只证明项目来源选择和实际渲染，不包含真实 VASP 求解或完整 A05 研究工作流。

`test_project_assets.py` 另验证项目模板修订后，两次真实本地 prepare 使用各自版本，
旧 Run 输入保持字节不变；原生脚本复制保留权限、换工作目录可用，缺项目文件不会回退内置来源。
D09 仍需整合全部 A01–A15 的 agent 观察与四插件消费链；本记录不替代该验收。
