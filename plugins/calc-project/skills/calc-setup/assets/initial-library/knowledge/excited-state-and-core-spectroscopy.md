---
category: "科学知识"
summary: "UV-Vis/TDDFT, XAS/core-level spectra, oscillator strengths, broadening, energy alignment, spin-orbit effects, GW/BSE context, and how to compare computed spectra to experiment independent of code syntax."
tags: ["科学方法", "excited-state-and-core-spectroscopy"]
dependencies: []
---

> 适配说明：本文保留 AICC 的方法与经验作为可选择的参考；参数和操作示例不替代当前 Spec、证据或项目配置。重启、清理与输入调整在新的尝试副本中实施，历史 Run 和来源文件保持只读；资源与远程操作遵循执行入口的授权。

# Excited-State and Core Spectroscopy

> Covers: UV-Vis/TDDFT, XAS/core-level spectra, oscillator strengths, broadening, energy alignment, spin-orbit effects, GW/BSE context, and how to compare computed spectra to experiment independent of code syntax.

Engine-specific input lives in [tools/cp2k/references/tddft-xas.md](https://github.com/JCLiuGroup/AI-Computational-Chemist/blob/e27b555ecfee3a7b66472c19c93b01ad0a1ccae1/tools/cp2k/references/tddft-xas.md), Gaussian excited-state references, or other code skills. This file is the interpretation and workflow layer.

## Spectrum types

| Observable | Typical method | Main caveats |
|---|---|---|
| UV-Vis valence excitations | TDDFT, sTDA, delta-SCF, GW/BSE | functional dependence, charge-transfer error, conformers, solvent |
| XAS / core excitation | TDDFT/XAS, core-hole, transition-potential, GW correction | edge/atom selection, core-hole treatment, energy shifts |
| photoemission / quasiparticle gap | GW, delta-SCF, Koopmans-like estimates | empty-state convergence, alignment, screening |
| spin-orbit split spectra | SOC-TDDFT or relativistic response | spin state and relativistic treatment |
| NMR/EPR response | response/shielding/hyperfine methods | reference compounds, core/relativistic treatment |

## Ground-state prerequisites

Spectroscopy starts from a ground-state model:

- correct structure, conformer, phase, surface, solvation, and temperature model;
- converged charge/spin/magnetic state;
- documented functional, basis/potential, U/hybrid choices;
- enough virtual space if the method expands into unoccupied states;
- no unresolved SCF or geometry artifacts.

If the ground state is wrong, a sophisticated spectrum only explains the wrong model.

## TDDFT/UV-Vis interpretation

For every excitation, report more than the energy:

- oscillator strength or intensity;
- dominant orbital/transition character;
- charge-transfer distance or fragment character when relevant;
- spin multiplicity and spin contamination if open-shell;
- broadening/line-shape used for the plotted spectrum;
- whether an empirical shift was applied.

Charge-transfer excitations are often functional-sensitive. For donor-acceptor systems, inspect transition density, natural transition orbitals, attachment/detachment density, or fragment orbital contributions rather than relying on a single HOMO-LUMO label.

## XAS and core spectra

Define:

- absorbing element and edge;
- absorbing atom set or site average;
- core-hole/response method;
- spin/SOC treatment;
- energy shift or calibration point;
- broadening and instrument-like convolution;
- structural model and local coordination.

Raw absolute XAS peak positions often need alignment. Shape, relative splitting, site trends, and edge shifts under a consistent protocol can be more robust than unshifted absolute energies.

## Energy alignment and broadening

Computed sticks become a spectrum only after a line-shape choice:

```text
I(E) = sum_i f_i * L(E - E_i; width)
```

Report Gaussian/Lorentzian/mixed broadening, full width at half maximum, and any energy shift. Do not compare a narrow computed stick spectrum directly to a broadened experimental spectrum.

## Spin and SOC

Open-shell and heavy-element spectra require explicit spin treatment.

- Check the final ground-state spin/magnetic ordering before excited-state analysis.
- SOC can split states and redistribute oscillator strengths.
- Scalar relativistic corrections can shift core edges.
- For magnetic systems, compare spin channels and local moments when assigning peaks.

## GW/BSE context

GW/BSE is often used for quasiparticle energies and optical excitations. It is not a drop-in replacement for TDDFT without convergence work.

Key convergence axes:

- starting functional;
- number of empty states;
- dielectric/response cutoff;
- k-points/supercell;
- frequency grid/contour parameters;
- spin/SOC treatment.

Use GW/BSE to calibrate or benchmark when the question justifies the cost.

## Comparing to experiment

Before claiming agreement:

- match phase, temperature, protonation/charge state, concentration, and solvent/environment;
- account for conformer or site averaging;
- state shifts and broadening;
- compare peak assignments and intensity ratios, not only the largest peak position;
- explain missing peaks if the model lacks defects, vibronic coupling, or finite-temperature disorder.

## Red flags

- Reporting HOMO-LUMO gaps as optical gaps without excitation calculation.
- Comparing raw peak energies across different functionals or core-hole methods.
- Assigning XAS peaks without specifying absorbing site/edge.
- Ignoring SOC for heavy-element L edges or spin-orbit-sensitive spectra.
- Treating one cluster model as a periodic/material spectrum without checking boundary effects.


## 来源与适配

改编自 [AICC / knowledge/excited-state-and-core-spectroscopy.md](https://github.com/JCLiuGroup/AI-Computational-Chemist/blob/e27b555ecfee3a7b66472c19c93b01ad0a1ccae1/knowledge/excited-state-and-core-spectroscopy.md)，The AICC authors (JCLiu Group, Nankai University)，2026。许可：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。本版本增加项目元数据及执行权威说明，将安装路径改为项目资料或固定版本来源链接。原始引文及来源支持范围保留；本次迁入不表示已在本项目复现。
