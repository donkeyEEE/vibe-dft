---
category: "科学知识"
summary: "固定电荷方向 SOC-MAE 比较及磁矩基底"
tags: ["VASP", "SOC", "MAE", "SAXIS"]
dependencies: []
---

## 设计证据

读取已接受的 RQ 决策、来源 SCF 和电荷密度来源、化学晶胞、晶格常数及材料特定 VASP 设置。依据已接受问题和证据确定比较方向、`MAGMOM`、截断、k mesh、Hubbard 参数、电子收敛设置、旋量 `NBANDS` 及报告能量差的约定。按研究目标和材料证据决定是否增加方向或角度扫描。


## 固定电荷可比对的承诺

1. 两个方向 Task 使用同一选定 SCF 电荷密度，并采用 `ISTART=0` 和 `ICHARG=11`。
2. 两者均采用 `LSORBIT=.TRUE.`、`ISYM=-1` 及所选旋量 `NBANDS`。
3. `LSORBIT=.TRUE.` 时，每个离子的 `MAGMOM` 在 `SAXIS` 定义的旋量空间基底中有三个分量。默认 `SAXIS` 对应笛卡尔基底；即使初始磁矩共线，也须保留三个分量。
4. 两者物理输入除所选 `SAXIS` 方向外完全相同。
5. Spec 明确能量约定，例如 `MAE = E[100] - E[001]`，并要求按同一约定报告结果及单位。

不同化学晶胞或晶格常数本身不能证明纯界面效应。采用固定电荷方法时，保留解释比较所需的来源 Task 与方向输入 provenance。未决选择先调研并保留相应证据。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/vasp-mae.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/vasp-mae.md)
