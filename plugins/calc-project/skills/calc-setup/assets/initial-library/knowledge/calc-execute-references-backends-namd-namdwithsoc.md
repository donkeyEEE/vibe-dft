---
category: "工具知识"
summary: "NAMDwithSOC 1.5.2 表象、快照命名和错误类别"
tags: ["NAMDwithSOC", "1.5.2", "表象", "快照"]
dependencies: []
---

## 表示约定

在 NAMDwithSOC 1.5.2 中，`couplings.f90` 初始化 `olap%ISPIN = inp%SOCTYPE`，并在解析的自旋分量数不匹配时拒绝 WAVECAR。`fileio.f90` 定义以下两种表示：

- `SOCTYPE=1` 表示 spin-adiabatic（自旋绝热），使用 `BMIN/BMAX`，每行 `INICON` 的格式为 `time_index band`。
- `SOCTYPE=2` 表示 spin-diabatic（自旋透热），使用 `BMINU/BMAXU` 和 `BMIND/BMAXD`，每行 `INICON` 的格式为 `time_index band spin`。

对于 VASP 6.5 非共线 SOC 来源，`OUTCAR` 可能报告生效的 `ISPIN =
1`，而 WAVECAR 存储 spinor 系数。已核实的选择是此情形使用自旋绝热 `SOCTYPE=1`。`LSORBIT=.TRUE.` 或 `LNONCOLLINEAR=.TRUE.` 不能证明应使用 `SOCTYPE=2`。不同设置或未定的 WAVECAR 表示方式需要对应版本和文件证据。

## 快照布局

耦合来源使用 `I0.<len(NSW)>` 格式化快照索引。`NSW=5` 时，准确布局为 `RUNDIR/1/WAVECAR` 到 `RUNDIR/5/WAVECAR`；五个目录名各为一位数，Run 需要四个耦合区间。其他 `NSW` 值须依据已安装来源推导位宽，或先通过小型接口测试确定，再渲染准确暂存路径。不能把 VASP 四位数字格式当作依据。

失败时保留完整日志和暂存内容。针对性扫描将 `File I/O
error`、`No. of spin components does NOT match`、fatal、abort 和 segmentation 标记作为失败证据。这些标记只指出预检类别，不能直接确定修补办法；缺少信息或存在相互竞争的诊断时，需要进一步定位根因。

## 资料来源

[plugins/calc-project/skills/calc-execute/references/backends/namd/namdwithsoc.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/calc-project/skills/calc-execute/references/backends/namd/namdwithsoc.md)
