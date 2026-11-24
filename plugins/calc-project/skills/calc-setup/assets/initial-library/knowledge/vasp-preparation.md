---
category: "科学知识"
summary: "VASP 参数作用与按原子身份建立磁矩映射"
tags: ["VASP", "MAGMOM", "参数选择"]
dependencies: []
---

Spec 确定计算类型、结构与元素顺序、方法条件、目标磁序和必要的可比性要求，包括适用的 SOC 或 DFT+U 承诺。未显式指定的执行参数，如 `ENCUT`、k 网格、电子阈值和展宽设置，依据研究任务用途、适用计算规范和已有证据选择，记录在 Run inputs 中；模板提供实现基线，不能单独证明数值适用。Spec 显式值与用户要求继续有效；选择可能改变研究判断、依据不足或科学承诺冲突时，回到当前科学设计核对。`LORBIT`、`LWAVE` 和 `LCHARG` 按 Task 产物及下游交接需要确定。

若磁性含义取决于原子身份或顺序，必须明确建立准备后按索引排列的 `MAGMOM` 赋值与 Spec 批准的位点或层磁矩之间的映射。可以选择任何可复现的证据形式；逐原子表格并非必需。物理顺序尚未确定时，修复渲染缺陷不能替代物理含义的确定。总磁矩较小或下游 Run 成功都不能证明顺序符合预期。

## 资料来源

[plugins/calc-project/skills/calc-execute/references/backends/vasp/common.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-execute/references/backends/vasp/common.md)
