# 本机数学工具

本机计算代数、形式化证明与约束求解工具清单，供研究任务选择和调用工具时查阅。

## 可用工具清单

| 工具                         | 本机入口                                                   | 类别与用途                       |
| -------------------------- | ------------------------------------------------------ | --------------------------- |
| Wolfram Language / Wolfram | `$HOME/.local/bin/WolframKernel` | 计算代数；符号运算、精确矩阵、方程求解、组合与数值计算 |
| Lean                       | `$HOME/.elan/bin/lean`                          | 形式化证明；定理、引理及计算证书的形式化核验      |
| Lake                       | `$HOME/.elan/bin/lake`                          | Lean 项目的构建和依赖管理             |
| CaDiCaL                    | `/opt/homebrew/bin/cadical`                            | SAT 求解器；求解布尔约束与输出无解证明       |
| SageMath（命令行）              | `/usr/local/bin/sage`                                  | 计算代数；有限域、子空间、群、图、格与精确线性代数   |
| GAP（Sage 内嵌）               | Sage 中的 `libgap`                                       | 群与代数计算                      |
| Singular（Sage 自带）          | Sage 的 `singular` 接口及内嵌 `libSingular`                  | 多项式、理想与 Gröbner 基           |
| NumericalSgps              | Sage 中的 `libgap.LoadPackage("numericalsgps")`          | 数值半群、不变量和 Apéry 集           |
| DRAT-trim                  | `$HOME/.local/bin/drat-trim`                    | 独立检查 SAT 求解器输出的 DRAT 无解证书   |

Lean 项目的 mathlib 依赖需在具体项目内配置。

## 安装与执行方式

| 工具 | 安装与执行方式 |
| --- | --- |
| Wolfram | 应用位于 `/Applications/Wolfram.app`；`$HOME/.local/bin/WolframKernel` 是指向应用内核的链接，由 `$HOME/.config/.script/entry.toml` 管理。 |
| Lean / Lake | 由 [elan](https://lean-lang.org/install/manual/) 管理工具链；项目可通过 `lean-toolchain` 指定版本。 |
| CaDiCaL | 由 [Homebrew](https://formulae.brew.sh/formula/cadical) 管理，使用 `cadical` 命令。 |
| Sage / GAP / Singular | 使用 [macOS 应用发行版](https://github.com/3-manifolds/Sage_macOS/releases/tag/v10.9.1) 的 `sage` 命令；GAP 和 Singular 随应用提供。 |
| NumericalSgps | 由 [GAP PackageManager](https://gap-packages.github.io/PackageManager/doc/chap2_mj.html) 管理，安装于 `$HOME/Library/Preferences/GAP/pkg/`，通过 Sage 的 `libgap` 加载。 |
| 下载依赖 wget | 由 [Homebrew](https://formulae.brew.sh/formula/wget) 管理，供 GAP 包管理器按默认机制调用。 |
| DRAT-trim | 使用 [官方源码](https://github.com/marijnheule/drat-trim) 的 Makefile 编译，执行文件位于 `$HOME/.local/bin/drat-trim`；许可证和源码提交号位于 `$HOME/.local/share/drat-trim/`。 |

## 默认环境与限制

* zsh 中的 `PYTHONPYCACHEPREFIX` 默认设为 `$HOME/.sage/pycache`，由 `$HOME/.zshenv` 配置；该设置也会被此 shell 启动的其他 Python 程序继承。
* GAP 包管理器按默认顺序优先使用 Homebrew 提供的 `/opt/homebrew/bin/wget` 下载，包信息下载与校验可用。Sage 自带 curl 缺少 `libnghttp2.14.dylib`，仍不适合直接调用。
