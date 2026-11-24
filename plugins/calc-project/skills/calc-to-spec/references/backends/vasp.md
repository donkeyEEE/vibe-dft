# VASP 科学设计

设计本 backend 时，按[项目资料协议](../../../../resources/project-library.md)定位并读取项目方法及来源。
初始主题入口为 `.research/knowledge/calc-to-spec-references-backends-vasp.md`；项目改名后以实际索引和正文为准。

## Spec 记录合同

明确计算分支、Task Purpose、结构与元素顺序、影响科学含义或可比性的 ENCUT/k 点/ISPIN/MAGMOM/展宽、SOC 与 DFT+U 承诺。LORBIT/LWAVE/LCHARG 影响目标或下游交接时由 Spec 固定，否则由 calc-execute 按产物需要确定。声明验收和上游交接；不得从模板猜数值。

读取已接受 RQ、当前相关记录与可核对来源。方法资料可以迭代，当前科学承诺仍由 Spec 拥有；
有冲突时说明，以当前 Spec 为准。科学设计变更按本 skill 的设计模式及发布/替换要求处理。
