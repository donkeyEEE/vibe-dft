# WSL 经 Windows VPN 连接 mu01

适用于 WSL 能访问 Windows 回环地址且 Windows 已接入集群 VPN 的环境。先用
`ssh -G mu01` 核对主机、端口、用户和密钥配置。请按管理员提供的可信地址设置
`export CALC_MU01_ENDPOINT=主机:端口`，并确保与 mu01 的配置一致，本机应已信任该地址的主机密钥。其他主机沿用原连接方式。

在项目根执行，`skill` 设为本次加载的 calc-ssh 绝对路径。将需要转发的命令作为
[启动器](../scripts/windows_relay.py)的参数传入。WSL 直连失败时先用 hostname 验证，
有副作用的命令遇到断线先核对远端执行结果，避免重复提交。

```bash
relay="$skill/scripts/windows_relay.py"
python3 "$relay" ssh -o BatchMode=yes -o ConnectTimeout=15 mu01 hostname
printf 'pwd\n' | python3 "$relay" sftp -b - mu01
python3 "$relay" python3 "$skill/scripts/sync/sync_calc_data.py" plan "$task/calc-sync.yaml"
```

`inspect`、`push`、`pull` 和重试同样在整条命令前加 `python3 "$relay"`。
保留同步配置里的 `mu01` 和原有预览、确认、校验步骤。可在同一启动器内运行一组前台命令。
通过 PATH 查找 ssh、scp、sftp 的子进程和默认 rsync 共用转发。绝对路径调用、
另设远程 shell 或脱离启动器的后台进程需单独处理。

启动器调用随技能提供的 [PowerShell 脚本](../scripts/windows-relay.ps1)，遇到 WSL 的
`Exec format error` 时用 `/init` 启动。脚本仅监听 Windows 回环地址。优先使用
`127.0.0.1:22022`，端口被占用或受限时由 Windows 分配空闲端口。无需手动改端口或停止其他转发。
临时 SSH 配置仅对 mu01 禁用 ProxyCommand，保留原用户名及密钥，按
`[主机]:端口` 严格校验主机密钥。

## 跨会话复用

同一 WSL 发行版、同一用户下的项目和 Codex 会话可同时运行启动器。启动器通过
`/tmp/calc-ssh-<UID>/` 内的私有 Unix 套接字核对目标并取得实际端口。仅复用支持该协议的服务，
不接管旧版或手动建立的监听。首次并发启动时只创建一个服务。各命令独立建立 SSH 连接，
分别返回退出码。每个启动器在前台命令运行期间保持控制连接，首个启动器退出不影响其他任务。
最后一条控制连接断开后空闲 3 小时自动关闭，期间新任务可直接复用。

服务退出后下次调用自动重建。启动失败时查看启动器提示的日志，检查 VPN、WSL 互操作和回环可达性。
运行中的 SSH 连接中断后不会自动重放命令。
