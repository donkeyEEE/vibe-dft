---
category: "科学知识"
summary: "NAMDwithSOC 1.5.2 自旋表象及能带字段的来源约定"
tags: ["NAMDwithSOC", "SOC", "能带窗口"]
dependencies: []
---

## 表象承诺

NAMDwithSOC 1.5.2 的 `couplings.f90` 从 `inp%SOCTYPE` 初始化 `olap%ISPIN`，并拒绝解析所得自旋分量数不匹配的 WAVECAR。输入表象对应如下：

- `SOCTYPE=1`：自旋绝热（spin-adiabatic），使用 `BMIN/BMAX`；每行 `INICON` 为 `time_index band`。
- `SOCTYPE=2`：自旋透热（spin-diabatic），使用 `BMINU/BMAXU` 和 `BMIND/BMAXD`；每行 `INICON` 为 `time_index band spin`。

VASP 6.5 非共线 SOC 计算的 `OUTCAR` 可能报告 `ISPIN = 1`，而 WAVECAR 保存旋量系数。已核实适用于该情形的是自旋绝热 `SOCTYPE=1` 分支。仅有 `LSORBIT=.TRUE.` 或 `LNONCOLLINEAR=.TRUE.` 不能证明应采用 `SOCTYPE=2`。

探索测试选择代表性快照检查有效 `ISPIN`、`NKPTS`、`NBANDS`、`LSORBIT`、`LNONCOLLINEAR`、能带索引及占据。生产轨迹验收前，须确认所有纳入帧的表象与能带兼容；根据轨迹和可观测量选择证据。Spec 须使 `SOCTYPE`、能带字段及 `INICON` 列含义一致。表象不确定或版本证据不完整时，设计决策仍未解决。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/namd.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/namd.md)
