# L2 查询与证据

按问题选择最短的可验证路径。全程只读访问 AO，按请求交付导出文件。

## 业务记录

- 已知完整键时直接读取。仅有短 ID 时用项目、RQ 和父链消歧。查询实际进度、验收依据或参数时，用返回的 doc_path、source_line 和 data_path 回查本地 Spec、Run 输入输出。仅有 AO 数据时标注快照范围。
- 条件查询先发现可用的业务检索接口。当前科研 MCP 可列项目、按键读记录，无法直接枚举所有实例。可从可访问项目的本地目录和 tracker 取得候选键，再读取 AO 并按返回字段筛选。查询 AO 状态时，不能先按可能过期的 tracker 状态排除对象。
- 若有独立授权且确认连接同一数据源的 research_sql，可用 list_tables、describe_table 核实表和列，再用 query 执行限定项目的只读 SELECT。只查授权范围，按完整父键关联。区分聚合与明细，按稳定键分页，核对行数和截断。失联或数据源不同就回到按键查询。没有清单时报告覆盖范围，不能把未查到说成不存在。
- 例如比较两个项目已完成任务时，以项目分别收集 tasks，按 status=completed 筛选，按完整 Task 键去重。关联多个 Run 后仍按 Task 计数。若问题涉及当前结果，再核实 is_current、验收结论、结构、参数与单位是否可比。Run 的 finished 只描述执行状态。

## 术语与结构

用 search_terms 找术语，get_term 确认定义和关系。需要理解底层字段时用 get_term_columns、describe_table，需要派生指标时用 get_term_sql_attributes 和 get_sql_attribute 核实表达式与统计粒度。check_readiness 可辅助诊断部署。术语搜索返回概念，不能充当实例搜索。

导出结构先从指定 AO 实例的记录或用户提供的标识确认精确 structure_id。只有化学式时先查可用结构清单，遇到多个构型保留候选差异，不凭组成猜 ID。调用 export_material_structure，传 structure_id 和 format="poscar"。核对返回 ID、格式及非空 content，按 UTF-8 写入用户目标或独立导出目录，避免覆盖既有 Run 输入。交付时注明来源实例、ID 和文件路径。

回答给出结论、项目范围、统计单位、关键完整键或来源路径、未核实与不一致处。区分已验证的零结果和无法查询。
