---
category: "工具知识"
summary: "Zotero 连通性与附件可读性的操作诊断"
tags: ["Zotero", "网络", "附件", "WSL"]
dependencies: []
---

## Zotero 不可达

确认 Zotero Desktop 正在本机运行，并检查 `127.0.0.1:23119` 是否可达。Windows Zotero 与 WSL 配合使用时，确认镜像网络允许 WSL 访问该端口。


## PDF 附件不可访问

索引全文、批注和题录可用时继续处理，不因 PDF 路径失败阻断整个条目。只有阅读问题必须核验 PDF 时才处理附件地址。

- 标准 Windows 盘符由 WSL 自动转换，例如 `C:\Papers\a.pdf` → `/mnt/c/Papers/a.pdf`。
- UNC、网络盘、云盘和自定义挂载需要用户提供 Windows 路径前缀与本地挂载前缀。

## 资料来源

[plugins/paper-project/skills/get-zotero/references/troubleshooting.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/paper-project/skills/get-zotero/references/troubleshooting.md)
