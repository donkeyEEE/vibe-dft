# D07：剩余消费者与资料边界

2026-10-26。剩余活动入口已完成本阶段改接；旧项目迁移与完整验收留 D08/D09。

## 变更

- liteparse 保留 CLI/Python/JSON/batch 接口，解析器选择、OCR/格式方法改读项目 knowledge。
- big-paper-helper 的 atoms 和 prl-figure/prl-polishing 同主题卡片只在 setup 初始库分发，
  consuming skill 的路由/manifest 明确以项目根解析 `.research/...`；先选 tags，再读取正文和来源。
- 图件的设计/布局/图例方法、科研预览和 10 份原生集合由项目 writing-materials 提供。
  从元数据说明定位 ZIP，在 outputs 解包保持成员依赖后使用；文档不将说明页当作可执行脚本。
  Python/R 偏好、生产 CSV/QA 模板、绘图 helper 与显式外部 API 路由合同仍留原 skill。
- nature-response 的方法/案例和三个原生 LaTeX 模板改接项目版本；intake、事实约束、状态、
  格式宏、备份/标红和 QA 协议保留。未声称环境没有执行的 LaTeX 编译已通过。
- prl-polishing 写作工作区位于 outputs，方法检索实际读取平铺 writing-materials，
  标签/文件名/summary 选候选后读正文，未命中可正文搜索，遗漏索引不隐藏文件。
  已确认习惯写入项目 writing-style.md，保留自由正文和旧记录；工作稿和快照继续按用户决定更新。
- ScholarEval 读取项目方法，实际采用的权重写成 JSON 并传 `--weights`；固定 dimension/数值工具接口保留。
  [合成权重样本](evaluation-method-example.json)从项目方法读 0.65/0.05 权重，正式 CLI 输出 3.60，与指定权重一致。
- log2ob 无独立知识正文迁出，新增研究记录定位指针；日期、草稿确认及 Obsidian 写入工具/授权保持。

本阶段将 188 份完整迁出文件从原 skill 移除，21 份混合文件保留固定协议并指向项目方法。
原生集合的多成员结构和许可能在初始库追溯；不需要 reference 或 .scratch 运行。

## 用户明确保留范围

`python tools/verify_skill_owned_ppt_materials.py`：ppt-master 与 paper2ppt 的全部 12,365 个文件，
字节、模式和文件集合与启动快照一致。没有将 PPT 素材或专用方法复制进项目库。
该脚本使用当前任务的启动快照，不将后续重扫覆盖为新的原始基线。

`python tools/verify_protected_skills.py`：Cangjie 和 yuanzhuo-skill 的 166 个文件保持不变。
PPT 的 terminology 副本仍由 paper2ppt 消费，项目中的非 PPT 副本来源单独保留；不因同名而删除用户保留项。

## 验证

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python -m pytest plugins/paper-project/tests plugins/skill-incubator/tests plugins/skill-incubator/skills/prl-polishing/tests -q --tb=short --basetemp /var/tmp/vibe-dft-d07-final
```

250 passed in 35.32s。包含 Paper 既有回归、更新后的单源卡片来源/manifest 断言、Paper/Incubator 发布包与边界，
以及新增的五项真实工作区行为：过时索引与正文检索、缺资料不初始化、风格反馈保留自由正文和旧状态、
outputs 稿件/非覆盖快照、旧布局和越界路径拒绝。没有通过创建旧路径别名或放宽来源断言掩盖迁出。

`git diff --check` 通过。初始库清单仍为 250 个本仓库原始来源、30 个 AICC 来源，
240 个分发文件、215 份逻辑资料；迁出不改变已经审阅的来源内容/许可。
本阶段包测试为本地打包检查，没有安装、发布、真实库或远程修改。
