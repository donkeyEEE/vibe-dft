---
category: "科学知识"
summary: "自旋分辨 Wannier 外窗、冻结窗与子空间诊断"
tags: ["Wannier90", "冻结窗口", "NUM_WANN"]
dependencies: []
---

## 设计证据

读取已接受的 RQ 决策及每个相关自旋通道的可用证据。Bandrange、投影特征、冻结态数、WOUT 诊断及 VASP-versus-Wannier 拟合可支持子空间选择，也可成为探索 Task 的输出。根据目标子空间和研究用途选择所需证据。依据 RQ 和证据确定目标子空间、投影、分别指定的外窗口与冻结窗口边界、拟合准则及适用的停止规则。


## 承诺与验收

逐自旋通道记录所选科学承诺，并按目标用途选择验收证据：

- 外窗口和冻结窗口边界；
- `NUM_WANN`、投影集合及冻结态数兼容性；
- 评估目标子空间或下游用途需要时，提供 WOUT 诊断或自旋分辨 VASP-versus-Wannier 拟合证据。

任一 k 点的冻结窗口态数超过 `NUM_WANN` 时，设计不合格。窗口改变或跨自旋共用需保留其物理依据。仅有 Bandrange 可能仍无法确定子空间特征或插值质量；成功的 Wannier90 Run 或宽 pre-run 窗口也不能单独证明物理适当性。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/wannier90.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/wannier90.md)
