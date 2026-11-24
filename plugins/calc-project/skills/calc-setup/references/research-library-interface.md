# 研究结构与资料工具接口

工具归 calc-setup 所有：`scripts/research_library.py`，从本 skill 安装目录解析。消费者通过命令行调用，不导入其 Python 模块。需要 Python 3.10+、PyYAML 和本机 Git；不自动安装依赖、不访问参考克隆、远程 Git 或集群。

项目路径必须显式传入；工具不以当前目录或安装目录推断项目。技能中的 `.research/...` 相对选定项目根；资料自身链接相对当前文件。

## 调用

```bash
python <calc-setup-dir>/scripts/research_library.py catalog
python <calc-setup-dir>/scripts/research_library.py init --project-root <root> --profile compute --tag VASP
python <calc-setup-dir>/scripts/research_library.py init --project-root <root> --profile writing --all --apply
python <calc-setup-dir>/scripts/research_library.py supplement --project-root <root> --file knowledge/vasp-errors.md --apply
python <calc-setup-dir>/scripts/research_library.py index --project-root <root>
```

`init` 和 `supplement` 默认只预览；`--apply` 才写入。`--file` 是初始库中的精确相对文件名，可重复；`--tag` 按文件名/tags 筛选，可重复；`--all` 选择全部可用资料。没有显式选择时，compute 推荐 knowledge，writing 推荐 writing-materials（初始仅 domain-research 的 research-writing.md）；supplement 必须明确选择。
其他写作方法、模板和科研图件素材从各所属 skill 读取，不通过 setup 分发。实际依赖、关联的 asset 和必要许可一并带入，不要求复制整个资料库。

`init` 配置根文档、研究容器、根 Git 和忽略规则，不创建 RQ、Issue 或研究成果，不进行初始提交。compute 创建原始数据/；writing 不创建数据根；`--cluster` 才创建软件配置入口，未提供配置值时如实标为 unavailable，不声称探测通过。profile supplement 只补资料并配置 Git/忽略规则，不建立其他研究容器。

`supplement` 是更低层的仅资料补充接口：不更改根文档或 Git 配置，供已经配置的项目使用。重复补充不更新/覆盖本地修订。同名不同字节报告 conflict；其他缺失项可补齐。必要科学变更和旧布局迁移仍由所属流程处理。

## 索引与元数据

Markdown 使用文件开头 YAML frontmatter；原生 Python/shell/template/LaTeX 使用连续的顶部 # 或 % 注释字段，可保留 shebang 和编码声明。必需字段为 category、summary、tags。可选 dependencies 是相对该资料文件的依赖列表，asset 指向原生载体；原生多文件科研图稿用普通 ZIP 保留内部结构，并由 Markdown 记录描述。PPT 专用素材仍由原 skill 保存。

索引仅读取文件头（上限 64 KiB），不扫描正文。两个 README 以 category 分组，组内按文件名排序，只显示链接和 tags，不展示 summary。README 是派生导航，可显式重建。缺失/损坏元数据的文件列入 warnings，保留原文件；直接文件检索仍可发现，不将缺索引等同于缺资料。

## 输出及失败

stdout 返回单个 JSON，schema_version 为 1。catalog 返回 items/warnings；index 返回索引路径、资料数和 warnings，`--dry-run` 返回预览而不写入。init/supplement 返回具体路径及 add/present/conflict、added/failed 等实际状态；init 另外返回文档、目录和 Git 计划。

参数语法错误由 argparse 写 stderr；已解析请求的操作错误用 JSON 返回。存在冲突、失败或非法输入时退出 2；冲突不覆盖。源依赖缺失/越界、链接路径或不受支持的已有配置在写入前拒绝；复制用完整临时文件独占发布，重试按实际文件状态继续。根 Git 只初始化，不 add/commit；用户既有暂存内容保持。已有管理块出现不同内容时报告配置冲突，不把日常补充当成文档升级或项目迁移。

`.research/initial-library-sources.json` 记录成功带入文件的包版本、来源和输入摘要；它不是研究状态或进度权威。初始化不会自动查找或覆盖上游资料；用户主动要求更新时，calc-rsi 比较整合当前安装包提供的资料。
