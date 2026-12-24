# PBS 提交

## 自动选队

1. 查资源。按同类 Run 耗时估算墙时并留余量。查询候选队列限制、可用节点和连续空闲窗口，mu01 见 [Torque 与 Maui 查询](mu01-torque.md)。
2. 选队列。遵守用户和 Spec 的明确约束。未指定时，自动选择能满足资源需求且预计最早完成（等待加运行）的队列。预测不足时优先能立即容纳完整墙时的队列。核数改变时核对 MPI、线程及采样总量。
3. 回读状态。提交后核实队列和资源，排队时再查原因及预计启动时间。保留原作业，除非已获迁移授权。

## 精确环境探测

向所属探测工具传入一个主机和一条已审查的只读远程命令：

```bash
bash ../scripts/probe-run-environment.sh HOST 'REMOTE_COMMAND'
```

工具原样将命令交给 `ssh`，显示 stdout 并返回 SSH 状态，不补加软件配置加载、可执行路径或回退。依据维护的项目软件配置及渲染后的 Run 构造命令；验证前将下表带引号的操作数替换为准确配置值：

| 目标 | 精确命令形式 |
|---|---|
| PBS / Torque | 在受评命令包含的准确配置初始化后执行 `command -v qsub && command -v qstat` |
| VASP SCF、band、Wannier pre-run 或 MAE | `test -x '/configured/vasp-executable' && test -x '/configured/vaspkit-executable' && command -v mpirun` |
| DMFT | `test -x '/configured/dmft-entrypoint'` |
| Hefei-NAMD | `test -x '/configured/namd'` |
| NAMDwithSOC | `test -x '/configured/namd_soc'` |
| Wannier90 | `test -x '/configured/wannier90.x' && command -v '/configured/mpi-launcher'` |
| TB2J | `conda run -n 'configured-environment' wann2J.py --help` |
| VAMPIRE | `test -x '/configured/vampire'` |

这些操作数是占位项，不是默认值。使用软件配置中的原始路径、环境名称、初始化和启动器。配置项缺失时停止该 Run 并返回 `calc-setup`，不能从历史 mu01 路径推断。多 backend 阶段所需命令分别执行，保留各自输出及失败归属。

## 提交门禁

依次准备、验证，并按执行工作流判断是否需要瞬时 `calc-review`。提交前复核可变环境和上游 current Run，再提交未变输入。验证和评审仅适用于当前执行链；不在 Run 中持久化 digest、评审结论或授权标记。

使用本执行链验证成功时打印的 digest 提交：

```bash
bash /exact/task/RUN-NNN/inputs/run.sh submit "$validated_digest"
```

`submit` 先加载已验证的 Run-local 环境，再重新计算完整 `inputs/` 指纹，在 `qsub` 前拒绝缺失或不匹配的 digest。该顺序可检测环境加载对输入的副作用。提交自身不准备、验证、复制或编辑；它切换到 Run 目录，准确提交 `inputs/run.pbs`，将 PBS stdout 和 stderr 分别送至 `logs/pbs.stdout` 与 `logs/pbs.stderr`。

保留可见的 qsub 作业 ID，并简要记入 Spec 的 Run 行。校验和仅保护字节身份。选定 Spec 的执行委托授权在用户明确约束内提交已验证且完成所需评审的 Run；提交前核实实际队列、资源、成本和并发。
