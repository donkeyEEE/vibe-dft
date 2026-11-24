# VASP 通用执行要求


将 `.research/knowledge/vasp-cluster-env.sh.template`、所选 VASP PBS 模板和通用 `.research/knowledge/common-run.sh.template` 渲染到所选 Run 的 `inputs/`。提交前重新检查配置文件路径。在私有临时目录中准备 `POTCAR`，使用已配置或项目批准且可确定复现的方法，保持其元素顺序与已批准的 `POSCAR` 一致，并记录足够的复现证据。VASPKIT task 103 是内置方法，不是通用科学要求；只有 Spec 要求生成 KPOINTS 时，task 102 才生成 KPOINTS。通过 `copy_immutable TEMP/POTCAR "$INPUTS_DIR/POTCAR" || return 1` 复制结果。每条准备命令都必须传递失败状态。

`INCAR`、`POSCAR`、`KPOINTS`、`POTCAR`、`cluster-env.sh`、`run.pbs` 和各阶段交接文件都必须非空。检查 POSCAR/POTCAR 的元素顺序，以及按元素索引的 INCAR 数组。必须保留上游 VASP 输入时，暂存 `scripts/vasp/compare_incar_parameters.sh`，并且只将 Spec 声明的例外键传给它。任何不匹配都会在提交前阻止流程。


PBS 将准确的 Run 目录作为 `PBS_O_WORKDIR`，仅读取不可变的 `inputs/`，把具名且已批准的文件复制到私有 `outputs/`，并将 backend 命令输出记入 `logs/`。若已有任何输出就拒绝运行，不删除产物，也不猜测其他 Run。

科学参数作用和按原子身份建立 MAGMOM 映射的方法，先读取项目 `.research/knowledge/vasp-preparation.md` 及其来源。
仅由执行负责且不改变科学含义的参数可按 Task 用途确定；涉及科学承诺时交 `$calc-to-spec`。
若预期的物理顺序尚未确定，自动修复渲染缺陷后仍须停止，不能以渲染修复代替科学判断。
