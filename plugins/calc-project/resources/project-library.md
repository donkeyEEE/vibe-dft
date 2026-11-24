# 项目资料读取协议

需要研究、设计、执行、排障、解释或写作参考时，先解析本次选定项目根，读取其
`.research/README.md`，再进入 knowledge 或 writing-materials 的 README。
按 category、文件名和 tags 筛选，必要时读 summary，然后读取相关正文及支持当前判断的原始来源。
索引未命中或过时，直接搜索实际文件元数据和正文；文件缺元数据也可直接读取。
缺少主题时依据已有证据或定向查证继续，不自动调用 setup 初始化或回退到插件初始库副本。

`.research/...` 从项目根解析；插件 `references/...` 和 `scripts/...` 从 owning skill 安装目录解析；
资料正文的相对链接从该资料文件解析。项目与插件可以在任意位置，不从层级关系推断项目根。
读取和引用项目实际采用的版本，记录相对路径及必要的原始来源；索引命中不能代替读过正文。
资料与当前 Spec 冲突时说明冲突，以 Spec 为准，研究方案修改交 owning 工作流。

项目知识可以依据来源和使用反馈修订，具体 RQ/Spec/Issue/Run 保持各自权威；有复用价值的认识
可交 `$calc-rsi` 整理，来源记录保留。写作 skill 的通用方法、模板和图件素材（含 PPT）由所属 skill 提供；
项目 writing-materials 初始只分发 domain-research 的 research-writing.md，也可保存项目自行积累的补充材料。

项目模板和脚本从 `.research/knowledge/` 选择实际文件，按选定 Run 物化输入，记录源路径和摘要。
项目资料改动只影响后续准备，不回写既有 Run 输入。`calc-execute` 所属物化工具及指纹、探测、
同步等工具仍由插件提供，项目可适配的模板脚本不从插件 `assets/templates` 或旧脚本路径读取。

发现旧主线 RQ/Issue/数据根布局时，说明需由 `$calc-setup` 进行显式迁移；普通技能不另建并行写入协议。
读取已有历史证据可继续，新增记录按新布局配置；迁移前不猜测或移动旧路径。
