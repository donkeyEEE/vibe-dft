# 四插件资源目录快照

生成命令：`python tools/inventory_project_knowledge.py`。仅读取 plugins；不读取 reference。

文件数包含插件源码、测试、构建资料与资源，不等于发布包文件数。消费者边是静态证据，不是运行轨迹；未命中不表示无消费者。路径字面量不等于实际读取。

| Skill | 文件数 | 所属一级目录及文件数 |
|---|---:|---|
| `plugins/calc-project/skills/ask-lyz` | 2 | (入口文件): 1, agents: 1 |
| `plugins/calc-project/skills/calc-execute` | 35 | (入口文件): 1, agents: 1, references: 21, scripts: 5, tests: 7 |
| `plugins/calc-project/skills/calc-issue` | 3 | (入口文件): 1, agents: 1, references: 1 |
| `plugins/calc-project/skills/calc-report` | 2 | (入口文件): 1, agents: 1 |
| `plugins/calc-project/skills/calc-review` | 12 | (入口文件): 1, agents: 1, references: 9, tests: 1 |
| `plugins/calc-project/skills/calc-rq` | 4 | (入口文件): 1, agents: 1, references: 1, tests: 1 |
| `plugins/calc-project/skills/calc-rsi` | 5 | (入口文件): 1, agents: 1, references: 1, scripts: 1, tests: 1 |
| `plugins/calc-project/skills/calc-setup` | 85 | (入口文件): 1, agents: 1, assets: 73, references: 5, scripts: 2, tests: 3 |
| `plugins/calc-project/skills/calc-ssh` | 5 | (入口文件): 1, agents: 1, references: 1, scripts: 1, tests: 1 |
| `plugins/calc-project/skills/calc-to-spec` | 11 | (入口文件): 1, agents: 1, references: 8, tests: 1 |
| `plugins/calc-project/skills/domain-research` | 3 | (入口文件): 1, agents: 1, tests: 1 |
| `plugins/calc-project/skills/show-cot` | 2 | (入口文件): 1, agents: 1 |
| `plugins/osm-project/skills/log2ob` | 3 | (入口文件): 1, agents: 1, scripts: 1 |
| `plugins/paper-project/skills/big-paper-helper` | 40 | (入口文件): 1, agents: 1, references: 38 |
| `plugins/paper-project/skills/citation-validator` | 12 | (入口文件): 2, agents: 1, evals: 1, references: 4, scripts: 1, static: 3 |
| `plugins/paper-project/skills/get-notes` | 3 | (入口文件): 1, agents: 1, references: 1 |
| `plugins/paper-project/skills/get-zotero` | 12 | (入口文件): 1, agents: 1, references: 5, scripts: 5 |
| `plugins/paper-project/skills/liteparse` | 7 | (入口文件): 1, agents: 1, references: 4, scripts: 1 |
| `plugins/paper-project/skills/literature-review` | 9 | (入口文件): 1, agents: 1, assets: 1, references: 1, scripts: 5 |
| `plugins/paper-project/skills/pr-intro` | 13 | (入口文件): 2, agents: 1, evals: 2, references: 5, scripts: 3 |
| `plugins/paper-project/skills/prl-figure` | 124 | (入口文件): 2, agents: 1, assets: 86, evals: 1, references: 25, scripts: 4, static: 5 |
| `plugins/paper-project/skills/yuanzhuo-skill` | 128 | (入口文件): 1, agents: 1, references: 126 |
| `plugins/skill-incubator/skills/cangjie-skill` | 38 | (入口文件): 2, agents: 1, references: 35 |
| `plugins/skill-incubator/skills/nature-response` | 18 | (入口文件): 2, agents: 1, references: 10, static: 2, templates: 3 |
| `plugins/skill-incubator/skills/paper2ppt` | 28 | (入口文件): 6, agents: 1, licenses: 1, references: 5, scripts: 2, static: 10, workflows: 3 |
| `plugins/skill-incubator/skills/ppt-master` | 12337 | (入口文件): 6, agents: 1, references: 155, scripts: 270, templates: 11883, workflows: 22 |
| `plugins/skill-incubator/skills/prl-polishing` | 60 | (入口文件): 4, agents: 1, references: 29, scripts: 1, static: 24, tests: 1 |
| `plugins/skill-incubator/skills/scholar-evaluation` | 6 | (入口文件): 1, agents: 1, references: 1, scripts: 3 |

## 插件共享与发布层

- `plugins/calc-project`：skill 目录之外 29 个文件；精确路径见 paths.tsv。
- `plugins/osm-project`：skill 目录之外 1 个文件；精确路径见 paths.tsv。
- `plugins/paper-project`：skill 目录之外 17 个文件；精确路径见 paths.tsv。
- `plugins/skill-incubator`：skill 目录之外 8 个文件；精确路径见 paths.tsv。
