---
category: "工具知识"
summary: "writing the `LDAU*` or `MAGMOM` lines of a VASP INCAR. For *which* U value to pick and *what* initial moment to use (the chemistry), see `knowledge/hubbard-u-and-magnetism.md`; this file is the VASP syntax and the array-length rules."
tags: ["VASP", "操作", "排障"]
dependencies: ["hubbard-u-and-magnetism.md"]
---

> 适配说明：本文保留 AICC 的方法与经验作为可选择的参考；参数和操作示例不替代当前 Spec、证据或项目配置。重启、清理与输入调整在新的尝试副本中实施，历史 Run 和来源文件保持只读；资源与远程操作遵循执行入口的授权。

# Setting DFT+U and MAGMOM in VASP

> Load this when: writing the `LDAU*` or `MAGMOM` lines of a VASP INCAR. For *which* U value to pick and *what* initial moment to use (the chemistry), see [knowledge/hubbard-u-and-magnetism.md](hubbard-u-and-magnetism.md); this file is the VASP syntax and the array-length rules.

## DFT+U (Dudarev scheme: `LDAUTYPE=2`, only U−J matters)

One entry per POSCAR species, in order:

```ini
LDAU      = .TRUE.
LDAUTYPE  = 2
LDAUL     = 2 -1        # l per species (-1 = no U); 2 = d, 3 = f
LDAUU     = 3.9 0.0
LDAUJ     = 0.0 0.0
LMAXMIX   = 4           # 6 for f-electrons — required for +U density mixing
```

(U values: [knowledge/hubbard-u-and-magnetism.md](hubbard-u-and-magnetism.md). e.g. Fe d = 5.3, Ce f = 4.5–5.0 with `LDAUL=3`, `LMAXMIX=6`.)

**Array-length rule (the common bug):** `LDAUL`/`LDAUU`/`LDAUJ` must match **each calculation's own
species list**. A gas-phase reference box without the +U element still needs correctly sized arrays
(all `-1`/`0.0`) or the whole `LDAU` block removed — `uv run scripts/check_inputs.py` checks the lengths.
Never mix +U and non-+U total energies in one reaction expression without a documented correction.

## MAGMOM

```ini
MAGMOM = 4*5.0 6*0.0    # counts sum to the atom total, same order as POSCAR
```

Start from the high-spin formal-oxidation-state value and let it relax (the value table and the
relax-down / AFM-pattern reasoning are in [knowledge/hubbard-u-and-magnetism.md](hubbard-u-and-magnetism.md)). For AFM,
write explicit ± per sublattice. After convergence, compare moments to the initialization; if a known
magnet collapsed to ~0 μB, restart from high-spin or a converged magnetic `CHGCAR`. Report converged
moments, not the initial guess.


## 来源与适配

改编自 [AICC / tools/vasp/references/u-values-magmom.md](https://github.com/JCLiuGroup/AI-Computational-Chemist/blob/e27b555ecfee3a7b66472c19c93b01ad0a1ccae1/tools/vasp/references/u-values-magmom.md)，The AICC authors (JCLiu Group, Nankai University)，2026。许可：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。本版本增加项目元数据及执行权威说明，将安装路径改为项目资料或固定版本来源链接。原始引文及来源支持范围保留；本次迁入不表示已在本项目复现。
