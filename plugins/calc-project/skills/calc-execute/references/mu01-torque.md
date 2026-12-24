# mu01 资源与作业查询

2026-12-22 在 mu01 实测为 Torque 6.0.2，`qstat` 位于
`/opt/tsce4/torque6/bin/qstat`。若输出变化，先用 `qstat --version` 和表头复核。

## 查询资源和连续可用时间

按实际候选队列替换示例。可将以下只读命令合并为一次远程查询。

```bash
source /etc/profile
date
qstat -Q
qstat -t -u "$USER"
pbsnodes -a | grep -E "^[^[:space:]]|^[[:space:]]+(state|np|properties|jobs) ="
for queue in batch manycores fast; do
    qstat -Qf "$queue"
    showbf -f "$queue"
done
```

返回集群时间、各候选队列的启用状态、核数和墙时限制、匹配节点及可用窗口。
`showbf -f` 按节点属性筛选，仅在属性与队列同名时直接用队列名。总空闲核数不能证明单节点可用。
窗口异常或与节点状态不符时，用 `showres -n` 核对相关节点的预约开始时间和时长。
Maui 命令不可用或无权访问时保留 PBS 实测信息，将缺失的窗口或预测标为未知。

## 排队诊断

对自己的排队作业用 `qstat -f "$job_id"` 确认完整队列名、状态和请求资源，再用
`checkjob "$job_id"` 查看拒绝原因，`showstart "$job_id"` 查看最早启动估计。
留意节点属性（Features）、状态（State）和预约冲突（ReserveTime）。估计可能变化，查询失败不代表作业结束。

## 展开数组并统计运行中的作业

`-t` 展开数组子作业，单用 `-a` 不展开。按空白分列，实测表格如下。

```text
Job ID         Username     Queue Jobname    SessID NDS TSK Memory Time      S ElapTime
401420[2].mu01 yuzheli-alk  batch SPM6SSE8-2 198691   1  24     -- 02:00:00  R 00:03:17
```

- 第 1 列为作业 ID，方括号中的数字是数组下标。只计独立作业和展开后的子作业，跳过形如 `401420[].mu01` 的数组汇总行。
- 第 10 列为状态。统计当前运行作业只取 `R`，排除排队的 `Q` 和挂起的 `H`。
- 第 6 列 `NDS` 为节点数，第 7 列 `TSK` 为该作业的总任务数。对 mu01 常见的每任务一核作业，累加运行行的 `TSK` 即可估算分配核数，无需再乘节点数。该值不代表实时 CPU 利用率。

## 核对单个作业

在远端用 `qstat -f '401420[2].mu01'` 查询，替换为实际 ID，保留引号以免 shell 将方括号当作通配符。

实测普通作业的 `Resource_List.nodes = 1:ppn=24` 表示申请 1 个节点、每节点 24 核，
`exec_host = cu27/0-23` 表示分配到 cu27 的 24 个执行槽位。输出可能没有
`Resource_List.ncpus`。若 `TSK` 缺失或任务数与核数不一致，按 `exec_host` 核对实际分配，缺失字段不能按零核处理。
