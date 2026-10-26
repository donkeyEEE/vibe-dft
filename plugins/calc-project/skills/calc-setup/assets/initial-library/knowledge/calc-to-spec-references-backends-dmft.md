---
category: "科学知识"
summary: "DFT+DMFT 子空间、方法可比性与收敛诊断"
tags: ["DMFT", "关联子空间", "收敛"]
dependencies: []
---

## 设计证据

读取已接受 RQ 决策、当前科学阶段计划、项目 DMFT 参数记录、PLO/local-orbital 记录、
相关既有 Runs 以及已知自能或收敛失败。对 PM/no-spin 与 magnetic/spin 范围、one-shot
与 charge-self-consistent 范围、关联子空间、PLO/local-orbital 基与轨道顺序、投影窗口、
`U`/`J`、double counting、相互作用约定、求解器设置、所需 observable、完成要求及适用的停止准则，
根据研究目标、既有结果与可核对证据确定。


## 方法条件与诊断

- 将每项 DMFT 任务绑定到所选子空间、基、轨道顺序、投影窗口、相互作用、求解器和解释范围。
- 说明决定验收的收敛 observable，如相关 DMFT 迭代、杂质占据、双占据或自能量，并使用项目
  已记录准则；按研究目的选择能够判断数值可信度的诊断。
- 当需要杂质谱函数、自能 MaxEnt、自能 Pade 或收敛图时，声明该判断所需的轻量后处理结果。
  HDF5 处理仍属执行事项。
- 只要下游比较依赖既有计算或后处理选择，就保留明确 provenance。

不同 PLO/local 基、double counting、`U`/`J` 或相互作用形式之间的物理可比性须有
相应依据；是否开展此类跨方案比较由研究目的决定。冲突证据或含糊的收敛判断先调研，
通用模板不能提供缺失科学数值。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/dmft.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/dmft.md)
