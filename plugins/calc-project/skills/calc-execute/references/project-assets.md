# 项目资产物化

准备 Run 时读取。先按[项目资料协议](../../../resources/project-library.md)读取选中的项目资料。
源文件位于选定项目 `.research/knowledge/`；初始文件名只是初始导航，项目改名后用实际索引/文件定位。
本 skill 的 `scripts/materialize_project_input.py` 是物化接口，模板和可适配脚本来自项目版本。

```text
python <calc-execute>/scripts/materialize_project_input.py --project-root <project> \
  --source <flat-knowledge-filename> --destination <exact-run>/inputs/<filename> \
  --values <placeholder-values.json>
```

先定位已有的准确 Run，并创建其 inputs/outputs/logs 容器。JSON 为占位符到文本的对象，
仅 template 需要；原生脚本复制省略 --values。模板中的每个占位符恰好一次且全部提供，
不接受额外或未解占位符。common-run 的三个占位符仍遵循 [Run 准备](run-preparation.md)。
路径从 owning skill 安装目录解析，项目根显式传入。values 内需要引号的 shell 路径由调用者按 shell 语义引用。
返回 JSON 包含项目源相对路径、源 SHA-256、物化输入 SHA-256、目标及 created/present 状态，
把实际消费证据写入该 Run 的准备记录或当前 Spec 执行记录，不另建状态权威。

Python 3 为依赖。成功退出 0；缺项目资料、越界/符号链接来源、占位符错误或不同内容的既有输入
返回 JSON error/退出 2。目标目录必须存在。新文件原子发布并保留源权限；相同内容可重试，
不同内容不覆盖，按本 skill 的原地纠错或新 Run 规则处理。脚本不会初始化资料、使用安装包模板兜底、
执行计算或更新 Spec。远端物化先通过已批准同步范围提供项目来源；大型交接仍在服务端 copy_immutable。

| 阶段 | 初始项目来源文件 | Run 内名称 |
|---|---|---|
| 通用准备 | common-run.sh.template | run.sh |
| VASP 环境 | vasp-cluster-env.sh.template | cluster-env.sh |
| VASP SCF/MAE | vasp-scf-run.pbs.template | run.pbs |
| VASP band | vasp-band-run.pbs.template | run.pbs |
| VASP Wannier pre-run | vasp-wannier-prerun-{cluster-env.sh.template,run.pbs.template} | cluster-env.sh / run.pbs |
| Wannier90 | wannier90-{cluster-env.sh.template,run.pbs.template,wannier-run.env.template} | cluster-env.sh / run.pbs / wannier-run.env |
| TB2J / VAMPIRE | tb2j- 或 vampire- 的环境/PBS 模板 | cluster-env.sh / run.pbs |
| 原生后处理 | vasp-plot_vasp_band.py、wannier90-vest2.py、wannier90-plot_wannier_fit_{up,dn}.py、vampire-{plot.py,pack_magnetic_results.sh} | 原 backend 契约中声明的文件名 |

这些命名映射只服务输入物化；不建立 backend 运行发现器或参数默认值。科学承诺和上游身份来自当前 Spec。

原生 ZIP 集合可用 `--source <flat-archive.zip> --member <exact-member-path>` 取出一个常规文件；
成员路径必须是包内准确相对路径，不接受越界或符号链接。模板成员按相同占位符规则提供 `--values`，
返回结果额外包含 `archive_sha256`。多文件依赖按资料说明逐项准备并保留相对关系。
