---
name: calc-ssh
description: 支持 WSL 经 Windows VPN 转发连接 mu01，独立检查计算集群上的文件，预览、上传、下载或恢复计算项目与远端之间的文件同步，并诊断 SSH 传输失败。
---

# Calc SSH

处理计算项目与 SSH 集群之间的文件检查和传输；也接受 `$calc-execute` 的同步委派。

## 连接集群

读取项目的连接配置。在 WSL 经 Windows VPN 连接 mu01 时，按[Windows 转发](references/windows-relay.md)
使用技能自带的启动器。不同会话可并发调用，启动器自动复用转发并管理空闲退出。调度器查询由 `$calc-execute` 负责，本技能仅为这些命令提供连接入口。
单独检查连接时用只读命令验证即可，无需 Task 或同步配置。

## 文件同步工作流

1. 读取项目 `AGENTS.md`、`ARCHITECTURE.md` 和同步配置；服务于某个 Run 时读取对应 Spec、Task、Run 及用户限定。确定唯一的本地/远端 Task 根、方向和文件范围。
2. 读取[同步工具接口](references/sync.md)，从本 skill 安装目录定位工具，在项目根校验 `calc-sync.yaml`，按需检查远端文件并预览传输。核对当前路径、排除项和 Run 输入状态，在对应授权范围内执行；持续向用户报告大文件传输进度及校验状态，直到命令结束。
3. 核对工具报告的成功、跳过、失败及校验结果。有失败时使用失败清单恢复，只重试失败文件；汇报未完成项。向 `$calc-execute` 返回同步事实，Run 状态与科学验收仍由其判断。

## 方法资料

诊断连接、远端读取或传输失败时，按[项目资料协议](../../resources/project-library.md)查找并阅读项目知识中的 SSH 方法与排障经验；初始资料为 `ssh-transfer-diagnosis.md`。项目资料缺失时按该协议检索和查证，整理出的可复用经验交由 `$calc-rsi` 维护。
