---
category: "科学知识"
summary: "VASP、Wannier90、TB2J、VAMPIRE 磁性链的证据关联"
tags: ["磁性", "VASP", "Wannier90", "TB2J", "VAMPIRE"]
dependencies: ["calc-to-spec-references-backends-wannier90.md"]
---

## 设计证据

读取已接受的 RQ 决策、批准的结构来源、相关既有 Runs 和方法能力记录。目标磁序依赖原子身份或顺序时，建立结构原子、按索引排列的 `MAGMOM` 与目标位点或层磁矩之间的无歧义映射。按风险选用简明分组、确定性检查、逐原子表或其他无歧义证据。映射未明时先查明结构与磁序含义。依据已接受的 RQ 和证据确定实际需要的 Task、依赖、条件、材料设置、Wannier 子空间、TB2J 模型选择、VAMPIRE 可观测量及适用的停止准则。


## 候选 DAG 与证据

研究判断需要时，分别声明以下 Task：

1. VASP SCF：按其 Purpose 所需的声明准则验收，并保留下游需要的原始 `OUTCAR` 最终 `E-fermi`。
2. 基于 SCF 的 VASP 能带：以批准的自旋分辨能带证据及必要交接产物验收。
3. VASP-to-Wannier pre-run：以自旋分辨 `.amn`、`.mmn`、`.eig` 和生成的 `.win` 接口文件验收。
4. 自旋分辨 Wannier90：以两份非空 `*_hr.dat`、`*_centres.xyz`、能带数据及判断所需拟合证据验收。
5. TB2J：以所选自旋文件、`exchange.out` 及 VAMPIRE 所需模型交接验收。
6. VAMPIRE：按声明的可观测量及适用完成准则验收，证据须关联不可变的 TB2J 来源模型。

记录结构、磁性原子/轨道、费米约定、自旋表象、`wann2J.py` 参数及所选 TB2J k mesh。Wannier `mp_grid` 不决定 TB2J mesh。根据可能影响研究结论的不确定性选择敏感性证据。
选择最终逐自旋窗口时，参考 [Wannier90 窗口方法](calc-to-spec-references-backends-wannier90.md)。


## 磁序边界

记录足以复现批准映射的证据；简明表示已无歧义时无需固定表格。原子编号未必遵循几何层顺序，固定符号模式不能直接跨结构沿用。近零总磁矩、完成的 VASP Run 或收敛的下游 TB2J 结果不能证明目标层磁序。物理含义未确定时，阶段模板和历史案例均不能提供默认值。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/magnetic.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/magnetic.md)
