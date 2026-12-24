# 预览式同步

远程检查、规划或传输选定 Task 时读取本资料。从计算项目根运行全部命令，并从本 skill 的安装目录解析随附脚本。

选定 Task 根目录保存 `calc-sync.yaml`：

```yaml
local: 原始数据/example/TASK-001
server: cluster:/absolute/calculation/path/TASK-001
exclude:
  - "*.tmp"
```

映射恰有 `local`、`server` 和 `exclude`。`local` 相对于项目根，`exclude` 是安全相对 glob 模式列表。`server` 由明确 SSH 主机和绝对 Task 根路径组成；路径组件仅使用可移植字母、数字、`.`、`_` 和 `-`，不允许 shell 操作符、替换、通配符、空白或独立的 `.`、`..` 组件。文件只配置同步工具；Spec 保持 Task 与 Run 状态权威。

WSL 经 Windows VPN 访问 mu01 时，按[Windows 转发](windows-relay.md)包装下列远程命令，离线 validate 可直接执行。

使用准确的 Task 根配置路径：

```bash
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py validate <task-root>/calc-sync.yaml
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py inspect <task-root>/calc-sync.yaml
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py plan <task-root>/calc-sync.yaml
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py plan <task-root>/calc-sync.yaml --direction push
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py push <task-root>/calc-sync.yaml --yes
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py pull <task-root>/calc-sync.yaml --yes
python <calc-ssh-skill-root>/scripts/sync/sync_calc_data.py push <task-root>/calc-sync.yaml --yes --retry-failed <task-root>/.calc-sync/failed-push.json
```

`inspect` 可选，用于远程列表诊断。`plan` 默认 pull，逐文件执行 `rsync --dry-run` 并打印报告，不保存同步状态。检查计划，确认路径及传输方向服务于选定 Run，再以 `--yes` 执行对应 `push` 或 `pull`。预览与传输默认最多并行处理 4 个文件；可用 `--jobs N` 设置 1–16，集群连接限制较严或希望集中查看进度时使用 `--jobs 1`。

传输输出带文件名的实时进度，并显示计算源文件摘要和校验阶段；摘要计算可能耗时。传输没有固定总时限，rsync 在 120 秒无 I/O 时退出。保持运行命令的会话，直到看到成功或失败报告；关闭会话可能中断传输。失败项写入 `.calc-sync/failed-<direction>.json`，其他文件继续处理。使用 `--retry-failed <清单路径>` 只重试清单中的文件；若进程被关闭而未写出清单，重新执行相同方向的同步。相同源文件的部分数据可用于续传；源内容变化会使用新的部分文件。传输完成后核验 SHA-256，再替换目标。中断或源文件变化可能留下部分文件；它们不会进入同步范围。一次只允许一个同步进程操作同一 Task。

同步以文件大小和修改时间（秒）判断是否跳过已有文件；实际传输的文件仍在替换目标前核对 SHA-256。大小和修改时间相同不能证明内容一致；需要确认已有文件内容时另行比较摘要。预览使用 rsync 的大小和时间判断，不计算摘要。

所有扩展名大小写的 HDF5 文件、`CHGCAR` 和 `WAVECAR` 均留在服务端。两个方向均排除 `calc-sync.yaml`、`.calc-sync/`、本地缓存、配置模式、残留传输临时文件和符号链接；传输不使用删除模式。工具每次按当前配置和文件系统发现文件，不绑定先前预览，也不检查评审以来的变化；动作前须核实当前情况。
