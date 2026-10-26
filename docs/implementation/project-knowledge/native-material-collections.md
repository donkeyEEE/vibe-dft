# 科研图稿多文件资料的历史分发接口

> 已撤回：2026-10-26 用户要求写作素材除 domain-research 外全部迁回。10 份 figures4papers ZIP 及其导航已从初始库移除，原生脚本、图件与依赖恢复到 prl-figure 的 assets/figures4papers/；15 张预览也恢复所属 skill。下文保留早期分发设计记录，不能作为当前接口使用。详见[迁回说明](writing-materials-return.md)。

用户已明确要求 PPT 素材留在所属 skill。早期生成的 41 份 PPT workspace 迁出包及对应元数据已撤回；本接口现在只用于 10 份 figures4papers 科研图稿示例，不用于 PPT。

每份科研图稿示例在 writing-materials/ 保存一个 ZIP 及同名 Markdown 阅读记录。记录包含 category/summary/tags 和指向 ZIP 的 asset 字段；资料目录保持平铺，不增加稳定 ID。包内的脚本、数据模块和预览图保留原生名字、相对路径、字节和权限，避免打断脚本间导入或混淆预览与本次执行结果。

使用时先读取记录、列出 ZIP 成员，按需阅读脚本及预览，再在本次任务目录展开所选项目版本。包内文件的相对路径按普通文件规则解析。实际研究使用自己的数据和条件；来源案例数值不能当作当前研究证据。可编辑展开的原生文件，再把可复用的修订保存到项目资料包；保留依赖和来源许可。

每包包含 LICENSE.txt 和 SOURCE.md。provenance.json 记录原生成员的来源版本、SHA-256、mode 及 Python/外部运行依赖。普通 ZIP 工具即可读取或编辑，不引入读取服务。D03 初始化时需把元数据记录所指 asset 一并带入；D06 图稿入口将消费项目版本。

PPT 原生 workspace、图表、图标、视觉比较资料及其运行工具继续留在原 skill。既往 PPT 校验报告是撤回前的历史检查，不构成本轮项目资料库的验收证据。
