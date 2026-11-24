---
category: "科学知识"
summary: "交换参数能量映射的模型、键计数与拟合诊断"
tags: ["磁性", "交换参数", "能量映射"]
dependencies: []
---

## 设计证据

读取已接受的 RQ 决策、批准的结构与磁构型、相关已算或计划计算的能量、对称性/等价性证据及既有模型证据。依据 RQ 和证据确定 Hamiltonian、拟合未知量、模拟胞、构型集合、参考能量约定、相互作用截断、键等价假设及验收准则。覆盖范围和敏感性研究由研究目标决定。


## 模型承诺与诊断选项

- 声明 Hamiltonian、拟合未知量、模拟胞、磁构型和参考能量约定。
- 声明周期性键计数方法及其避免重复计数的约定。
- 按推断需要选择诊断：设计矩阵、矩阵秩、重复行、构型覆盖范围，或相对于拟合未知量的独立方程数可用于发现信息缺口。
- 拟合残差或 RMSE 可评估拟合质量；记录单位及诊断解释的依据。

报告重复行和秩亏，不能将其计作新增约束。恰定子集的零 RMSE 不能单独证明交换参数可靠，为获得预期拟合符号而选择子集不构成有效验证。数值符号或小残差也不能单独证明磁基态。界面键等价性、模型、截断及物理解释均须作为有证据支持的建模选择明确记录。

## 资料来源

[plugins/calc-project/skills/calc-to-spec/references/backends/energy-mapping.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-to-spec/references/backends/energy-mapping.md)
