# 预览式同步

远程检查、规划或传输选定 Task 时读取本资料。从计算项目根运行全部命令，并从本 skill 的安装目录解析随附脚本。

选定 Task 根目录保存 `calc-sync.yaml`：

```yaml
local: 02原始数据/example/TASK-001
server: cluster:/absolute/calculation/path/TASK-001
exclude:
  - "*.tmp"
```

映射恰有 `local`、`server` 和 `exclude`。`local` 相对于项目根，`exclude` 是安全相对 glob 模式列表。`server` 由明确 SSH 主机和绝对 Task 根路径组成；路径组件仅使用可移植字母、数字、`.`、`_` 和 `-`，不允许 shell 操作符、替换、通配符、空白或独立的 `.`、`..` 组件。文件只配置同步工具；Spec 保持 Task 与 Run 状态权威。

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

`inspect` 可选，用于远程列表诊断。`plan` 默认 pull，逐文件执行 `rsync --dry-run` 并打印报告，不保存同步状态。检查计划，确认路径及传输方向服务于选定 Run，再以 `--yes` 执行对应 `push` 或 `pull`。每个文件从发现、传输到哈希核验共享 40 秒总时限；失败项写入 `.calc-sync/failed-<direction>.json`，其他文件继续处理。通过 `--retry-failed <清单路径>` 恢复时只处理清单中的失败文件；成功后移除清单，仍有失败则更新清单。成功文件不会因恢复操作重新传输。

所有扩展名大小写的 HDF5 文件、`CHGCAR` 和 `WAVECAR` 均留在服务端。两个方向均排除 `calc-sync.yaml`、`.calc-sync/`、本地缓存、配置模式、残留传输临时文件和符号链接；传输不使用删除模式。工具每次按当前配置和文件系统发现文件，不绑定先前预览，也不检查评审以来的变化；动作前须核实当前情况。
