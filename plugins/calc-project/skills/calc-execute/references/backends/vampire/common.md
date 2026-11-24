# VAMPIRE 执行

使用 `.research/knowledge/vampire-{cluster-env.sh.template,run.pbs.template}`，并暂存准确的 `.research/knowledge/vampire-plot.py`。准备好的 input 必须包含 `output:temperature` 和 `output:mean-magnetisation-length`；列格式错误或字段缺失会在提交前阻止流程，绘图辅助程序也会拒绝格式错误的输出。

PBS 会验证已评审模型的校验和清单，只将指定的 input/model/helper 文件复制到私有 outputs，记录来源与副本的校验和，运行已配置的 VAMPIRE 二进制文件，并要求 `output` 和 `M_vs_T.png` 非空。它会拒绝已有输出，也不会修改 `inputs/`。

`.research/knowledge/vampire-pack_magnetic_results.sh` 仅用于轻量结果包；它排除 VAMPIRE 模型、Wannier Hamiltonian、HDF5、`WAVECAR`、`CHGCAR`、`CHG` 和 `vasprun.xml`，并写入 included/skipped 清单。
