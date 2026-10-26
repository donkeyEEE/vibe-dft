# 项目目录迁移映射（历史说明）

本记录解释旧路径和编号，不保存 RQ/Spec/Run 状态。回退后仍保留以解释后续产生的资料。

方案：`dd5abea169bb431fbb3952f401878900`；恢复点由 `git rev-parse --git-path calc-setup-migrations/dd5abea169bb431fbb3952f401878900` 定位。

| 原路径 | 迁移路径 |
|---|---|
| `01-a/01-rqs` | `.research/RQS` |
| `02-b/01-rqs` | `.research/RQS` |
| `01-a/01-rqs/RQ-001-topic` | `.research/RQS/RQ-001-topic` |
| `02-b/01-rqs/RQ-001-topic` | `.research/RQS/RQ-002-topic` |
| `01-a/03-计算笔记` | `.research/notes/01-a` |
| `01-a/04-问题排查` | `.research/ISSUES` |
| `01-a/05-理论笔记` | `.research/knowledge` |
| `01-a/05-理论笔记/theory.md` | `.research/knowledge/01-a-05-理论笔记-theory.md` |
| `01-a/06-文献笔记` | `.research/outputs/literature-notes/01-a` |
| `02-b/03-计算笔记` | `.research/notes/02-b` |
| `02-b/04-问题排查` | `.research/ISSUES` |
| `02-b/05-理论笔记` | `.research/knowledge` |
| `02-b/05-理论笔记/theory.md` | `.research/knowledge/02-b-05-理论笔记-theory.md` |
| `02-b/06-文献笔记` | `.research/outputs/literature-notes/02-b` |
| `01-a/04-问题排查/ISSUE-001-topic.md` | `.research/ISSUES/ISSUE-001-topic.md` |
| `02-b/04-问题排查/ISSUE-001-topic.md` | `.research/ISSUES/ISSUE-002-topic.md` |
| `02原始数据` | `原始数据` |
| `software-profiles.md` | `.research/software-profiles.md` |
| `calculation_templates` | `.research/knowledge/migrated-calculation-templates.zip` |

| 原 RQ | 原编号 | 新 RQ | 新编号 |
|---|---|---|---|
| `01-a/01-rqs/RQ-001-topic` | RQ-001 | `.research/RQS/RQ-001-topic` | RQ-001 |
| `02-b/01-rqs/RQ-001-topic` | RQ-001 | `.research/RQS/RQ-002-topic` | RQ-002 |
