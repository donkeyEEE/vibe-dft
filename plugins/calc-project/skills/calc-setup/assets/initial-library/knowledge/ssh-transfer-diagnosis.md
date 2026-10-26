---
category: 工具知识
summary: 分阶段比较 SSH 命令、读取和文件传输，区分观测现象与已验证根因。
tags: [ssh, sync, transfer, troubleshooting]
dependencies: []
---

# SSH 传输诊断

SSH hostname 查询、远端命令、rsync、scp 和文件读取可能经过不同阶段。逐项记录连接、命令执行、读取、传输和校验结果；用同一个小文件做控制变量比较，每次只改变一个参数。将观测到的停顿或超时与已验证根因分开描述。不得因一次成功就归因于某个 SSH 参数。

来源：calc-project 的 calc-ssh 原有传输诊断方法。项目中的连接、文件范围及同步工具参数以实际配置和工具接口为准。
