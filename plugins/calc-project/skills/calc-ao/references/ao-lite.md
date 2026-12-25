# AO Lite 本地使用

本地文档是唯一事实来源。以当前调用项目的 `AGENTS.md` 和项目内安装的技能为准。以下命令从本技能目录执行，`$root` 为项目根目录绝对路径。Windows 可用 `python`。首次使用需要 Python 3.11+、SQLite 和网络。完整计算项目初始化会调用启动入口。

```sh
python scripts/launch.py --project "$root" status
python scripts/launch.py --project "$root" start
python scripts/launch.py --project "$root" snapshot
python scripts/launch.py --project "$root" stop
```

运行环境按[版本清单](../requirements.txt)校验。首次可在 `--project` 前传 `--python <解释器绝对路径>` 指定已有环境，或设置 AO_LITE_PYTHON。只验证该解释器，不向其中安装。未指定时复用已有兼容环境，否则优先用 Conda 创建隔离环境，未安装 Conda 时用 venv。运行文件、环境定位和本机服务凭据位于用户目录 `.ao-lite/`，也可用 AO_LITE_HOME 指定隔离目录。完整链接仅交给当前用户，不写入项目文档或公共日志。不要分享 service-v2.json。

服务仅监听本机。智能体执行 start 启动或复用服务，直接返回完整链接，保留 # 及后面的内容。open 是兼容别名。两个命令均不打开浏览器。复用服务时按当前调用项目读取列表。无登录自启动、文件监听、自动注册或查询时同步。停止会影响共用服务的项目，按用户要求操作。API 不兼容时报告并提示重启或升级。

## 用户指定项目

调用项目持有一份集中库 `.research/ao/research.db`，按来源根目录隔离记录。项目列表只从调用项目的 AGENTS.md 读取。未登记时网页列表为空。来源可以是调用项目自身，也可以是另一个带 AGENTS.md 和 .research 的只读目录，无须安装技能。跨项目操作始终保留调用项目作为 --project。来源的旧数据库不会被读取或更新。网页使用调用项目的本体。来源路径变更后须重新指定并导入。

仅在用户指定后用 add 登记。仅登记不导入。用户要求注册项目内容时，由智能体明确执行首次完整导入。后续按任务选取文档。省略 --target 时只操作调用项目自身。

```sh
python scripts/launch.py --project "$root" add "$target" --name SOT
python scripts/launch.py --project "$root" rebuild --target SOT
python scripts/launch.py --project "$root" snapshot --target SOT
```

## 由智能体选择更新范围

允许文档和图谱暂时不一致。服务不监听文件，不定时扫描，不在查询时更新。智能体决定何时调用 sync 及要处理的文件。路径相对来源根目录，使用正斜杠。Run 变化提交所属 Spec。删除须明确列出。不要传 tracker.json 或原始计算数据。

```sh
python scripts/launch.py --project "$root" sync --target SOT --update .research/RQS/RQ-001-demo/RQ.md
python scripts/launch.py --project "$root" sync --target SOT --delete .research/RQS/RQ-001-demo/specs/SPEC-001-test.md
```

增量更新时未能解析的文档保留原有记录，其余可解析文档继续导入。缺少父记录或依赖时保留节点，暂不绘制缺失端点的连线。智能体读取 warnings 核对跳过的文档和暂缺关联。页面不展示数据提示。路径越界、来源不可访问或数据库异常时停止写入。

完整重建只在用户指定时执行。它会重新读取选定来源的 .research/RQS 和 .research/outputs/results-*/ 文档，以本次可解析的记录替换该来源在集中库中的数据。已移除或无法解析的文档不再出现在该来源的重建结果中。其他来源和本地文档不变。无历史快照。查询时用 doc_path 和 source_line 回查原文。

## 项目本体

[标准模型](../ontology/research.yaml)随技能提供。项目可以添加术语或按 id 覆盖语义层定义。导入仅在用户明确要求时执行，先导出原定义。导入文件使用原生 AO YAML，兼容本地五类科研实体映射。列属性列表按术语整体覆盖。项目文件保存在 .research/ao/ontology.local.yaml。替换已有文件需明确授权并加 --replace。扩展术语没有实例映射时只展示定义。SQL 属性保留定义，服务不执行导入的 SQL。

```sh
python scripts/launch.py ontology --project "$root" export "$backup"
python scripts/launch.py ontology --project "$root" import "$candidate"
```
