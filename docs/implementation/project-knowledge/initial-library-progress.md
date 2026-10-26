# D02 初始库建设记录

当前状态：D02 已完成；以下按开发过程保留历史记录，以最后的用户范围收束及 D04 补充为准。
单一分发源：`plugins/calc-project/skills/calc-setup/assets/initial-library/`。

## 已物化内容

- 19 个 Calc 原生模板/脚本，保留执行逻辑及权限；补充原生注释元数据。
- 30 份 AICC 科学/VASP 参考，保留固定版本来源、许可、署名与原始引文。项目权威说明明确重启或清理在新尝试副本实施，历史 Run 保持只读；不是将 AICC 运行协议引入本插件。
- 61 份写作卡：对 69 个来源逐正文比对，8 个重复来源合并到对应主题；7 个仅 tags 不同的主题合并标签。原始证据、页码和 caveats 保留。
- 3 份研究方法/通用概念资料，方法正文迁入，具体修改权威记录的职责仍留插件。
- 6 份论文演示论证弧线、1 份综述模板、3 份原生 LaTeX 回复模板。

合计 123 份资料，逐资料来源和适配说明见分发目录 provenance.json。
生成过程：`python tools/materialize_project_knowledge_seed.py`。此工具仅用于开发时物化；安装后的 setup 读取分发资产，不依赖该工具、参考克隆或 .scratch。

发现并清除了旧卡片中的私有开发目录指针；保留文献键与页码，并说明对应开发记录未分发。VEST2 中不生效的机器专属解释器注释改为 env 形式；源码摘要与规范化后的摘要分别记录，不把经过适配的字节声称为原文件原样副本。

## 验证与限制

`python -m pytest plugins/calc-project/skills/calc-setup/tests/test_initial_library.py plugins/calc-project/tests/test_package.py -q`

结果：8 passed in 3.32s。包括元数据、来源/标签合并、AICC 署名许可、资料本地链接、原生执行正文摘要、Python AST 和 shell 语法、打包字节/权限往返及路径拒绝行为。

原包检查器把 `plugins/calc-project/skills/...` 相对来源字符串误判为绝对路径；已增加路径起点边界，继续拒绝真实 POSIX/Windows 绝对插件资源路径，并新增回归。原 98 文件固定数量断言改为检查实际初始库文件全部进入包，原字节/权限/来源拒绝检查仍执行。

LaTeX 模板已检查原正文摘要及 document 边界；环境未提供 pdflatex，未声称编译通过。
普通 setup、项目选择/依赖/恢复、索引及运行时项目路径改接尚未实现；不能据本轮检查宣布 A01–A15 通过。

额外合成验证入口：`python tools/check_project_knowledge_seed_package.py`。
该命令将包解到临时目录，使用分发的模板/脚本字节运行现有后端合成测试。临时测试使用旧 fixture 名称作为别名；这验证分发资产执行行为，不替代 D03/D05 的真实项目路径接口验收。

## 接续工作

- 按 transfer-plan.tsv 对其余 mixed/split 资料提取知识，保留调用/授权/状态/输出接口。
- 整理图稿、PPT 可适配 workspace 及其原生依赖、许可和元数据；不修改冻结技能。
- 检查所有迁出资料内引用与依赖，完成初始库后再进入 D03 初始化与索引接口。

分发库合成执行结果：`python tools/check_project_knowledge_seed_package.py`，19 passed in 12.54s。实际使用临时解包后的初始库字节，VEST2 源码摘要检查仅允许已记录的注释元数据和旧解释器注释规范化，原执行正文及固定首行注释仍按上游内容校验；其后继续执行真实本地合成输入。未连接集群或真实 Zotero。

原插件路径回归：`python -m pytest plugins/calc-project/skills/calc-execute/tests/test_magnetic_assets.py -q`，11 passed in 11.90s，确认相同来源校验仍兼容尚未切换的原运行资产。D02 整合 8 个重复写作来源后，transfer-plan.tsv 有 633 个不同的本仓库目标（加 30 个 AICC 目标）；其来源行仍完整保留。

## 后续建设进展

已新增 53 份经选择器明确的科学/工具/写作方法提取，记录在 extraction-plan.json。选择器固定来源摘要、章节/范围、精确替换及插件保留职责；输出来源和章节范围随资料 provenance 分发。保留了 RQ/Spec 权威、artifact/附件合同、评分枚举和固定输出、交互门禁，未将它们作为可任意改写的项目方法迁出。

另新增 51 份原生集合及其元数据阅读记录，共包含 226 个来源文件。原生 workspace、图稿脚本和内部依赖路径不变；实际接口及理由见 native-material-collections.md。当前逻辑资料共 227 份（176 份单文件资料 + 51 份集合），另有 51 个 ZIP 载体文件；provenance.json 为每个分发文件保留来源。

`python tools/check_project_knowledge_native_workspaces.py`：41 个 PPT workspace 全部通过原工具校验，逐项结果见 native-workspace-checks.json。没有注册、安装或修改源模板索引。

在临时测试环境补充 seaborn 0.13.2，测试依赖声明见 `docs/testing/project-knowledge-requirements.txt`；未修改系统或插件安装。原始图稿示例启用外部 TeX，环境缺少 latex；试跑仅在临时任务副本中把 text.usetex 改为 False，明确使用 mathtext 和 Agg 后端，未修改分发源字节、数据或绘图逻辑。原生 TeX 排版和 LaTeX 回复模板编译仍未验证。

命令：

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python -m pytest plugins/calc-project/skills/calc-setup/tests/test_initial_library.py plugins/calc-project/tests/test_package.py -q
```

结果：10 passed, 3 warnings in 10.85s。警告来自原图稿源码中的既有字符串转义；语法解析与图稿合成执行通过，未为静默警告改写来源代码。

D02 仍在实施。尚需完成其余图件方法、PPT 视觉方法/比较素材、图表原生素材，以及逐内容最终保留/整合映射；D03–D09 尚未据本轮检查宣告完成。

## 按用户最新范围收束 D02

PPT 专用方法与素材保留在所属 skill。已撤回 403 个本次生成的 PPT 分发副本（包含中断生成的未登记文件）；共享写作卡只移除了 PPT 来源，非 PPT 来源及正文保留。PPT 原 skill 的 12,365 个来源文件摘要均与启动快照一致。yuanzhuo-skill、Cangjie 的 166 个文件同样保持不变。

当前分发库：214 份逻辑资料、239 个可追溯文件；包括 72 份明确选择范围的方法提取、10 份科研图稿原生集合及 15 份科研图稿预览。PPT 不再参与此分发接口；先前的 PPT 包数及校验记录仅为历史开发记录。

最终迁移清单覆盖 250 个本仓库来源及 30 个 AICC 来源。`python tools/check_project_knowledge_seed_inventory.py` 验证来源映射全部物化、原生预览摘要一致、资料依赖存在、无未登记/缺失文件。PNG 和 ZIP 的元数据记录通过 asset 字段指向原生载体；必要同目录/跨目录引用与 backend 脚本依赖已写入 dependencies，初始化可以只读元数据取得依赖闭包。

源端资料已完成本阶段内容建设。索引、初始化及运行消费者属于 D03–D07，仍待实施；原生 TeX 排版未声称编译验证通过。

## D04 补充

新增 knowledge-maintenance.md：从已接受设计和 F5 提炼维护方法，来源明确标记工作区确认版本，未冒称原始 HEAD 中已有此文件。当前为 215 份逻辑资料、240 个可追溯分发文件。历史迁出映射保持 250 个本仓库来源及 30 个 AICC 来源。
