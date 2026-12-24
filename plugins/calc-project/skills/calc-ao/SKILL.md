---
name: calc-ao
description: 通过科研 Auto Ontology（AO）MCP 核对、同步、修复或重建本地科研项目的数据库记录，查询 AO 中的计算证据、跨项目比较 Run、查阅本体术语或按结构 ID 导出 POSCAR。按用户授权通过 AO 管理 API 维护术语库、合并 Term 或调整列属性归属。需要科研数据库信息时可自主选用。普通本地计算、进度查询或集群传输无需调用。
---

# 科研 AO

本地科研项目是唯一事实来源。科研 AO 中的项目记录是可重建的物化视图，本体提供语义解释。维护方向为本地 → AO。发现差异时保留本地记录，区分“AO 当前记录”和“本地已确认事实”。项目记录维护与查询不编辑本体。所有操作均保留科研设计和计算状态。

按当前任务选用能力，可以在其他科研工作中独立加载。调用本技能本身不授予外部写权限，也不要求每次本地变更后同步。

- **维护项目记录（L1）**。核对、预览、同步、修复和从本地重建，读取[维护流程与字段映射](references/maintenance.md)。
- **查询与分析（L2）**。按键读取、条件筛选、跨项目比较、术语解释和结构导出，读取[查询与证据](references/query.md)。查询发现差异时仅报告。
- **维护 AO 术语库**。仅在用户授权具体语义层变更时，读取[术语库维护流程](references/ontology-maintenance.md)，通过管理 API 导出、修改、导入并验证模型。此操作不写业务数据库。

## 确定项目记录与查询范围

发现 `auto-ontology-research` 当前提供的工具。项目操作先调用 `list_research_projects`，按项目根目录、项目文档与返回的标识、标题匹配 `project_id`，核对 resources 和 operations。多个候选无法区分时再询问。区分科研 AO、材料 AO 和独立 SQL 服务，避免混用实例与权限。AO 不可用时继续可完成的本地工作，指出未查询或未同步的范围。

读取单条记录用 `get_research_instance`。例如：

```json
{"project_id":"05-DMFT","resource":"runs","key":"05-DMFT/RQ-008/SPEC-001/TASK-001/RUN-001"}
```

`rqs/specs/tasks/runs` 分别使用截至对应层级的完整键。报告使用 report_id，文件使用十进制 file_id 字符串。保留返回的 data 和不透明的 version，版本用于并发校验，不能说明本地和 AO 已同步。

## 定位本地记录

按项目 AGENTS.md、ARCHITECTURE.md 与 RQ 配置定位记录。可按[字段契约](../../resources/progress-tracker.md)从指定 RQ 的 tracker 提取候选键。以技能目录为基准运行[只读脚本](scripts/candidate_keys.py)，传入已确认的项目 ID 和同一项目的一个或多个 tracker 路径。

```bash
python3 scripts/candidate_keys.py 05-DMFT "$rq_dir/tracker.json" --resource runs
```

每行 JSON 的 request 可直接传给读取工具。省略 --resource 列出四层。tracker 仅用于定位。全量操作按实际 RQ 目录核实覆盖，漏项、损坏或重复时回查 RQ.md 和已发布 Spec。报告与计算文件单独定位。
