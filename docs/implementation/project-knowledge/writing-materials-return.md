# 写作资料迁回所属 skill

2026-10-26。用户明确要求：writing-materials 的知识全部迁回所属 skill，domain-research 除外。本次调整覆盖早期写作资料统一外移的归属安排。

## 当前归属

- domain-research 的 `research-writing.md` 继续由 calc-setup 初始库分发到项目 writing-materials。
- prl-polishing、big-paper-helper、pr-intro、get-notes、literature-review、citation-validator、nature-response、prl-figure、scholar-evaluation 的写作方法、模板、评价框架及图件素材恢复所属 skill。
- 计算与工具 knowledge 的项目归属保持；项目 outputs、写作工作区及用户自行积累的补充材料保留。
- PPT 素材本已留所属 skill；Cangjie 与 yuanzhuo-skill 保持不变。

初始库撤下 173 个写作分发文件，对应恢复 214 个原始来源文件。15 张 PNG 回到 prl-figure 的 chart-atlas/gallery；10 个 ZIP 的原生成员恢复 figures4papers 目录及相对依赖，保留许可与来源。项目初始库当前为 68 份资料：67 份 knowledge、1 份 writing-materials，不含导航 README。

[逐项迁回映射](writing-materials-return.json)保存原始来源、哈希及分发文件与来源的对应关系。当前分发来源由 calc-setup 的 provenance.json 维护。

## 证据边界

D02–D07 与 D09 历史报告按实际运行时点保留。其中“写作方法从项目库消费”和“ZIP 由初始库分发”的结果不证明迁回后的实现；本次具体检查由执行者如实记录。不因本次归属调整改变 D08 或全局 Spec 状态，也不迁移真实用户项目。

## 本次检查

主代理记录的[检查结果](writing-materials-return-checks.json)：214 个恢复源的 SHA-256 与权限一致，4 个 manifest 的 105 条路径有效；初始库来源与依赖检查通过。初始化/索引、写作资料、笔记、Introduction 与写作工作区定向检查为 45 passed；路径、roster、Zotero 路由和综述交接检查为 7 passed。另有 2 项路径/边界检查与上述范围重叠，不累加为总数。

Cangjie/yuanzhuo-skill 的 166 个文件与 PPT 两技能的 12,365 个文件保持不变。214 个恢复源均符合对应发布构建器的文件筛选规则；本次未重新打包或全量回归。更新后的 current 清单为 13,062 个插件文件、1,764 条静态边，静态清单不等于运行证明。
