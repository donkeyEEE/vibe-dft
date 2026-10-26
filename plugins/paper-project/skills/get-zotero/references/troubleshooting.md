# Get Zotero 故障排查

始终先运行：

```bash
python3 <plugin-root>/skills/get-zotero/scripts/zotero.py doctor --json
```

## Zotero 不可达

操作诊断参考项目 `.research/knowledge/get-zotero-references-troubleshooting.md` 及其来源；缺资料时按 doctor/artifact 的实际错误与 next_step 处理。
Get Zotero 不创建用户配置文件或修改网络设置。

## 本地 API 未启用

请用户在 Zotero 的设置界面启用“允许本机其他应用与 Zotero 通信”或对应版本中的 Local API 选项。Get Zotero 不读取或修改 `prefs.js`，也不代替用户重启 Zotero。用户完成界面操作后重新运行 `doctor`。

## 显式 host 不可达

显式 host 不会自动回退。核对命令行参数、环境变量和已有配置中的 host、port 与运行环境。不要在 Get Zotero 流程中自行创建配置、防火墙规则、端口代理或远程转发。

## PDF 附件不可访问

操作诊断参考项目 `.research/knowledge/get-zotero-references-troubleshooting.md` 及其来源；缺资料时按 doctor/artifact 的实际错误与 next_step 处理。
非标准挂载无法解析时返回结构化限制，不创建路径映射配置；不扫描磁盘或在回复/笔记中暴露完整本地路径。

## 配置解析失败

无效 TOML、未知字段、非 `version = 1`、非法 mode、越界端口或非正 timeout 会直接失败。修正明确错误后再运行 `doctor`；不得删除配置或静默回退默认值。
