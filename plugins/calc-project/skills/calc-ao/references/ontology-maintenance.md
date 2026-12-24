# AO 系统术语库维护（临时流程）

当前 AO 版本的界面和单项编辑 API 不支持 Term 合并及 Column Attribute 归属调整。术语库的结构性修改统一使用原生 YAML 的**导出 → 修改 → 导入 → 验证**流程，由智能体执行用户已授权的修改。先核对目标 AO 实例、数据库 ID 和授权范围。按该实例的部署说明定位管理 API、认证入口和本地 AO 开发目录。项目记录同步权限不包含模型导入权限。

1. 使用已授权的登录会话调用 `POST /api/model/export`（`format=auto_ontology`，`databases` 指定目标数据库 ID），备份最新在线模型及 SHA-256。
2. 在副本中编辑 `semantic_layer.terms`。合并时保留主 Term ID，将其他 Term 的 `represents` 和 `columns_attributes` 合入主 Term，调整相关 SQL Attribute 的 Term 引用，删除已被合并的 Term 定义。保留原始属性 ID、物理列映射及语义外键；根据用户明确要求筛选属性。检查差异仅涉及授权范围，并保留完整目标数据库模型。
3. 使用 `POST /api/model/import?replace=true&embed=true` 上传候选 YAML（multipart `file`），启用替换及语义向量更新。检查 HTTP 响应、冲突列表及导入摘要；不直接改内部数据库，不重置语义编译。
4. 重新导出同一范围，对候选与在线模型做结构化比较，核对 Term ID、数量、属性、实体映射、语义外键及 SQL 定义；通过 Term 详情 API 确认实际归属。必要时验证受影响的查询与数据粒度。若结果不符，停止后续修改，检查差异并用备份恢复及验证。
5. 在本地 AO 开发目录的 `research_extension/model_changes/` 保留每次的原始、候选、实际导出、响应及验证记录，不记录凭证。

## 已验证案例

2026-12-07 将 Atomic Site、Material Composition 合入 Material Structure，Term 13 → 11，目标属性 5 → 14、关联表 1 → 3；保留全部 65 个列属性、17 条语义外键、3 个 SQL 属性和 1 个 Custom Analysis，重新导出与候选模型一致。此流程仅修改语义层，业务数据库保持不变。
