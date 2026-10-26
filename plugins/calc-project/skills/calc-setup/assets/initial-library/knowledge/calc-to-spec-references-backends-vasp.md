---
category: "科学知识"
summary: "VASP 科学设置、数值参数与下游产物的作用区分"
tags: ["VASP", "DFT+U", "SOC", "参数选择"]
dependencies: []
---

## 设计证据

读取已接受的 RQ 决策、材料特定计算记录、批准的结构和元素顺序、相关既有 Runs 及可用 VASP 能力。依据已接受的 RQ 和已核实证据确定计算类型及材料参数。通用或项目模板只提供基线，不能证明其中数值对本 Spec 物理有效。


## 需记录的承诺

- 明确弛豫、SCF、非自洽能带、SOC、DFT+U 或 VASP Wannier pre-run 范围及各 Task 在 DAG 中的作用。
- `ENCUT`、k 点密度、`ISPIN`/`MAGMOM`、展宽影响科学解释或可比性时，记录其值。`LORBIT`、`LWAVE` 或 `LCHARG` 影响目标可观测量或声明的下游交接时，也须记录；其他情况下这些输出控制属于执行参数，按研究任务指定产物及下游需要确定。
- SOC 记录所选非共线可执行文件及 `LSORBIT`、`SAXIS`、对称性承诺。
- DFT+U 的每个按元素索引的数组须绑定选定 POSCAR/POTCAR 元素顺序。
- 声明 Task 完成要求及必要交接产物。按研究任务目的选择收敛或质量证据，保留所选材料特定来源及影响科学含义的偏离。

物理设置缺失或冲突时先调研。不得从通用基线推断数值或将 RQ 扩展为新参数研究。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/vasp.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/vasp.md)
