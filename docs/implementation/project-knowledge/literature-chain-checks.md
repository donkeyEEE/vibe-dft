# D06：文献到写作代表链

2026-10-26。get-zotero、get-notes、citation-validator、pr-intro 和 literature-review 已改接项目资料。

## 实现与边界

各入口从选定项目总入口、分类/tags 索引进入实际方法正文及必要来源，项目路径不依赖安装目录。
缺资料时按可用证据/定向查证继续，不自动初始化；实际成果默认放 outputs，用户明确指定的目标优先。

- get-zotero 保留只读 artifact、全部附件、coverage、路径解析与隐私、连接/配置和写入授权合同。
  PDF/OCR 阅读策略及连通性/附件实践方法改读 knowledge；原件和 Zotero 不因迁移而写入。
- get-notes 正文模板改读 writing-materials，必需成果 frontmatter 与 artifact 读取合同留 note-contract.md。
- citation-validator 的 manifest 实际区分 always_load 工具合同与 project_materials 方法正文；
  5 个 grade 标识和报告字段保留，方法/案例及困难判断材料来自项目。脚本不自动替 agent 判断等级。
- pr-intro 六步论证方法改读项目版本；输入优先、来源授权、不虚构、argument map 与逐段交互仍由 skill 定义。
- literature-review 检索策略、引用写法和正文模板不再留安装包副本；来源模式、显式调用、Zotero 只读与 Markdown 交付保持。
  calc-to-spec 的限定输出位置同步改为项目 outputs。

## 回归

```bash
/tmp/vibe-dft-knowledge-test-env/bin/python -m pytest plugins/paper-project/tests -q --tb=short --basetemp /var/tmp/vibe-dft-paper-d06
```

242 passed in 16.74s。覆盖 artifact/附件、配置、读写授权与只读路由、Introduction 数据/工作区/模型、交互和包发布资源。
未连接真实 Zotero 或调用实时模型。原 `/tmp/.git/` 是早于本次任务存在的空目录，
私有评测资料拒绝位于任何 .git 祖先下的规则因此正确拒绝默认 tmp fixture。
未移除该目录或放宽 guard，改在 /var/tmp 隔离运行；测试目的与失败/回退断言保持。
原有 get-notes 文档断言遗漏 metadata-only 模式，已按当前真实四模式接口修正。

## 代表链实际行为

`tools/project_knowledge_literature_fixture.py` 建立独立写作项目及本地 GET-only 合成 API，
用正式 get-zotero CLI 执行 doctor/content，产生真实 schema 1 manifest、汇总和逐附件 text artifacts。
它只生成输入与获取结果，不代写笔记或判断支撑等级。

主 agent 验证 schema/item_key/文件存在、全部附件和完整索引页数，分别读取主文与补充说明，
按内容核实角色。随后读取项目模板、引用方法、Introduction 方法和来源边界，
以这些实际资料写出中文研究笔记、限定声明、引用报告和单段引言。
引用提取与报告通过正式脚本；等级由 agent 对照完整来源判断。
只给定的推导足以支持“空间无关常数不改变力”，未编造材料数值、研究结果或普遍时间演化结论。
单段写作输入明确为一次性交付，生成段落按 humanizer embedded mode 检查，未改用户原文或证据条件。

输入是明确标记的合成说明，非真实论文、文献库或科学验收。来源读取、判断与工具结果见
[observations.json](literature-chain-evidence/observations.json)，
[兼容 manifest](literature-chain-evidence/manifest.json) 和 [GET 请求](literature-chain-evidence/requests.json)。

实际输出与来源：

- [笔记](literature-chain-evidence/outputs/literature-notes/ABCD1234.md)
- [引用报告](literature-chain-evidence/outputs/citation-report.md)与[结构化输入](literature-chain-evidence/outputs/citation-input.json)
- [单段引言](literature-chain-evidence/outputs/introduction-paragraph.md)
- [实际项目资料引用](literature-chain-evidence/outputs/used-materials.json)
- [主文](literature-chain-evidence/MAIN1111.txt)与[补充说明](literature-chain-evidence/SUPP2222.txt)

所有研究成果都在临时项目 outputs 中生成，源码证据仅归档样本；附件 artifact 摘要前后不变，
笔记和报告未暴露其本地绝对路径。归档 manifest 仅将私有路径前缀规范化为占位符。
这个样本的完整可读索引无需 PDF/OCR，未声称覆盖实际 DOCX 解析、多段人工批准或真实研究成果。
这些分支由既有确定性回归及后续 D09 的完整行为矩阵分别说明。
