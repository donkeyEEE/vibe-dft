# 项目知识库实施证据

开发起点：2026-10-26，HEAD `8c2982c6584951df0834e689484064e675ca9758`。
需求见 [开发测试 Spec](../../specs/project-knowledge-development.md)。D01 的归属及消费计划已形成；以下快照和计划不表示运行时迁移已经完成。

## 当前归属调整

2026-10-26 用户要求写作素材除 domain-research 外全部迁回所属 skill。已移除 173 个初始库分发文件并恢复 214 个原始来源文件；项目初始库当前保留 68 份资料，其中 writing-materials 仅有 research-writing.md。计算 knowledge 的归属保持。详见[迁回说明](writing-materials-return.md)和[逐项映射](writing-materials-return.json)。

D02–D07 及 D09 报告保留原运行时点的证据；涉及旧写作资料分发和项目消费者的结论不能直接套用于迁回后的实现。

## 重建当前文件与消费者清单

在仓库根运行 `python tools/inventory_project_knowledge.py`，当前清单写入独立的 `current/`，保留下面的启动快照。

当前 [roster](current/directory-summary.md)、[文件清单](current/paths.tsv)与[静态消费边](current/consumer-edges.tsv)独立保存。

- [启动目录与 roster](directory-summary.md)：逐 skill 统计及插件共享层。
- [全文件快照](paths.tsv)：路径、归属、大小、SHA-256 与权限；包括资源、实现、测试及发布工具，不等于安装包清单。
- [静态消费者证据](consumer-edges.tsv)：消费者文件、行号、目标、识别方式。
- [内容迁移映射](content-map.md)：已审阅内容的处理、目标及真实消费 seam；逐文件计划见 transfer-plan.tsv，适配中的内容整合须更新最终对应关系。
- [来源及许可](sources.md)：本地来源基线和接纳约束。

扫描使用 `rg --files --hidden plugins`，遵守 Git 忽略，排除缓存。只解析已存在的明确相对链接和部分路径字面量，不执行被扫描文件。动态拼接、manifest 间接加载及工具生成的路径须另外核验；缺少静态边不证明无消费者。初始快照记录全部 27 个 skill，后续新增 calc-rsi 的当前快照保存在 current/，不覆盖启动快照。

工作区原有 CONTEXT、ADR 及未提交设计文件均保留。源码快照哈希针对当前磁盘内容，不将 HEAD 作为未提交内容的替代证明。

## 归属及冻结范围

[skill-dispositions.md](skill-dispositions.md) 覆盖启动时全部 27 个入口和 D04 新增 calc-rsi 及主要资源族。
[transfer-plan.tsv](transfer-plan.tsv) 为本仓库逐文件处置计划；[asset-map.tsv](asset-map.tsv) 提供 Calc 原生资产目标/权限/依赖；[aicc-plan.tsv](aicc-plan.tsv) 是选定外部来源的适配清单。

重建原生资产及逐文件计划：

```bash
python tools/map_project_knowledge_assets.py
python tools/plan_project_knowledge_transfer.py
```

用户要求 yuanzhuo-skill 和 Cangjie 保持不变。`protected-skills.json` 为启动时的字节/权限基线，
不随当前扫描重建；执行 `python tools/verify_protected_skills.py` 检查新增、缺失、内容及权限变化。
初次验证：2 个 skill、166 个文件不变。

D02 当前物化内容及验证/限制见 [初始库建设记录](initial-library-progress.md)。

原生集合格式与原工具验证见 [native-material-collections.md](native-material-collections.md)；方法选择与保留职责见 extraction-plan.json。

D03 的结构/初始化/索引实现与验证见 [setup-and-index-checks.md](setup-and-index-checks.md)。

D04 的维护接口、程序检查和真实后台 agent 行为证据见 [RSI 验证](rsi-checks.md)。

D05 的 Calc 路径、项目资产实际消费与解包回归见 [Calc 消费验证](calc-consumer-checks.md)。

D06 的文献/写作接口、代表链与回归见 [文献链验证](literature-chain-checks.md)。

D07 的剩余入口、工作区、PPT/冻结边界及发布检查见 [剩余消费验证](remaining-consumer-checks.md)。

D09 的集成检查、已有证据与未验证项见[验收报告](../../testing/project-knowledge-acceptance.md)。
