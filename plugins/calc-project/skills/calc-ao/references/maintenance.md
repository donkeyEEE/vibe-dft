# L1 维护项目记录

## 核对范围

从用户指定的项目、RQ、Spec 或更小范围开始。先读取本地权威记录，再按键读取 AO。列出一致、缺失、字段差异、仅 AO 存在和无法核实的记录，给出关键差异的本地出处。只检查时到此为止。确认身份和父链后才把 NOT_FOUND 作为缺失，权限或连接错误不能当作空记录。

重建按本地实际清单补缺和纠偏，复用相同键，跳过一致项。服务不能创建项目。没有独立完整的 AO 清单时，注明无法排查仅 AO 存在的记录。不能从本地缺项推断应删除，更不能清库重导。

## 字段映射

以下为 create 的 data。采用当前工具契约，更新只取变化的可写字段，排除身份、父键及服务端派生字段。缺少必要证据或状态不兼容时列出阻塞项，不编造值。

| resource | 必填 | 可选与证据 |
| --- | --- | --- |
| rqs | rq_id, title, status, doc_path | 以 RQ.md 为准 |
| specs | rq_key, spec_id, title, status, doc_path | 已发布 Spec |
| tasks | spec_key, task_id, title, status, data_path | purpose, acceptance, blocked_by 来自 Spec |
| runs | task_key, run_id, status, is_current, data_path, doc_path, source_line | result_summary, cluster_name, cluster_path。doc_path 指向 Spec，source_line 为 Run 记录的实际行号（从 1 开始） |
| reports | report_id, title, doc_path | description。核实报告标识及归属，路径为项目 .research 内的 HTML |
| files | run_key, host, file_location, role, byte_size | sha256。仅对已开放 files 的项目（当前 05-DMFT）登记计算文件索引 |

- doc_path 和 data_path 使用项目根下规范化相对路径。按 Spec 确定 Task 和 Run 目录、依赖和 current Run，不从作业结束推断验收或上级状态。
- blocked_by 是同一 Spec 内完整 Task 键的集合，提交整个数组。先建被依赖者，检查无环。切换 current 时将旧 Run 置 false 和新 Run 置 true 放在同一批，每个 Task 最多一个 current。
- 文件按 host 与 file_location 核对唯一性。local 使用实际 Run 目录内的绝对路径，集群使用记录在 Run 上的 cluster_name 与 cluster_path 下的绝对路径。role 为 input、output 或 log。用实际大小和可核验摘要，文件变更后不沿用失效摘要。新 file_id 由服务分配，预览无永久 ID。已有文件未取得 ID 时先查可用清单，避免反复创建。文件索引操作不传输文件。
- 受保护的 concluded Spec 及下属记录变更需要具体授权和服务权限，遇到限制列出未完成范围，不伪造中间状态。

## 预览、提交和验证

1. 以项目为单位生成 `sync_research_project` 的 operations。父级在前，每条记录只出现一次。创建用 data，更新用 key、最近读取的 expected_version 和最小 changes。省略字段保留原值，明确清空且契约允许时才传 null。空计划直接报告。
2. 先传 dry_run=true，对照 results 的 index、action、changed_fields 和本地差异检查预览。示例仅展示请求形状，替换示例值和版本。

```json
{
  "project_id": "05-DMFT",
  "dry_run": true,
  "operations": [
    {"op":"create","resource":"rqs","data":{"rq_id":"RQ-099","title":"示例研究","status":"active","doc_path":".research/RQS/RQ-099-example/RQ.md"}},
    {"op":"update","resource":"tasks","key":"05-DMFT/RQ-008/SPEC-002/TASK-003","expected_version":"<version>","changes":{"status":"completed"}}
  ]
}
```

3. 只有用户已授权相应范围的外部同步才提交。预览或核对请求不提交。复核来源未变化，使用相同操作和版本，显式传 dry_run=false。单条也可用同一批接口。若使用 create_research_instance 或 update_research_instance，移除 op 并补 project_id，这两个接口直接写入。批次失败整批回滚，分批时分别记录已提交范围。
4. 对每项回读并比对目标字段、父链、依赖和 current，文件用提交返回的 ID。报告项目、范围、预览或实际提交、数量、跳过项及未解决差异。再次比较应无待提交变化。
5. VERSION_CONFLICT 时重读两侧并重新预览。CONFLICT 核对唯一键、引用及依赖。INVALID_INPUT 按从零开始的 index 和 field 定位。FORBIDDEN 停止对应操作。超时先回读确认结果，无法辨别是否已提交时保留待核实项，避免重复写入。

删除独立处理。仅在用户明确授权删除具体 AO 记录、确认无引用且本地证据支持时，用 delete_research_instance 传 project_id、resource、key 和最新 expected_version。回读核实，不级联删除，不动磁盘文件。
